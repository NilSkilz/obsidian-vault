"""Lookout shared plumbing: sqlite schema, observation rows, entity filtering.

Generic on purpose: any signal source (HA now; Tide, calendar, prices later)
writes `observations` rows through add_observation() and the digest/triage
stages never need to know where they came from.
"""
import json, os, sqlite3, time

STATE_DIR = os.path.expanduser("~/.local/state/lookout")
DB_PATH = os.path.join(STATE_DIR, "lookout.db")
DIGEST_DIR = os.path.join(STATE_DIR, "digest")

SCHEMA = """
CREATE TABLE IF NOT EXISTS samples(ts INTEGER, entity TEXT, v REAL);          -- numeric, 5 min buckets
CREATE INDEX IF NOT EXISTS ix_samples ON samples(entity, ts);
CREATE TABLE IF NOT EXISTS events(ts INTEGER, entity TEXT, state TEXT);       -- non-numeric state transitions
CREATE INDEX IF NOT EXISTS ix_events ON events(entity, ts);
CREATE TABLE IF NOT EXISTS entities(entity TEXT PRIMARY KEY, unit TEXT, dclass TEXT, sclass TEXT, name TEXT, first_seen INTEGER);
CREATE TABLE IF NOT EXISTS baselines(entity TEXT, kind TEXT, bucket INTEGER, n INTEGER, med REAL, spread REAL, PRIMARY KEY(entity,kind,bucket));
CREATE TABLE IF NOT EXISTS state_base(entity TEXT, kind TEXT, bucket INTEGER, state TEXT, frac REAL, nb INTEGER, PRIMARY KEY(entity,kind,bucket,state));
CREATE TABLE IF NOT EXISTS runs(entity TEXT, state TEXT, n INTEGER, p95 REAL, mx REAL, PRIMARY KEY(entity,state));
CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT);
CREATE TABLE IF NOT EXISTS observations(
  id INTEGER PRIMARY KEY AUTOINCREMENT, source TEXT, key TEXT, ts INTEGER, last_seen INTEGER,
  what TEXT, how_unusual REAL, since INTEGER, goal TEXT, raw TEXT, digested INTEGER DEFAULT 0);
CREATE INDEX IF NOT EXISTS ix_obs ON observations(key, ts);
"""

SKIP_DOMAINS = {"update", "button", "event", "automation", "script", "scene", "sun", "tts", "stt",
                "conversation", "todo", "notify", "text", "time", "zone", "input_datetime",
                "person", "device_tracker", "timer_list", "assist_satellite", "weather"}
SKIP_DCLASS = {"timestamp", "date", "enum"}

# Family privacy: anything that is really a person's phone/watch/location, or
# named for Aimee or the kids, is never stored or narrated. Presence only ever
# enters as the aggregate 'nobody home' flag from person.* states.
PRIVATE_PATTERNS = ("iphone", "ipad", "phone", "wi_fi", "wifi_connection", "focus", "watch", "ssid", "steps",
                    "geocoded", "activity", "aimee", "dexter", "logan", "_dot", "location")

def private(entity, name=None):
    n = (entity + " " + (name or "")).lower().replace(" ", "_")
    return any(p in n for p in PRIVATE_PATTERNS)

def connect():
    os.makedirs(STATE_DIR, exist_ok=True)
    db = sqlite3.connect(DB_PATH, timeout=30)
    db.execute("PRAGMA journal_mode=WAL")
    db.executescript(SCHEMA)
    return db

def domain(entity):
    return entity.split(".", 1)[0]

def tracked(entity, dclass=None, sclass=None):
    """Should this entity be learned/flagged at all?"""
    if domain(entity) in SKIP_DOMAINS: return False
    if private(entity): return False
    if dclass in SKIP_DCLASS: return False
    if sclass == "total_increasing": return False
    return True

def stored(entity, dclass=None, sclass=None):
    """Collected into the DB (trackable entities plus person.*, which is only
    ever used for the aggregate 'nobody home' flag and never narrated)."""
    return domain(entity) == "person" or tracked(entity, dclass, sclass)

def to_float(s):
    try:
        f = float(s)
        return f if f == f and abs(f) != float("inf") else None
    except (TypeError, ValueError):
        return None

def goal_for(entity, dclass=None, unit=None, name=""):
    n = (entity + " " + (name or "")).lower()
    if any(k in n for k in ("mg4", "ev_", "pod", "charger")): return "House healthy (EV)"
    if dclass in ("battery",) or "unavailable" in n: return "Infra up"
    return "House healthy"

def add_observation(db, source, key, what, how_unusual, since, goal, raw, now=None, dedupe_h=24):
    """Insert an observation unless the same key was recorded within dedupe_h
    and has not become materially (+50%) more unusual. Returns True if new."""
    now = now or int(time.time())
    row = db.execute("SELECT id, how_unusual FROM observations WHERE key=? AND ts>? ORDER BY ts DESC LIMIT 1",
                     (key, now - dedupe_h * 3600)).fetchone()
    if row:
        db.execute("UPDATE observations SET last_seen=? WHERE id=?", (now, row[0]))
        if how_unusual < row[1] * 1.5:
            return False
    db.execute("INSERT INTO observations(source,key,ts,last_seen,what,how_unusual,since,goal,raw) VALUES(?,?,?,?,?,?,?,?,?)",
               (source, key, now, now, what, round(how_unusual, 2), since, goal, json.dumps(raw, default=str)))
    return True
