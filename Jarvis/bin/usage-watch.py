#!/usr/bin/env python3
"""Claude plan usage watcher (Rob 9 Dec 2026).

Every 5 min (cron):
  1. Telegram Rob once per reset window when the 5-hour session or the weekly
     bar crosses 80%, 90% and 99%. Each threshold fires once per window
     (keyed by resets_at), so no repeats.
  2. Paint the R2 dome Dot's LED ring as a usage gauge: colour runs green ->
     amber -> red on the HIGHER of the two bars (i.e. "how close am I to any
     wall"). 99%+ = Crimson Heartbeat effect. HA only exposes the ring as one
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


def human_reset(iso):
    dt = datetime.fromisoformat(iso).astimezone()
    if dt.date() == datetime.now().date():
        return dt.strftime("%H:%M")
    return dt.strftime("%a %H:%M")


def main():
    os.makedirs(STATE_DIR, exist_ok=True)
    raw = subprocess.run([USAGE, "json"], capture_output=True, text=True, timeout=30).stdout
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
        window = f"{key}@{reset[:16]}"  # resets_at jitters in the seconds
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
    live = {f"{k}@{(u.get(k) or {}).get('resets_at', '')[:16]}" for k in BUCKETS}
    fired = {k: v for k, v in fired.items() if k in live}
    json.dump(fired, open(STATE, "w"))

    if pcts and not os.path.exists(RING_OFF):
        top = max(pcts.values())
        body = {"entity_id": RING, "brightness": BRIGHTNESS}
        if top >= 99:
            body.update({"rgb_color": [255, 0, 0], "effect": "Crimson Heartbeat"})
        else:
            body.update({"rgb_color": gauge_rgb(top), "effect": "None"})
        try:
            ha("/api/services/light/turn_on", body)
            log(f"ring {top:.0f}% -> {body.get('rgb_color')} {body.get('effect')} "
                f"(5h {pcts.get('five_hour')}, wk {pcts.get('seven_day')})")
        except Exception as e:
            log(f"ring update failed: {e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
