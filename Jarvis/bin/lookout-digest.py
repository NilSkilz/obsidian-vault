#!/usr/bin/env python3
"""Lookout digest writer (phase 1, silent): turns new observation rows into
files Rob can read. No model, no messages.
  ~/.local/state/lookout/digest/YYYY-MM-DD.md  appended as things are noticed
  ~/.local/state/lookout/digest/week.md        last 7 days, ranked, regenerated each run
"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lookout_lib as L

def hm(ts): return time.strftime("%H:%M", time.localtime(ts))
def day(ts): return time.strftime("%Y-%m-%d", time.localtime(ts))

def main():
    db = L.connect()
    os.makedirs(L.DIGEST_DIR, exist_ok=True)
    rows = db.execute("SELECT id, ts, source, what, how_unusual, since, goal FROM observations WHERE digested=0 ORDER BY ts").fetchall()
    by_day = {}
    for r in rows: by_day.setdefault(day(r[1]), []).append(r)
    for d, rs in by_day.items():
        path = f"{L.DIGEST_DIR}/{d}.md"
        new = not os.path.exists(path)
        with open(path, "a") as f:
            if new: f.write(f"# Lookout digest {d}\n\nThings I would have flagged. Silent mode: nobody was told.\n\n")
            for id_, ts, src, what, how, since, goal in rs:
                f.write(f"- {hm(ts)} [{how:.1f}] ({goal}) {what} (since {hm(since)})\n")
    if rows:
        db.execute(f"UPDATE observations SET digested=1 WHERE id IN ({','.join(str(r[0]) for r in rows)})")
        db.commit()
    # rolling week view, most unusual first within each day
    wk = db.execute("SELECT ts, what, how_unusual, goal, since, last_seen FROM observations WHERE ts>? ORDER BY ts", (int(time.time()) - 7 * 86400,)).fetchall()
    base = db.execute("SELECT v FROM meta WHERE k='baseline_built'").fetchone()
    nsamp = db.execute("SELECT COUNT(*) FROM samples").fetchone()[0]
    first = db.execute("SELECT MIN(ts) FROM samples").fetchone()[0]
    with open(f"{L.DIGEST_DIR}/week.md", "w") as f:
        f.write(f"# Lookout: last 7 days of 'would have flagged'\n\n")
        f.write(f"Updated {time.strftime('%Y-%m-%d %H:%M')}. Baselines built {time.strftime('%Y-%m-%d %H:%M', time.localtime(int(base[0]))) if base else 'never'}. "
                f"{nsamp} samples since {day(first) if first else '?'}. {len(wk)} observations.\n"
                "Score: 4 = mildly odd, 7 = clearly odd, 10 = very odd. Silent mode: nobody was told any of this.\n\n")
        days = {}
        for r in wk: days.setdefault(day(r[0]), []).append(r)
        for d in sorted(days, reverse=True):
            f.write(f"## {d} ({len(days[d])})\n")
            for ts, what, how, goal, since, ls in sorted(days[d], key=lambda r: -r[2]):
                f.write(f"- [{how:.1f}] {hm(ts)} {what} (since {hm(since)}, last seen {hm(ls)})\n")
            f.write("\n")
        if not wk: f.write("Nothing flagged yet.\n")
    print(f"{time.strftime('%Y-%m-%dT%H:%M:%S')} digest: wrote {len(rows)} new, week has {len(wk)}")

if __name__ == "__main__":
    main()
