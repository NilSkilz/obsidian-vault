#!/usr/bin/env python3
"""One-off (re-runnable) Lookout backfill from the HA recorder, so baselines
start with ~10 days of history instead of zero. Usage: lookout-backfill.py [days]
Only fills time ranges before the collector's first sample, so it is safe to rerun."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ha_ws, lookout_lib as L

days = int(sys.argv[1]) if len(sys.argv) > 1 else 10
env = ha_ws.read_env()
ws = ha_ws.WS(env["HA_URL"].replace("http", "ws", 1) + "/api/websocket")
ws.sock.settimeout(300)
assert ws.recv()["type"] == "auth_required"
ws.send({"type": "auth", "access_token": env["HA_TOKEN"]}); assert ws.recv()["type"] == "auth_ok"
def call(i, msg):
    msg["id"] = i; ws.send(msg)
    while True:
        r = ws.recv()
        if r.get("id") == i and r.get("type") == "result": return r
states = call(1, {"type": "get_states"})["result"]
db = L.connect()
meta = {}
ents = []
for st in states:
    a = st.get("attributes") or {}
    e = st["entity_id"]
    if not L.stored(e, a.get("device_class"), a.get("state_class")): continue
    meta[e] = a
    ents.append(e)
    db.execute("INSERT OR IGNORE INTO entities(entity,unit,dclass,sclass,name,first_seen) VALUES(?,?,?,?,?,?)",
               (e, a.get("unit_of_measurement"), a.get("device_class"), a.get("state_class"), a.get("friendly_name"), int(time.time())))
row = db.execute("SELECT v FROM meta WHERE k='collector_start'").fetchone()
end_s = int(row[0]) if row else int(time.time())
start = int(time.time()) - days * 86400
# idempotent: drop whatever an earlier backfill wrote before the collector's range
db.execute("DELETE FROM samples WHERE ts<?", (end_s,)); db.execute("DELETE FROM events WHERE ts<?", (end_s,))
iso = lambda t: time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime(t))
tot_s = tot_e = 0
B = 300
for i in range(0, len(ents), 40):
    chunk = ents[i:i+40]
    r = call(10 + i, {"type": "history/history_during_period", "start_time": iso(start), "end_time": iso(end_s),
                      "entity_ids": chunk, "minimal_response": True, "no_attributes": True, "significant_changes_only": False})
    if not r.get("success"): print("fail", r.get("error")); continue
    for e, rows in (r["result"] or {}).items():
        buckets = {}; last = None
        for row in rows:
            s = row.get("s") or row.get("state"); lc = row.get("lu") or row.get("last_updated") or row.get("lc")
            if s is None or lc is None: continue
            if isinstance(lc, str):
                import datetime
                lc = datetime.datetime.fromisoformat(lc).timestamp()
            ts = int(lc)
            f = L.to_float(s)
            if f is not None:
                b = ts // B * B
                a = buckets.setdefault(b, [0.0, 0]); a[0] += f; a[1] += 1
                if last not in (None, "#num"):
                    db.execute("INSERT INTO events VALUES(?,?,?)", (ts, e, "#num")); tot_e += 1
                last = "#num"
            elif s != last:
                db.execute("INSERT INTO events VALUES(?,?,?)", (ts, e, s[:100])); tot_e += 1
                last = s
        for b, (sm, n) in buckets.items():
            db.execute("INSERT INTO samples VALUES(?,?,?)", (b, e, round(sm / n, 4))); tot_s += 1
db.commit()
print(f"backfilled samples={tot_s} events={tot_e} from {iso(start)} to {iso(end_s)}")
