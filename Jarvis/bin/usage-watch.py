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

  3. Auto-failover (Rob 10 Dec): if the PERSONAL Pro login hits 100% on either
     bar (or the endpoint reports it locked), flip to the Superdry work seat via
     claude-account-mode.sh and remember when personal resets. Once that reset
     time passes, flip back to personal. Only undoes switches it made itself:
     a manual `claude-account-mode.sh work` is left alone.

Disable the ring part: touch ~/.local/state/usage-watch/ring-off
Disable auto-failover: touch ~/.local/state/usage-watch/failover-off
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
MODE_SH = "/data/memory/Jarvis/bin/claude-account-mode.sh"
FAILOVER = f"{STATE_DIR}/failover.json"   # {"until": epoch, "bucket": ..., "at": epoch}
FAILOVER_OFF = f"{STATE_DIR}/failover-off"
USAGE_CACHE = f"{HOME}/.local/state/usage-cache.json"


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


def live_slot():
    try:
        email = json.load(open(f"{HOME}/.claude.json")).get("oauthAccount", {}).get("emailAddress", "")
    except Exception:
        return None
    return "work" if "superdry" in email else "personal"


def switch(target):
    r = subprocess.run([MODE_SH, target], capture_output=True, text=True, timeout=60)
    log(f"failover: {MODE_SH} {target} -> rc {r.returncode} {(r.stdout + r.stderr).strip()[:300]}")
    try:
        os.remove(USAGE_CACHE)  # cached numbers belong to the other account now
    except OSError:
        pass
    return r.returncode == 0


def failover(u):
    """Personal at 100% -> work seat; back to personal once its window resets."""
    if os.path.exists(FAILOVER_OFF):
        return
    slot = live_slot()
    state = json.load(open(FAILOVER)) if os.path.exists(FAILOVER) else None
    if slot == "work" and state:
        if time.time() < state["until"] + 60:
            return
        if switch("personal"):
            os.remove(FAILOVER)
            send_tg("🔁 Personal Claude window has reset, so I've switched back off the Superdry seat.")
        else:
            if not state.get("told"):
                send_tg("⚠️ Tried to switch back to your personal Claude after the reset and it failed. "
                        "I'm still on the Superdry seat, retrying every 30 min. "
                        "Log: ~/.local/state/jarvis-usage-watch.log")
            state["told"] = True
            state["until"] = time.time() + 1800  # retry in 30 min, don't spam
            json.dump(state, open(FAILOVER, "w"))
        return
    if slot != "personal":
        return
    if state:  # back on personal by hand while a failover was pending: forget it
        os.remove(FAILOVER)
    maxed = []
    for key in BUCKETS:
        b = u.get(key) or {}
        if b.get("resets_at") and ((b.get("utilization") or 0) >= 100 or b.get("locked_reason")):
            maxed.append((datetime.fromisoformat(b["resets_at"]).timestamp(), key))
    if not maxed:
        for f in (FAILOVER + ".failed", FAILOVER + ".failed.told"):
            if os.path.exists(f):
                os.remove(f)
        return
    until, key = max(maxed)  # stay on work until the LAST maxed bar resets
    failed = FAILOVER + ".failed"
    if os.path.exists(failed):
        if time.time() < json.load(open(failed)).get("retry", 0):
            return  # already told him it failed; retry quietly every 15 min
        os.remove(failed)
    if switch("work"):
        json.dump({"until": until, "bucket": key, "at": time.time()}, open(FAILOVER, "w"))
        reset_iso = datetime.fromtimestamp(until).astimezone().isoformat()
        send_tg(f"🔀 Personal Claude hit 100% ({BUCKETS[key]}), so I've switched to the Superdry seat. "
                f"I'll switch back automatically when it resets at {human_reset(reset_iso)}.")
    else:
        if not os.path.exists(failed + ".told"):
            send_tg("🚨 Personal Claude hit 100% and the switch to the Superdry seat FAILED "
                    "(work login may have expired, it needs a fresh sign-in). I'm stuck until the reset.")
            open(failed + ".told", "w").write(str(until))
        json.dump({"retry": time.time() + 900}, open(failed, "w"))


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

    try:
        failover(u)
    except Exception as e:
        log(f"failover error: {e!r}")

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
