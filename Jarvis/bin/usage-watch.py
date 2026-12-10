#!/usr/bin/env python3
"""Claude plan usage watcher (Rob 9 Dec 2026).

Every minute (cron). No model involved: it reads the OAuth usage endpoint
(free, no tokens) and talks to HA directly.
  1. Telegram Rob once per reset window when the 5-hour session or the weekly
     bar crosses 80%, 90% and 99%. Each threshold fires once per window
     (keyed by resets_at), so no repeats.
  2. Paint the R2 dome Dot's LED ring as a usage gauge: colour runs green ->
     amber -> red on the CURRENT 5-HOUR SESSION only (Rob 10 Dec: weekly
     stays in the Telegram pings, not the ring). 99%+ = Crimson Heartbeat. HA only exposes the ring as one
     RGB light (no per-LED control), so it's a colour gauge, not a bar.

Disable the ring part: touch ~/.local/state/usage-watch/ring-off
Log: ~/.local/state/jarvis-usage-watch.log
"""
import json, os, subprocess, sys, time, urllib.request, urllib.parse, colorsys
from datetime import datetime

HOME = os.path.expanduser("~")
STATE_DIR = f"{HOME}/.local/state/usage-watch"
STATE = f"{STATE_DIR}/fired.json"
RING_OFF = f"{STATE_DIR}/ring-off"
RING_STATE = f"{STATE_DIR}/ring.json"
RING_REASSERT = 600  # repaint even if unchanged every 10 min (someone may have fiddled)
LOG = f"{HOME}/.local/state/jarvis-usage-watch.log"
USAGE = "/data/memory/Jarvis/bin/usage.sh"
CONVO_LOG = "/data/memory/Jarvis/bin/tg-convo-log.sh"
RING = "light.living_room_dome_ring_led_ring"
THRESHOLDS = (80, 90, 99)
BRIGHTNESS = 90  # of 255: a glow, not a lamp
BUCKETS = {"five_hour": "5-hour session", "seven_day": "weekly"}


def log(msg):
    with open(LOG, "a") as f:
        f.write(f"{datetime.now().isoformat(timespec='seconds')} {msg}\n")


def env(path):
    out = {}
    for line in open(path):
        line = line.strip()
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            out[k.replace("export ", "").strip()] = v.strip().strip('"').strip("'")
    return out


def send_tg(text):
    t = env(f"{HOME}/.config/jarvis/telegram.env")
    hour = datetime.now().hour
    data = urllib.parse.urlencode({
        "chat_id": t["TELEGRAM_CHAT_ID"], "text": text,
        "disable_notification": "true" if (hour >= 23 or hour < 7) else "false",
    }).encode()
    urllib.request.urlopen(
        f"https://api.telegram.org/bot{t['TELEGRAM_BOT_TOKEN']}/sendMessage", data, timeout=15)
    subprocess.run([CONVO_LOG, "usage-watch", text], capture_output=True)


def ha(path, body):
    h = env(f"{HOME}/.config/jarvis/ha.env")
    req = urllib.request.Request(
        h["HA_URL"] + path, json.dumps(body).encode(),
        {"Authorization": f"Bearer {h['HA_TOKEN']}", "Content-Type": "application/json"})
    urllib.request.urlopen(req, timeout=10)


def gauge_rgb(pct):
    # hue 120 (green) at 0% -> 0 (red) at 100%; amber lands around 60-70%
    hue = max(0.0, min(1.0, 1 - pct / 100)) * 120 / 360
    r, g, b = colorsys.hsv_to_rgb(hue, 1, 1)
    return [round(r * 255), round(g * 255), round(b * 255)]


def window_key(key, iso):
    """resets_at jitters either side of the minute (21:59:59 vs 22:00:00),
    which made one window look like three and re-fired the 90% ping on
    9 Dec. Round to the nearest 10 minutes so the key is stable."""
    dt = datetime.fromisoformat(iso)
    stamp = round(dt.timestamp() / 600) * 600
    return f"{key}@{stamp}"


def human_reset(iso):
    dt = datetime.fromisoformat(iso).astimezone()
    if dt.date() == datetime.now().date():
        return dt.strftime("%H:%M")
    return dt.strftime("%a %H:%M")


def main():
    os.makedirs(STATE_DIR, exist_ok=True)
    try:
        raw = subprocess.run([USAGE, "json"], capture_output=True, text=True, timeout=30).stdout
    except subprocess.TimeoutExpired:
        log("usage.sh timed out")
        return 1
    try:
        u = json.loads(raw)
    except Exception:
        log(f"usage.sh json unparseable: {raw[:200]!r}")
        return 1
    fired = json.load(open(STATE)) if os.path.exists(STATE) else {}

    pcts = {}
    for key, label in BUCKETS.items():
        b = u.get(key) or {}
        pct, reset = b.get("utilization"), b.get("resets_at")
        if pct is None or not reset:
            continue
        pcts[key] = pct
        window = window_key(key, reset)
        done = set(fired.get(window, []))
        due = [t for t in THRESHOLDS if pct >= t and t not in done]
        if due:
            top = max(due)
            emoji = {80: "🟠", 90: "🔴", 99: "🚨"}[top]
            msg = f"{emoji} Claude {label} usage is at {pct:.0f}% (passed {top}%). Resets {human_reset(reset)}."
            if top == 99:
                msg += " I'm about to hit the wall."
            try:
                send_tg(msg)
                fired[window] = sorted(done | set(due))
                log(f"pinged: {msg}")
            except Exception as e:
                log(f"telegram failed: {e}")
    # keep only live windows
    live = {window_key(k, (u.get(k) or {})["resets_at"]) for k in BUCKETS
            if (u.get(k) or {}).get("resets_at")}
    fired = {k: v for k, v in fired.items() if k in live}
    json.dump(fired, open(STATE, "w"))

    if "five_hour" in pcts and not os.path.exists(RING_OFF):
        top = pcts["five_hour"]
        body = {"entity_id": RING, "brightness": BRIGHTNESS}
        if top >= 99:
            body.update({"rgb_color": [255, 0, 0], "effect": "Crimson Heartbeat"})
        else:
            body.update({"rgb_color": gauge_rgb(top), "effect": "None"})
        last = json.load(open(RING_STATE)) if os.path.exists(RING_STATE) else {}
        sig = [body.get("rgb_color"), body.get("effect")]
        if sig != last.get("sig") or time.time() - last.get("at", 0) > RING_REASSERT:
            try:
                ha("/api/services/light/turn_on", body)
                json.dump({"sig": sig, "at": time.time()}, open(RING_STATE, "w"))
                if sig != last.get("sig"):
                    log(f"ring session {top:.0f}% -> {sig[0]} {sig[1]} "
                        f"(5h {pcts.get('five_hour')}, wk {pcts.get('seven_day')})")
            except Exception as e:
                log(f"ring update failed: {e}")
    if datetime.now().minute == 0:  # hourly heartbeat so cron-health sees a fresh log
        log(f"alive (5h {pcts.get('five_hour')}, wk {pcts.get('seven_day')})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
