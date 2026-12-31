#!/usr/bin/env python3
"""Lookout nightly baseline builder: learns what normal looks like, per entity.

Numeric entities: hourly means -> robust median/spread per bucket.
State entities: share of time spent in each state per bucket, plus how long
runs of each state normally last.
Tiers (finest one with enough data wins at detect time):
  how  = hour-of-week (168 buckets), needs >=4 weeks of history
  hod  = hour-of-day  (24 buckets),  needs >=5 days
  all  = everything,                 needs >=48 hourly points
  away = only while nobody is home,  needs >=6 such hours
No hand-set thresholds: the spread comes from the entity's own history.
"""
import os, statistics, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lookout_lib as L

H = 3600
def lt(ts):
    t = time.localtime(ts); return t.tm_wday * 24 + t.tm_hour, t.tm_hour

def mad_spread(vals, med):
    return 1.4826 * statistics.median([abs(v - med) for v in vals])

def tier_buckets(hours):
    """hours: list of hour_ts. Returns which tiers are allowed."""
    if not hours: return set()
    span_days = (max(hours) - min(hours)) / 86400
    t = set()
    if len(hours) >= 48: t.add("all")
    if span_days >= 5: t.add("hod")
    if span_days >= 28: t.add("how")
    return t

def away_hours(db, lo, hi):
    """set of hour_ts where every person.* was not home for the whole hour (state at hour start and end)."""
    ev = {}
    for e, ts, s in db.execute("SELECT entity, ts, state FROM events WHERE entity LIKE 'person.%' ORDER BY ts"):
        ev.setdefault(e, []).append((ts, s))
    if not ev: return set()
    def at(lst, t):
        cur = None
        for ts, s in lst:
            if ts <= t: cur = s
            else: break
        return cur
    out = set()
    for h in range(lo // H * H, hi, H):
        ok = True
        for e, lst in ev.items():
            if at(lst, h) == "home" or at(lst, h + H - 1) == "home" or any(h <= ts < h + H and s == "home" for ts, s in lst):
                ok = False; break
            if at(lst, h) is None: ok = False; break
        if ok: out.add(h)
    return out

def main():
    db = L.connect()
    now = int(time.time()); end = now // H * H
    lo = now - 90 * 86400
    away = away_hours(db, lo, end)
    db.execute("DELETE FROM baselines"); db.execute("DELETE FROM state_base"); db.execute("DELETE FROM runs")
    meta = {e: (u, dc, sc) for e, u, dc, sc in db.execute("SELECT entity,unit,dclass,sclass FROM entities")}

    # ---- numeric
    nnum = 0
    cur_e, rows = None, {}
    for e, ts, v in db.execute("SELECT entity, ts, v FROM samples WHERE ts>=? AND ts<? ORDER BY entity", (lo, end)):
        rows.setdefault(e, {}).setdefault(ts // H * H, []).append(v)
    for e, hrs in rows.items():
        u, dc, sc = meta.get(e, (None, None, None))
        if not L.tracked(e, dc, sc): continue
        hmean = {h: sum(v) / len(v) for h, v in hrs.items()}
        # carry the last value forward through silent hours (a sensor that holds 21.5 C for a day IS normal data)
        h0 = min(hmean); last = None
        for h in range(h0, end, H):
            if h in hmean: last = hmean[h]
            elif last is not None: hmean[h] = last
        allowed = tier_buckets(list(hmean))
        series = sorted(hmean.values())
        if len(series) < 24: continue
        gmed = statistics.median(series)
        gsp = mad_spread(series, gmed)
        diffs = sorted({round(abs(b - a), 6) for a, b in zip(series, series[1:]) if b != a})
        step = diffs[0] if diffs else 0
        floor = max(0.25 * gsp, 0.01 * abs(gmed), 2 * step, 1e-3)
        def put(kind, bucket, vals):
            med = statistics.median(vals)
            db.execute("INSERT OR REPLACE INTO baselines VALUES(?,?,?,?,?,?)", (e, kind, bucket, len(vals), med, max(mad_spread(vals, med), floor)))
        if "all" in allowed: put("all", 0, series)
        for kind, fn, need in (("how", lambda h: lt(h)[0], 4), ("hod", lambda h: lt(h)[1], 5)):
            if kind in allowed:
                b = {}
                for h, m in hmean.items(): b.setdefault(fn(h), []).append(m)
                for k, vals in b.items():
                    if len(vals) >= need: put(kind, k, vals)
        av = [m for h, m in hmean.items() if h in away]
        if len(av) >= 6: put("away", 0, av)
        nnum += 1

    # ---- states (timeline per entity from transitions)
    nst = 0
    evs = {}
    for e, ts, s in db.execute("SELECT entity, ts, state FROM events WHERE ts>=? ORDER BY entity, ts", (lo,)):
        evs.setdefault(e, []).append((ts, s))
    for e, lst in evs.items():
        u, dc, sc = meta.get(e, (None, None, None))
        if not L.tracked(e, dc, sc): continue
        states = {s for _, s in lst}
        if len(states) < 2 or len(states) > 30: continue   # constant, or free text: nothing to learn
        occ = {}      # hour_ts -> {state: seconds}
        durs = {}     # state -> [run seconds] (completed runs only)
        for i, (ts, s) in enumerate(lst):
            nxt = lst[i + 1][0] if i + 1 < len(lst) else now
            if i + 1 < len(lst): durs.setdefault(s, []).append(nxt - ts)
            t = ts
            while t < nxt:
                h = t // H * H; seg = min(nxt, h + H) - t
                if h < end: occ.setdefault(h, {}).setdefault(s, 0); occ[h][s] += seg
                t += seg
        hours = [h for h, d in occ.items() if sum(d.values()) >= 0.9 * H]
        if len(hours) < 12: continue
        allowed = tier_buckets(hours)
        def sput(kind, bucket, hs):
            agg = {}
            for h in hs:
                for s2 in states: agg.setdefault(s2, 0.0)
                for s2, sec in occ[h].items(): agg[s2] += sec / H
            for s2, tot in agg.items():
                db.execute("INSERT OR REPLACE INTO state_base VALUES(?,?,?,?,?,?)", (e, kind, bucket, s2, tot / len(hs), len(hs)))
        if "all" in allowed: sput("all", 0, hours)
        for kind, fn, need in (("how", lambda h: lt(h)[0], 4), ("hod", lambda h: lt(h)[1], 5)):
            if kind in allowed:
                b = {}
                for h in hours: b.setdefault(fn(h), []).append(h)
                for k, hs in b.items():
                    if len(hs) >= need: sput(kind, k, hs)
        ah = [h for h in hours if h in away]
        if len(ah) >= 6: sput("away", 0, ah)
        for s, d in durs.items():
            if s == "#num" or len(d) < 8: continue
            d.sort()
            db.execute("INSERT OR REPLACE INTO runs VALUES(?,?,?,?,?)", (e, s, len(d), d[int(0.95 * (len(d) - 1))], d[-1]))
        nst += 1
    db.execute("INSERT OR REPLACE INTO meta VALUES('baseline_built', ?)", (str(now),))
    db.commit()
    print(f"{time.strftime('%Y-%m-%dT%H:%M:%S')} baseline: numeric={nnum} stateful={nst} away_hours={len(away)} "
          f"rows={db.execute('SELECT COUNT(*) FROM baselines').fetchone()[0]}/{db.execute('SELECT COUNT(*) FROM state_base').fetchone()[0]}/{db.execute('SELECT COUNT(*) FROM runs').fetchone()[0]}")

if __name__ == "__main__":
    main()
