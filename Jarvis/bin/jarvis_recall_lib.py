"""Shared bits for jarvis-recall (raw full-text recall layer, SQLite FTS5).

The db lives OUTSIDE the vault at ~/.local/state/jarvis-recall/recall.db, is never
committed, and is hidden from family sandboxes (SANDBOX_HIDE in bridge.py). It holds
Rob's verbatim chat + session transcripts, so it is Rob-only.
"""
import os, pathlib, sqlite3

HOME = pathlib.Path(os.path.expanduser("~"))
DB_DIR = HOME / ".local/state/jarvis-recall"
DB_PATH = DB_DIR / "recall.db"
CHAT_LOG = HOME / ".local/state/jarvis-bridge/conversation.log"
SESSION_GLOB_ROOT = HOME / ".claude/projects"

# Hard-coded exclusions. Anything whose path contains one of these is never indexed,
# and the test asserts none appear in the db.
EXCLUDE_SUBSTRINGS = [
    "/home/jarvis/family/",
    "/family/aimee",
    "Private/Aimee",
    ".claude-projects",
    "whatsapp-aimee",
]
EXCLUDE_CHAT_RE = r"conversation-[^/]+\.log$"   # conversation-aimee.log and any other per-person log


def is_excluded_path(p):
    import re
    s = str(p)
    if re.search(EXCLUDE_CHAT_RE, s):
        return True
    return any(x in s for x in EXCLUDE_SUBSTRINGS)


SCHEMA = """
CREATE TABLE IF NOT EXISTS docs(
  id INTEGER PRIMARY KEY,
  source TEXT NOT NULL,        -- 'chat' | 'session'
  path TEXT NOT NULL,
  session_id TEXT,
  project TEXT,
  topic TEXT,
  role TEXT,                   -- rob | jarvis | user | assistant | tool_use | tool_result
  ts TEXT,                     -- ISO 'YYYY-MM-DD HH:MM' (UTC for sessions, local for chat)
  ts_approx INTEGER DEFAULT 0, -- 1 = inherited from the previous timed message
  line INTEGER,                -- 1-based line in path
  offset INTEGER,              -- byte offset of that line
  text TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS docs_path ON docs(path, offset);
CREATE INDEX IF NOT EXISTS docs_ts ON docs(ts);
CREATE VIRTUAL TABLE IF NOT EXISTS docs_fts USING fts5(
  text, content='docs', content_rowid='id', tokenize='porter unicode61'
);
CREATE TRIGGER IF NOT EXISTS docs_ai AFTER INSERT ON docs BEGIN
  INSERT INTO docs_fts(rowid, text) VALUES (new.id, new.text);
END;
CREATE TRIGGER IF NOT EXISTS docs_ad AFTER DELETE ON docs BEGIN
  INSERT INTO docs_fts(docs_fts, rowid, text) VALUES('delete', old.id, old.text);
END;
CREATE TABLE IF NOT EXISTS sources(
  path TEXT PRIMARY KEY,
  mtime REAL, size INTEGER,
  byte_offset INTEGER,         -- resume point
  line_no INTEGER,             -- lines consumed before byte_offset
  tail_hash TEXT,              -- hash of the 256 bytes before byte_offset (detects rewrites)
  last_ts TEXT
);
"""


def connect(create=False):
    if create:
        DB_DIR.mkdir(parents=True, exist_ok=True)
        os.chmod(DB_DIR, 0o700)
    db = sqlite3.connect(str(DB_PATH))
    db.execute("PRAGMA journal_mode=WAL")
    db.executescript(SCHEMA) if create else None
    if create and DB_PATH.exists():
        os.chmod(DB_PATH, 0o600)
    return db
