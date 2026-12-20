#!/usr/bin/env python3
"""Quiet-hours dispatcher: run the Claude-heavy background jobs while Rob is
asleep, in whatever usage headroom the plan has overnight, and hold their
Telegram messages for the morning (Rob, 6 Dec 2026: "run them in quiet times
so we get the most out of our usage ... messages queued up").

    quiet-jobs.py tick             cron, every 10 min overnight. Runs at most ONE
                                   job per tick (flock), only if it's quiet and
                                   the budget allows. Next tick picks the next.
    quiet-jobs.py status           dry run: print the decision, run nothing
    quiet-jobs.py fallback <job>   daytime safety net: if <job> didn't get a quiet
                                   slot overnight, run it now and send directly

How the budget works (Pro plan: a 5-hour session window + a weekly cap):
  * A session window that resets BEFORE Rob wakes is use-it-or-lose-it, so jobs
    may run it up to SESSION_CAP_FREE.
  * A window still live when he wakes (or one a job would open after ~02:30)
    is HIS morning, so jobs stop at SESSION_CAP_MORNING, and a watchdog kills a
    running job's claude process if it pushes past SESSION_KILL_MORNING.
  * Weekly: don't start past WEEKLY_CAP, unless the weekly resets before he
    wakes (then it's free too).
Messages: jobs run with JARVIS_OUTBOX_AT set, so their send_tg() queues into
tg-outbox.sh, which delivers silently at the release time.
"""
import datetime as dt
import fcntl
import json
import os
import re
import signal
import subprocess
import sys
import time

BIN = "/data/memory/Jarvis/bin"
STATE = os.path.expanduser("~/.local/state/quiet-jobs")
LOG = os.path.expanduser("~/.local/state/jarvis-quiet-jobs.log")
CONVO = os.path.expanduser("~/.local/state/jarvis-bridge/conversation.log")

# ---- knobs -------------------------------------------------------------
WINDOW_START = dt.time(23, 30)   # earliest start (still needs QUIET_MIN of silence)
LAST_START = dt.time(6, 45)      # no new job after this
CARD_LAST_START = dt.time(6, 0)  # night-shift cards run long (150m cap)
WAKE = dt.time(7, 30)            # morning chat assumed from here
QUIET_MIN = 45                   # minutes since Rob's last message
SESSION_CAP_FREE = 85            # % of 5h window, window resets before WAKE
SESSION_CAP_MORNING = 35         # % of 5h window, window survives into morning
SESSION_KILL_MORNING = 60        # watchdog kill line for a morning window
WEEKLY_CAP = 75                  # % weekly, unless weekly resets before WAKE
MAX_CARDS_PER_NIGHT = 6
MAX_ATTEMPTS = 2                 # per job per night, so a broken job can't loop

# weekday of the MORNING the night ends on (Mon=0 .. Sun=6); release = when the
# queued message goes out (day offset from that morning, HH:MM)
JOBS = [
    # name,        command,                        morning, release
    # morning None = every night; release None = job sends nothing
    ("journal",     [f"{BIN}/jarvis-journal.sh"],  None, None),
    # proposes 1 card into Night Shift "Proposed" when the queue is empty; its
    # line rides in night-shift's own 08:00 report (night-miner.py, 20 Dec 2026)
    ("night-miner", [f"{BIN}/night-miner.py"],     None, None),
    ("self-learn",  [f"{BIN}/self-learn.sh"],      6, (0, "08:00")),
    ("idea-scout",  [f"{BIN}/inspiration.sh"],     6, (0, "08:05")),
    ("blog-suggest",[f"{BIN}/blog-suggest.sh"],    0, (0, "08:00")),
    ("movie-recs",  [f"{BIN}/movie-recs.sh"],      4, (0, "17:00")),
]
NIGHT_SHIFT = [f"{BIN}/night-shift.sh", "one"]   # every night, card by card


def log(msg):
    with open(LOG, "a") as f:
        f.write(f"{dt.datetime.now().isoformat(timespec='seconds')} {msg}\n")


def now():
    return dt.datetime.now().astimezone()


def morning_date(t):
    return t.date() if t.hour < 12 else t.date() + dt.timedelta(days=1)


def wake_dt(t):
    return dt.datetime.combine(morning_date(t), WAKE).astimezone()


def in_window(t, last):
    tt = t.time()
    return tt >= WINDOW_START or tt < last


def rob_last_message():
    """Timestamp of Rob's last Telegram message (his own log, not anyone else's)."""
    try:
        with open(CONVO, "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 400_000))
            tail = f.read().decode("utf-8", "replace")
    except OSError:
        return None
    hits = re.findall(r"\] Rob \[[A-Z][a-z]{2} (\d{2} [A-Z][a-z]{2} \d{2}:\d{2})\]", tail)
    if not hits:
        return None
    t = now()
    d = dt.datetime.strptime(f"{hits[-1]} {t.year}", "%d %b %H:%M %Y").astimezone()
    if d > t + dt.timedelta(days=1):
        d = d.replace(year=t.year - 1)
    return d


def usage():
    out = subprocess.run([f"{BIN}/usage.sh", "json"], capture_output=True, text=True, timeout=60)
    j = json.loads(out.stdout)
    def parse(block):
        if not block:
            return 0.0, None
        r = block.get("resets_at")
        return float(block.get("utilization") or 0), (dt.datetime.fromisoformat(r) if r else None)
    s_pct, s_reset = parse(j.get("five_hour"))
    w_pct, w_reset = parse(j.get("seven_day"))
    return s_pct, s_reset, w_pct, w_reset


def budget(t):
    """(ok, reason, kill_line)"""
    try:
        s_pct, s_reset, w_pct, w_reset = usage()
    except Exception as e:  # no usage data = don't gamble with his morning
        return False, f"usage unreadable ({e})", None
    wake = wake_dt(t)
    # no live window: a job would open one ending now+5h
    if s_reset is None or s_reset <= t:
        s_pct, s_reset = 0.0, t + dt.timedelta(hours=5)
    morning = s_reset > wake
    cap = SESSION_CAP_MORNING if morning else SESSION_CAP_FREE
    weekly_free = w_reset is not None and w_reset <= wake
    desc = (f"session {s_pct:.0f}%/{cap}% (resets {s_reset.astimezone():%H:%M}, "
            f"{'morning' if morning else 'free'} window), weekly {w_pct:.0f}%"
            f"{' (resets before wake)' if weekly_free else f'/{WEEKLY_CAP}%'}")
    if s_pct >= cap:
        return False, "session budget spent: " + desc, None
    if not weekly_free and w_pct >= WEEKLY_CAP:
        return False, "weekly budget guard: " + desc, None
    return True, desc, (SESSION_KILL_MORNING if morning else None)


def state_path(name):
    os.makedirs(STATE, exist_ok=True)
    return os.path.join(STATE, f"{name}.json")


def get_state(name):
    try:
        return json.load(open(state_path(name)))
    except Exception:
        return {}


def put_state(name, st):
    json.dump(st, open(state_path(name), "w"))


def release_epoch(mdate, rel):
    off, hhmm = rel
    h, m = map(int, hhmm.split(":"))
    d = dt.datetime.combine(mdate + dt.timedelta(days=off), dt.time(h, m)).astimezone()
    return int(d.timestamp())


def pick_job(t):
    md = morning_date(t)
    for name, cmd, wd, rel in JOBS:
        if wd is not None and md.weekday() != wd:
            continue
        st = get_state(name)
        if st.get("done") == str(md) or (st.get("night") == str(md) and st.get("attempts", 0) >= MAX_ATTEMPTS):
            continue
        if t.time() >= LAST_START and t.time() < WINDOW_START:
            continue
        return name, cmd, (release_epoch(md, rel) if rel else None)
    st = get_state("night-shift")
    if st.get("night") == str(md) and (st.get("empty") or st.get("cards", 0) >= MAX_CARDS_PER_NIGHT):
        return None
    if t.time() >= CARD_LAST_START and t.time() < WINDOW_START:
        return None
    return "night-shift", NIGHT_SHIFT, None  # night-shift queues its own 08:00 report


def run_job(name, cmd, release, kill_line):
    env = dict(os.environ)
    if release:
        env["JARVIS_OUTBOX_AT"] = str(release)
    p = subprocess.Popen(cmd, env=env, start_new_session=True,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    killed = False
    while p.poll() is None:
        time.sleep(30)
        if kill_line and not killed and int(time.time()) % 300 < 30:
            try:
                s_pct, *_ = usage()
            except Exception:
                continue
            if s_pct >= kill_line:
                # stop just the claude child so the wrapper still reports it
                log(f"{name}: session at {s_pct:.0f}% (>= {kill_line}%), stopping it to protect the morning")
                subprocess.run(["pkill", "-TERM", "-g", str(p.pid), "-f", "claude"])
                killed = True
    return p.returncode, killed


def tick(dry=False):
    t = now()
    if not dry:
        lock = open(os.path.join(os.path.dirname(LOG), "quiet-jobs.lock"), "w")
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return  # a job is still running from an earlier tick
    if not in_window(t, LAST_START):
        print(f"outside quiet hours ({WINDOW_START:%H:%M}-{LAST_START:%H:%M})")
        dry or log("outside quiet hours"); return
    last = rob_last_message()
    if last and (t - last).total_seconds() < QUIET_MIN * 60:
        msg = f"not quiet: Rob last messaged {last:%H:%M}"
        print(msg); dry or log(msg); return
    job = pick_job(t)
    if not job:
        print("nothing left to do tonight"); dry or log("nothing left to do tonight"); return
    name, cmd, release = job
    ok, why, kill_line = budget(t)
    if not ok:
        print(f"waiting ({name}): {why}"); dry or log(f"waiting ({name}): {why}"); return
    if dry:
        print(f"would run {name} now: {why}"); return

    md = str(morning_date(t))
    st = get_state(name)
    if st.get("night") != md:
        st = {"night": md}
    st["attempts"] = st.get("attempts", 0) + 1
    put_state(name, st)
    log(f"start {name}: {why}")
    rc, killed = run_job(name, cmd, release, kill_line)
    log(f"end {name}: rc={rc}{' (stopped by budget watchdog)' if killed else ''}")
    if name == "night-shift":
        st["cards"] = st.get("cards", 0) + (0 if rc == 3 else 1)
        if rc == 3:
            st["empty"] = True
        if killed:  # budget's gone for this window; the next tick will wait
            pass
    elif rc == 0:
        st["done"] = md
    put_state(name, st)


def fallback(name):
    t = now()
    md = str(t.date())
    for jn, cmd, wd, rel in JOBS:
        if jn != name:
            continue
        st = get_state(name)
        if st.get("done") == md:
            return
        log(f"fallback {name}: no quiet slot overnight, running now")
        rc = subprocess.run(cmd).returncode
        if rc == 0:
            put_state(name, {"night": md, "done": md, "fallback": True})
        log(f"fallback {name}: rc={rc}")
        return
    sys.exit(f"unknown job {name}")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "status"
    if mode == "tick":
        tick()
    elif mode == "status":
        tick(dry=True)
    elif mode == "fallback":
        fallback(sys.argv[2])
    else:
        sys.exit(__doc__)
