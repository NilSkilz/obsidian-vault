#!/usr/bin/env python3
"""Lookout HA collector: long-running listener on the HA websocket.

Every state_changed is seen. Numeric values are downsampled to 5-minute means
(written when the bucket closes; entities that stayed silent get an hourly
carry-forward so baselines have no holes). Non-numeric states are stored as
transitions only. Writes to ~/.local/state/lookout/lookout.db.
Supervised by lookout-supervise.sh (cron). Touches a heartbeat log line each flush.
"""
import json, os, socket, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ha_ws, lookout_lib as L

BUCKET = 300
RETENTION_DAYS = 90
LOG = os.path.expanduser("~/.local/state/jarvis-lookout-ha.log")

def log(msg):
    with open(LOG, "a") as f:
        f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S')} {msg}\n")
    # keep the log small
    try:
        if os.path.getsize(LOG) > 2_000_000:
            with open(LOG) as f: tail = f.readlines()[-2000:]
            with open(LOG, "w") as f: f.writelines(tail)
    except OSError:
        pass

class Collector:
    def __init__(self):
        self.db = L.connect()
        self.meta = {}        # entity -> (dclass, sclass, unit)
        self.acc = {}         # entity -> [sum, n] for the open bucket
        self.last_state = {}  # entity -> last stored non-numeric state
        self.last_val = {}    # entity -> last numeric value
        self.last_write = {}  # entity -> ts of last sample written
        self.bucket = int(time.time()) // BUCKET
        self.nev = 0
        self.db.execute("INSERT OR IGNORE INTO meta VALUES('collector_start', ?)", (str(int(time.time())),)); self.db.commit()
        self.last_commit = time.time()
        for e, s in self.db.execute("SELECT entity, state FROM events e WHERE ts=(SELECT MAX(ts) FROM events WHERE entity=e.entity)"):
            self.last_state[e] = s

    def note_entity(self, st):
        e = st["entity_id"]
        a = st.get("attributes") or {}
        m = (a.get("device_class"), a.get("state_class"), a.get("unit_of_measurement"))
        if self.meta.get(e) != m:
            self.meta[e] = m
            self.db.execute("INSERT OR REPLACE INTO entities(entity,unit,dclass,sclass,name,first_seen) "
                            "VALUES(?,?,?,?,?,COALESCE((SELECT first_seen FROM entities WHERE entity=?),?))",
                            (e, m[2], m[0], m[1], a.get("friendly_name"), e, int(time.time())))

    def handle(self, st, ts=None):
        if not st: return
        e = st["entity_id"]
        self.note_entity(st)
        dclass, sclass, _ = self.meta[e]
        if not L.stored(e, dclass, sclass): return
        ts = ts or int(time.time())
        s = st["state"]
        f = L.to_float(s)
        if f is not None:
            a = self.acc.setdefault(e, [0.0, 0])
            a[0] += f; a[1] += 1
            self.last_val[e] = f
            if self.last_state.get(e) not in (None, "#num"):
                self.db.execute("INSERT INTO events VALUES(?,?,?)", (ts, e, "#num"))
                self.last_state[e] = "#num"
        else:
            if self.last_state.get(e) != s:
                self.db.execute("INSERT INTO events VALUES(?,?,?)", (ts, e, s[:100]))
                self.last_state[e] = s
                self.nev += 1
            self.last_val.pop(e, None)

    def flush(self, force=False):
        nb = int(time.time()) // BUCKET
        if nb == self.bucket and not force: return
        ts = self.bucket * BUCKET
        rows = []
        hourly_due = (self.bucket % 12 == 0)
        for e, (s, n) in self.acc.items():
            rows.append((ts, e, round(s / n, 4))); self.last_write[e] = ts
        if hourly_due:
            for e, v in self.last_val.items():
                if e not in self.acc and ts - self.last_write.get(e, 0) >= 3300:
                    rows.append((ts, e, v)); self.last_write[e] = ts
        self.db.executemany("INSERT INTO samples VALUES(?,?,?)", rows)
        self.db.commit()
        self.acc = {}
        self.bucket = nb
        if nb % 288 == 0:  # daily prune
            cut = int(time.time()) - RETENTION_DAYS * 86400
            self.db.execute("DELETE FROM samples WHERE ts<?", (cut,))
            self.db.execute("DELETE FROM events WHERE ts<?", (cut,))
            self.db.commit()
        log(f"flush bucket rows={len(rows)} entities={len(self.meta)} transitions_since_start={self.nev}")

def run():
    env = ha_ws.read_env()
    url = env["HA_URL"].replace("http://", "ws://").replace("https://", "wss://") + "/api/websocket"
    c = Collector()
    ws = ha_ws.WS(url)
    ws.sock.settimeout(40)
    assert ws.recv()["type"] == "auth_required"
    ws.send({"type": "auth", "access_token": env["HA_TOKEN"]})
    if ws.recv()["type"] != "auth_ok":
        raise RuntimeError("auth failed")
    ws.send({"id": 1, "type": "subscribe_events", "event_type": "state_changed"})
    ws.send({"id": 2, "type": "get_states"})
    log("connected, subscribed")
    pings = 0; pid = 100
    while True:
        try:
            m = ws.recv()
            pings = 0
        except socket.timeout:
            pings += 1
            if pings > 2: raise RuntimeError("no traffic and no pong")
            pid += 1; ws.send({"id": pid, "type": "ping"})
            c.flush(); c.db.commit(); c.last_commit = time.time()
            continue
        if m.get("type") == "event":
            c.handle((m.get("event", {}).get("data") or {}).get("new_state"))
        elif m.get("id") == 2 and m.get("type") == "result" and m.get("success"):
            for st in m["result"]: c.handle(st)
            log(f"initial states loaded: {len(m['result'])}")
        c.flush()
        if time.time() - c.last_commit > 10:  # never hold the write lock for long
            c.db.commit(); c.last_commit = time.time()

def main():
    backoff = 5
    while True:
        try:
            run()
        except Exception as e:
            log(f"disconnected: {type(e).__name__}: {e}; retry in {backoff}s")
        time.sleep(backoff)
        backoff = min(backoff * 2, 120)

if __name__ == "__main__":
    main()
