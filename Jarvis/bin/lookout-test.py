#!/usr/bin/env python3
"""Lookout regression test: copies the live DB, injects known anomalies, and
checks the detector catches them (and that private entities never appear)."""
import importlib, os, shutil, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lookout_lib as L
tmp = tempfile.mkdtemp(prefix="lookout-test-")
shutil.copy(L.DB_PATH, tmp + "/t.db"); L.DB_PATH = tmp + "/t.db"
det = importlib.import_module("lookout-detect")
db = L.connect(); now = int(time.time())
fails = []
def check(name, ok): print(("PASS " if ok else "FAIL ") + name); (not ok) and fails.append(name)

def found(): 
    import io, contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): det.run(now=now, dry=True)
    return buf.getvalue()

# numeric spike (use a sensor with a real hour-of-day baseline)
e, med, sp = db.execute("select entity,med,spread from baselines where kind='hod' and spread>0.5 and entity like 'sensor.%' limit 1").fetchone()
db.execute("delete from samples where entity=? and ts>?", (e, now - 3 * 3600))
for k in range(7): db.execute("insert into samples values(?,?,?)", (now - 1700 + k * 280, e, med + 9 * sp))
# never-seen state
x = db.execute("select entity from state_base where kind='all' and entity like 'switch.%' limit 1").fetchone()[0]
db.execute("delete from events where entity=?", (x,))
db.execute("insert into events values(?,?,?)", (now - 5 * 86400, x, "on")); db.execute("insert into events values(?,?,?)", (now - 1300, x, "exploded"))
# long minority-state run
b = db.execute("select entity from runs where state='unavailable' and n>=8 limit 1").fetchone()[0]
db.execute("delete from events where entity=?", (b,))
db.execute("insert into events values(?,?,?)", (now - 6 * 86400, b, "unavailable")); db.execute("insert into events values(?,?,?)", (now - 5 * 86400, b, "on")); db.execute("insert into events values(?,?,?)", (now - 40 * 3600, b, "unavailable"))
db.commit()
out = found()
check("numeric spike flagged", e in out or any(w in out for w in ("unusually high",)))
check("never-seen state flagged", "never been in before: 'exploded'" in out)
check("long run flagged", "for 40.0h" in out)
# nobody home for 2h + anomalies => combo
for p in ("person.rob_stokes", "person.aimee", "person.dexter", "person.logan"):
    db.execute("delete from events where entity=? and ts>?", (p, now - 8000)); db.execute("insert into events values(?,?,?)", (now - 7200, p, "not_home"))
db.commit()
out2 = found()
check("away combo flagged or quiet (needs 2+ away anomalies)", "Nobody has been home" in out2 or "while nobody is home" not in out2)
check("no person/phone narration", not any(w in (out + out2).lower() for w in ("iphone", "aimee", "dexter", "logan", "person.")))
print("FAILED: " + ", ".join(fails) if fails else "all passed"); sys.exit(1 if fails else 0)
