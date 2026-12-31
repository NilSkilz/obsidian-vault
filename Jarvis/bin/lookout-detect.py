#!/usr/bin/env python3
"""Lookout HA detector: turns deviations from learned normal into observation rows.

Run every 15 min. Writes only to the observations table (generic schema), never
messages anyone. Checks, per tracked entity, with no hand-set thresholds:
  - numeric: robust z-score vs best available baseline tier, sustained 30 min
  - state never seen before for this entity
  - state rare for this hour (share of time in baseline)
  - minority state (open/on/unavailable...) held far longer than any past run
  - same two checks against the 'away' baseline while nobody is home
  - combination: nobody home AND two or more away-anomalies
person.* / device_tracker.* are never narrated; presence is only an aggregate flag.
"""
import hashlib, json, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lookout_lib as L

H = 3600
ZMIN = 4.0
SUSTAIN = 1800
AWAY_MIN = 1800

def squash(z):
    """z-score -> 4..10 scale (log) so one wild sensor does not drown the digest."""
    return min(10.0, 4.0 + 2.0 * math.log2(max(z, 4.0) / 4.0))

def lt(ts):
    t = time.localtime(ts); return t.tm_wday * 24 + t.tm_hour, t.tm_hour

def fmt(ts): return time.strftime("%H:%M", time.localtime(ts))

def nobody_home(db, now):
    """(away_now, since). Away = no person.* currently 'home'."""
    cur = {}
    for e, ts, s in db.execute("SELECT entity, ts, state FROM events WHERE entity LIKE 'person.%' ORDER BY ts"):
        cur[e] = (s, ts)
    if not cur: return False, None
    if any(s == "home" for s, _ in cur.values()): return False, None
    return True, max(ts for _, ts in cur.values())

def pick_baseline(db, table, entity, now, extra_cols):
    """finest available tier for this entity at this hour."""
    how, hod = lt(now)
    for kind, bucket in (("how", how), ("hod", hod), ("all", 0)):
        r = db.execute(f"SELECT {extra_cols} FROM {table} WHERE entity=? AND kind=? AND bucket=? LIMIT 1", (entity, kind, bucket)).fetchone()
        if r: return kind, r
    return None, None

def run(now=None, dry=False):
    db = L.connect()
    now = now or int(time.time())
    away, away_since = nobody_home(db, now)
    away_long = away and now - away_since >= AWAY_MIN
    meta = {e: (u, dc, sc, n) for e, u, dc, sc, n in db.execute("SELECT entity,unit,dclass,sclass,name FROM entities")}
    found = []   # (key, what, how, since, goal, raw, is_away)

    def emit(key, what, how, since, goal, raw, is_away=False):
        found.append((key, what, how, since, goal, raw, is_away))

    # ---------- numeric
    for e, (u, dc, sc, name) in meta.items():
        if not L.tracked(e, dc, sc): continue
        name = name or e
        rows = db.execute("SELECT ts, v FROM samples WHERE entity=? AND ts>? ORDER BY ts", (e, now - 6 * H)).fetchall()
        if not rows or now - rows[-1][0] > 2 * H: continue
        kind, b = pick_baseline(db, "baselines", e, now, "n, med, spread")
        tests = []
        if b: tests.append((kind, b))
        if away_long:
            ab = db.execute("SELECT n, med, spread FROM baselines WHERE entity=? AND kind='away'", (e,)).fetchone()
            if ab and ab[0] >= 12: tests.append(("away", ab))
        for kind, (n, med, sp) in tests:
            # recent window; per-sample z must agree in sign and clear ZMIN for the whole sustain window
            win = [(ts, v) for ts, v in rows if ts > now - SUSTAIN] or [rows[-1]]
            zs = [(v - med) / sp for _, v in win]
            if not (all(z >= ZMIN for z in zs) or all(z <= -ZMIN for z in zs)): continue
            z = min(zs, key=abs)
            since = win[0][0]
            for ts, v in reversed(rows):  # walk back while still deviant in the same direction
                zz = (v - med) / sp
                if zz * z > 0 and abs(zz) >= ZMIN: since = ts
                else: break
            cur = win[-1][1]
            unit = f" {u}" if u else ""
            dirn = "high" if z > 0 else "low"
            when = {"how": "for this hour of the week", "hod": "for this hour of the day", "all": "overall", "away": "while nobody is home"}[kind]
            emit(f"ha:num:{kind}:{e}:{dirn}", f"{name} is unusually {dirn} {when}: {cur:g}{unit} vs normal {med:g}{unit}",
                 squash(abs(z)), since, L.goal_for(e, dc, u, name),
                 {"entity": e, "value": cur, "median": med, "spread": sp, "z": round(z, 1), "tier": kind, "baseline_n": n}, kind == "away")

    # ---------- states
    last = {}
    for e, ts, s in db.execute("SELECT e.entity, e.ts, e.state FROM events e JOIN (SELECT entity, MAX(ts) m FROM events GROUP BY entity) x ON e.entity=x.entity AND e.ts=x.m"):
        last[e] = (ts, s)
    for e, (ts, s) in last.items():
        if e not in meta: continue
        u, dc, sc, name = meta[e]
        if not L.tracked(e, dc, sc): continue
        name = name or e
        dur = now - ts
        if s == "#num" or dur < 1200: continue          # numeric entity, or too fresh to call
        goal = L.goal_for(e, dc, u, name)
        known = {r[0] for r in db.execute("SELECT DISTINCT state FROM events WHERE entity=? AND ts<?", (e, ts))}
        first = db.execute("SELECT MIN(ts) FROM events WHERE entity=?", (e,)).fetchone()[0]
        if len(known) > 30: continue                     # free-text-ish sensor
        if s not in known and known and now - first > 3 * 86400:
            emit(f"ha:new:{e}:{s}", f"{name} is in a state it has never been in before: '{s}' (seen before: {', '.join(sorted(known))[:80]})",
                 6.0, ts, goal, {"entity": e, "state": s, "known_states": sorted(known)})
            continue
        kind, r = pick_baseline(db, "state_base", e, now, "frac, nb") if False else (None, None)
        how, hod = lt(now)
        frac = None; tier = None
        for k, bkt in (("how", how), ("hod", hod), ("all", 0)):
            r = db.execute("SELECT frac, nb FROM state_base WHERE entity=? AND kind=? AND bucket=? AND state=?", (e, k, bkt, s)).fetchone()
            if r is not None:
                tier, frac, nb = k, r[0], r[1]; break
            if db.execute("SELECT 1 FROM state_base WHERE entity=? AND kind=? AND bucket=? LIMIT 1", (e, k, bkt)).fetchone():
                tier, frac, nb = k, 0.0, 0; break
        if frac is not None and frac < (0.005 if tier == "all" else 0.02):
            when = {"how": "this hour of the week", "hod": "this hour of the day", "all": "ever"}[tier]
            emit(f"ha:rare:{e}:{s}", f"{name} is '{s}', which almost never happens {when} ({frac*100:.1f}% of the time)",
                 min(9.0, -math.log10(frac + 0.002) * 2), ts, goal, {"entity": e, "state": s, "frac": round(frac, 4), "tier": tier})
        if away_long:
            r = db.execute("SELECT frac, nb FROM state_base WHERE entity=? AND kind='away' AND state=?", (e, s)).fetchone()
            if db.execute("SELECT 1 FROM state_base WHERE entity=? AND kind='away' AND nb>=12 LIMIT 1", (e,)).fetchone():
                af = r[0] if r else 0.0
                if af < 0.02:
                    emit(f"ha:away:{e}:{s}", f"While nobody is home, {name} is '{s}' (that is {af*100:.1f}% of away time)",
                         min(9.0, -math.log10(af + 0.002) * 2), ts, goal, {"entity": e, "state": s, "away_frac": round(af, 4)}, True)
        rr = db.execute("SELECT n, p95, mx FROM runs WHERE entity=? AND state=?", (e, s)).fetchone()
        if rr:
            tot = db.execute("SELECT frac FROM state_base WHERE entity=? AND kind='all' AND bucket=0 AND state=?", (e, s)).fetchone()
            if tot and tot[0] < 0.25 and dur > max(2 * rr[1], 1.2 * rr[2], 1800):
                emit(f"ha:run:{e}:{s}", f"{name} has been '{s}' for {dur/3600:.1f}h; its longest run before was {rr[2]/3600:.1f}h",
                     min(9.0, dur / max(rr[2], 1) * 3), ts, goal, {"entity": e, "state": s, "hours": round(dur / 3600, 1), "p95_h": round(rr[1] / 3600, 2), "max_h": round(rr[2] / 3600, 2), "past_runs": rr[0]})

    # ---------- combination: nobody home + several things off
    aw = [f for f in found if f[6]]
    if away_long and len(aw) >= 2:
        ents = sorted({f[5].get("entity", "?") for f in aw})
        key = "ha:combo:away:" + hashlib.md5(",".join(ents).encode()).hexdigest()[:8]
        emit(key, f"Nobody has been home since {fmt(away_since)} AND {len(aw)} things look off: " + "; ".join(f[1] for f in sorted(aw, key=lambda f: -f[2])[:4]),
             min(10.0, 5.0 + len(aw) / 2 + max(f[2] for f in aw) / 5), min(f[3] for f in aw), "House healthy", {"entities": ents, "away_since": away_since, "items": [f[1] for f in aw]})

    new = 0
    # away-only anomalies are only meaningful together: they surface through the combo row, never alone
    found = [f for f in found if not f[6]] + [f for f in found if f[6] and f[0].startswith("ha:combo")]
    for key, what, how, since, goal, raw, _ in found:
        if dry: print(f"{how:5.1f} {what}"); continue
        new += L.add_observation(db, "ha", key, what, how, since, goal, raw, now=now)
    if not dry: db.commit()
    return len(found), new

if __name__ == "__main__":
    dry = "--dry" in sys.argv
    n, new = run(dry=dry)
    print(f"{time.strftime('%Y-%m-%dT%H:%M:%S')} detect: active={n} new={new}")
