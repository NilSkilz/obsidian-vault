#!/usr/bin/env python3
"""Jarvis Telegram bridge, agentic, streamed ack-then-work-in-background.

Long-polls Telegram. The poll loop NEVER blocks: each of Rob's messages is
queued and handled by a single background worker, so Telegram stays responsive
while a job runs. Each message is handed to an agentic `claude -p` run inside
the vault, streamed as `stream-json`. That run has full tools and
skip-permissions, so it actually DOES the work (edits code, runs commands,
pushes, updates the vault) end to end. The typing indicator carries the
"working" signal while the job runs; the final summary is sent once the work is
done. The up-front ack is the model's own streamed opening line, sent live as
it lands (Rob asked for natural voice over canned lines, 2026-08-21); a canned
fallback fires only if the model is slow to speak. Set JARVIS_ACK=0 to silence
acks entirely. The typing indicator is kept alive throughout. When it says it
did something, it did.

Continuity comes from a rolling conversation buffer fed into each prompt, not
from a persistent Claude process, so the whole thing survives a model swap and
stays cheap ("stateless engine, stateful memory").

Jobs are processed one at a time. A plain text message that lands while a job
is running is FOLDED INTO the live run (written to the running claude process
over stdin as a new user message, --input-format stream-json), so the model
sees it mid-work and adjusts, exactly like typing into Claude Code while it's
busy (Rob asked for this, 2026-08-24). Media messages (voice/photo/file) still
queue behind the current job with a holding line, since they need downloading
or transcribing first, as does anything that arrives once the run is past the
point of accepting input. The queue keeps two agentic runs from fighting over
the same git repo.

A run is never killed just for taking a while (changed 2026-10-02, after the
old hard 15-min cap truncated a healthy card-writing run mid-file): the
watchdog fires only on 15 minutes of SILENCE (no stream output, i.e. genuinely
wedged) or at a 2-hour hard ceiling. Heartbeats keep reporting real progress
every 15 minutes for as long as the run goes, and /stop from Rob kills the
live run on the spot and flushes the queue.

Config: ~/.config/jarvis/telegram.env  (TELEGRAM_BOT_TOKEN, TELEGRAM_ALLOWED_CHAT)
State:  ~/.local/state/jarvis-bridge/  (offset, conversation.log, bridge.log)
"""
import json
import os
import pathlib
import queue
import random
import re
import shutil
import subprocess
import tempfile
import threading
import time
import urllib.parse
import urllib.request

HOME = pathlib.Path.home()
CONF = HOME / ".config/jarvis/telegram.env"
STATE = HOME / ".local/state/jarvis-bridge"
VAULT = "/data/memory"
PROJECTS = "/home/jarvis/projects"
# Family members (anyone who isn't Rob) run in their own workspace, NOT the vault.
# That's what keeps the two directions private: a session cwd'd in /data/memory loads
# CLAUDE.md, the auto-memory index and can read every vault file, which is exactly how
# Rob's rope-dye notes surfaced in Aimee's thread (2026-08-29). Each person gets
# /home/jarvis/family/<name>/ with a voice-only CLAUDE.md and a deny-list settings.json.
FAMILY = pathlib.Path("/home/jarvis/family")
FAMILY_TEMPLATE = FAMILY / "_template"
MODEL = os.environ.get("JARVIS_MODEL", "claude-fable-5-2")  # model that talks to Rob; override via JARVIS_MODEL in run.sh
# Usage-aware model choice: usage.sh reads the plan-usage endpoint and returns
# the model to use (drops to Opus 5.5 once the Fable weekly limit crosses 80%,
# Rob's "use the best tool but never hit the limits", 2026-08-21). Cached so we
# don't hit the endpoint on every message. JARVIS_MODEL_AUTO=0 pins MODEL.
USAGE_SH = f"{VAULT}/Jarvis/bin/usage.sh"
MODEL_AUTO = os.environ.get("JARVIS_MODEL_AUTO", "1") == "1"
MODEL_CACHE_TTL = 300
_model_cache = {"model": MODEL, "ts": 0.0}
BUFFER_TURNS = 16          # recent lines fed back for conversational continuity (family logs; Rob gets topic threads)
# --- Topic-threaded working memory (Rob's design, 1 Sept 2026; see topic-context-design.md) ---
# Each entry in Rob's conversation.log carries a topic slug prefix ([rope], [work]...).
# Context per reply = flat recency tail + the matched topic's thread + an index of the
# other open threads. A cheap haiku call classifies each incoming message; on any
# failure it falls back to the current topic (sticky), so classification can never
# break the exchange. Family logs stay on the plain flat buffer for now.
FLAT_LINES = 8             # cross-topic recency tail: keeps pronouns and "yes do that" working after a switch
THREAD_ENTRIES = 20        # entries of the matched topic fed back as priority context
THREAD_MAX_LINES = 80      # hard cap on the thread section so one huge reply can't flood the prompt
TOPIC_RE = re.compile(r"^\[([a-z0-9][a-z0-9-]{0,23})\] ")
STAMP_RE = re.compile(r"^\S+ \[([^\]]+)\]: ")
CLASSIFY_MODEL = os.environ.get("JARVIS_CLASSIFY_MODEL", "claude-haiku-4-5-20251001")
CLASSIFY_TIMEOUT = 30
# Broad tags (Rob, 14 Oct 2026): slugs are narrow ("ha-ev-dashboard", "car-charging-dashboard"),
# so a message filed under one thread lost sight of a sibling thread on the same subject
# (he said "it should be charging" mid-road-trip and I quoted the home rate, because this
# morning's away-charging plan lived under a different slug). Each slug now also carries
# 1-3 broad tags (car, rope, work...) in topic-tags.json; parked threads that share a tag
# with the current one and were touched recently get their tails pulled in as context.
TOPIC_TAGS_FILE = STATE / "topic-tags.json"
RELATED_DAYS = 3           # only pull in sibling threads touched this recently
RELATED_THREADS = 2        # at most this many sibling threads
RELATED_ENTRIES = 8        # entries per sibling thread
RELATED_MAX_LINES = 30     # line cap per sibling thread
TAG_RE = re.compile(r"[a-z0-9][a-z0-9-]{0,15}")
# When the conversation switches away from a topic, a background subagent sweeps the
# parked thread and promotes anything durable to the vault (Rob's addition, 1 Sept 2026).
PROMOTE_MODEL = os.environ.get("JARVIS_PROMOTE_MODEL", "claude-sonnet-5")
PROMOTE_TIMEOUT = 480
PROMOTE_MIN_LINES = 6      # skip the sweep if the thread has barely grown since its last one
CLAUDE_IDLE = 900          # kill a run only after 15 min of SILENCE (no stream output),
                           # i.e. genuinely wedged. Until 2026-10-02 this was a hard cap on
                           # TOTAL runtime, which killed a healthy 40-min card-writing run
                           # mid-file; a run that is streaming tool calls is alive, let it work.
CLAUDE_MAX = 7200          # absolute ceiling (2 h) so a runaway agent can't burn the weekly
                           # usage limit unattended. Heartbeats keep Rob posted along the way
                           # and /stop kills a run sooner if he's seen enough.
ACK_ENABLED = os.environ.get("JARVIS_ACK", "1") == "1"  # stream the model's opening line as the ack (on by default since 2026-08-21; Rob wants natural voice, not canned)
ACK_GRACE = 25             # if the model hasn't spoken by now, send a canned ack so Rob has confirmation.
                           # Raised 15->25 (2026-08-24): the canned one-liners read as uncanny valley to Rob,
                           # so give the real streamed opening line every chance to win the race.
LONG_JOB_NOTICE = 30       # ack-off middle ground: if still working after this long and we've said nothing, drop ONE light "still on it" line
TYPING_EVERY = 4           # refresh the typing indicator this often while working
# Progress heartbeats on genuinely long runs. The ack tells Rob the run STARTED;
# nothing then tells him it's still alive, so a 10-min infra dig and a hung
# container look identical from the phone (exactly what happened 2026-08-21/22).
# These fire regardless of whether the ack went out, unlike LONG_JOB_NOTICE.
# Since 2026-08-24 each beat is a REAL progress summary, not a canned line: the
# worker run's tool calls are logged as they stream past, and a quick no-tools
# claude run turns that log into one natural "here's where I actually am" line
# (Rob: "still on it" is dead air, tell me what's happened so far). The canned
# line survives only as the fallback if the summarizer fails or comes back empty.
HEARTBEAT_AT = (180, 600)  # seconds into a run: 3 min, then 10 min
HEARTBEAT_EVERY = 900      # after the listed marks, keep beating every 15 min: long runs are
                           # allowed now, so the "alive and here's where I am" signal must not
                           # stop at the 10-minute beat
PROGRESS_MODEL = os.environ.get("JARVIS_PROGRESS_MODEL", "claude-sonnet-5")
PROGRESS_TIMEOUT = 75      # summarizer is a one-liner from a short log; if it can't do it in this, fall back
# Absolute path so it works under a minimal PATH too.
CLAUDE_BIN = shutil.which("claude") or str(HOME / ".local/bin/claude")
# Voice-note transcription: a standalone faster-whisper helper in its own venv,
# so bridge.py stays stdlib-only and the heavy ML dep is isolated. Local + CPU,
# no cloud key. See transcribe.py.
WHISPER_PY = HOME / ".local/share/jarvis-whisper/venv/bin/python"
TRANSCRIBE_PY = pathlib.Path(__file__).resolve().parent / "transcribe.py"
TRANSCRIBE_TIMEOUT = 300   # 5 min; a long note on 4 CPU cores still finishes well inside this

STATE.mkdir(parents=True, exist_ok=True)
OFFSET_FILE = STATE / "offset"
CONVO = STATE / "conversation.log"
LOG = STATE / "bridge.log"

JOBS = queue.Queue()
BUSY = threading.Event()          # set while a job is actively running
CONVO_LOCK = threading.Lock()     # serialise conversation.log appends
# The live run's fold-in hook: while an agentic run is streaming, CURRENT holds
# a callable that writes a new user message into that run's stdin. The poll
# loop uses it to fold Rob's mid-job texts into the run instead of queueing
# them behind a holding message.
CURRENT = {"inject": None, "chat": None, "topic": None, "kill": None}
CURRENT_LOCK = threading.Lock()
# Photo batching (Rob, 2 Jan 2027: "if I send 20 pics... one per image is
# overload"). Photos don't go straight to JOBS: they pile up per chat in
# PHOTO_BUF and a flusher turns each pile into ONE job once no new photo has
# landed for PHOTO_QUIET seconds, so a gallery multi-select (or a run of quick
# snaps) gets one run and one reply. Capped at PHOTO_MAX per job.
PHOTO_BUF = {}                    # chat -> {"photos": [...], "texts": [...], "quoted", "last"}
PHOTO_LOCK = threading.Lock()
PHOTO_QUIET = float(os.environ.get("JARVIS_PHOTO_QUIET", "10"))
PHOTO_MAX = 30


def load_conf():
    conf = {}
    for line in CONF.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            conf[k.strip()] = v.strip()
    return conf


CONF_D = load_conf()
TOKEN = CONF_D["TELEGRAM_BOT_TOKEN"]
# Rob's own chat: the only place /allow and /deny are honoured, and where new-contact
# notices go. TELEGRAM_ALLOWED_CHAT is the legacy name for the same thing.
ROB_CHAT = (CONF_D.get("TELEGRAM_ALLOWED_CHAT") or CONF_D.get("TELEGRAM_CHAT_ID") or "").strip()
API = f"https://api.telegram.org/bot{TOKEN}"

# Who may talk to me (added 2026-08-28 when Rob gave Aimee the bot link). Before this the
# bridge was effectively open to ANY Telegram user, each treated as Rob with full tools.
# Now: known chats map to a person {name, role}; role "rob" = full agentic Jarvis,
# "adult" = trusted family member (Aimee), "kid" = no tools, family-safe. Unknown chats get a
# polite hold + Rob gets a ping with the chat id; `/allow <id> <name> [role]` from Rob's chat
# lets them in and replays their first message, `/deny <id>` drops them.
PEOPLE_FILE = HOME / ".config/jarvis/telegram-people.json"
PEOPLE_LOCK = threading.Lock()
PENDING = {}   # chat_id(str) -> {"name", "username", "text", "voice", "photo", "doc"}


def load_people():
    people = {}
    if PEOPLE_FILE.exists():
        try:
            people = json.loads(PEOPLE_FILE.read_text())
        except Exception:
            people = {}
    if ROB_CHAT and ROB_CHAT not in people:
        people[ROB_CHAT] = {"name": "Rob", "role": "rob"}
    return people


def save_people(people):
    PEOPLE_FILE.parent.mkdir(parents=True, exist_ok=True)
    PEOPLE_FILE.write_text(json.dumps(people, indent=2) + "\n")


PEOPLE = load_people()


def person_for(chat):
    with PEOPLE_LOCK:
        return PEOPLE.get(str(chat))


def log(msg):
    with LOG.open("a") as f:
        f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S')} {msg}\n")


def api(method, params=None, timeout=65):
    data = urllib.parse.urlencode(params or {}).encode()
    req = urllib.request.Request(f"{API}/{method}", data=data)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())
    except Exception as e:
        log(f"api {method} error: {e}")
        return None


def send(chat, text):
    api("sendMessage", {"chat_id": chat, "text": (text[:4000] or "(empty reply)")}, timeout=30)


def typing(chat):
    api("sendChatAction", {"chat_id": chat, "action": "typing"}, timeout=15)


def tg_download(file_id, suffix=None):
    """Resolve a Telegram file_id to a download URL and pull it to a temp file.
    Returns the local path, or None on any failure. Pass `suffix` to force the
    saved file's extension (e.g. from a document's original file_name), since
    Telegram's own file_path often has no meaningful extension for documents."""
    r = api("getFile", {"file_id": file_id}, timeout=30)
    if not r or not r.get("ok"):
        return None
    fp = (r.get("result") or {}).get("file_path")
    if not fp:
        return None
    url = f"https://api.telegram.org/file/bot{TOKEN}/{fp}"
    if suffix is None:
        suffix = os.path.splitext(fp)[1] or ".oga"
    dst = tempfile.NamedTemporaryFile(delete=False, suffix=suffix, prefix="jarvis-file-")
    try:
        with urllib.request.urlopen(url, timeout=90) as resp:
            shutil.copyfileobj(resp, dst)
        dst.close()
        return dst.name
    except Exception as e:
        log(f"tg_download error: {e}")
        try:
            dst.close()
            os.unlink(dst.name)
        except Exception:
            pass
        return None


WAKEWORD_INBOX = pathlib.Path("/home/jarvis/projects/artoo-wakeword/real_voice/inbox")
WAKEWORD_RE = re.compile(r"\b(r ?2|r-2|r ?two|artoo|art ?too|r ?5|r-5|arfive)\b", re.I)
# Whisper mangles "Hey Artoo" said casually ("Hey, I'll shoot", "Hey, I to here",
# 9 Dec 2026), so 3+ "hey"s in one note also counts as a wake-word batch.
HEY_RE = re.compile(r"\bhey\b", re.I)


def keep_wakeword_audio(path, text):
    """Voice notes get deleted after transcription, which binned Rob's first
    70s of real "Hey Artoo" samples (9 Dec 2026). If a transcript is mostly
    wake-word reps (3+ hits), keep the audio for training before the unlink."""
    try:
        t = text or ""
        if len(WAKEWORD_RE.findall(t)) < 3 and len(HEY_RE.findall(t)) < 3:
            return
        WAKEWORD_INBOX.mkdir(parents=True, exist_ok=True)
        dst = WAKEWORD_INBOX / (time.strftime("%Y%m%d-%H%M%S") + os.path.splitext(path)[1])
        shutil.copy2(path, dst)
        log(f"wakeword audio kept: {dst}")
    except Exception as e:
        log(f"wakeword keep error: {e}")


def transcribe_voice(voice):
    """Download a voice/audio/video note and transcribe it locally. Returns the
    transcript text, or "" if anything fails or it's inaudible."""
    log(f"voice file_id: {voice['file_id']}")  # full id, so a binned note can be re-downloaded
    path = tg_download(voice["file_id"])
    if not path:
        return ""
    try:
        proc = subprocess.run(
            [str(WHISPER_PY), str(TRANSCRIBE_PY), path],
            capture_output=True, text=True, timeout=TRANSCRIBE_TIMEOUT,
        )
        if proc.returncode != 0:
            log(f"transcribe rc={proc.returncode} err={(proc.stderr or '')[-300:]}")
            return ""
        text = proc.stdout.strip()
        keep_wakeword_audio(path, text)
        return text
    except subprocess.TimeoutExpired:
        log("transcribe timeout")
        return ""
    except Exception as e:
        log(f"transcribe error: {e}")
        return ""
    finally:
        try:
            os.unlink(path)
        except Exception:
            pass


def convo_file(person):
    # Rob keeps the original conversation.log; everyone else gets their own file, so
    # Aimee's thread never bleeds into Rob's continuity buffer (or vice versa).
    if not person or person.get("role") == "rob":
        return CONVO
    return STATE / f"conversation-{person['name'].lower()}.log"


def recent_buffer(person=None):
    f = convo_file(person)
    if not f.exists():
        return ""
    return "\n".join(f.read_text().splitlines()[-BUFFER_TURNS:])


def append_convo(line, person=None, topic=None):
    # The human's turns carry a timestamp so a later run can see how old the buffer is
    # (a Monday-evening chat must not read as "tonight" on Tuesday morning).
    name = (person or {}).get("name", "Rob")
    if line.startswith(f"{name}: "):
        line = f"{name} [{time.strftime('%a %d %b %H:%M')}]: " + line[len(name) + 2:]
    if topic:
        # Tag only the entry's first line; continuation lines inherit it at parse time.
        line = f"[{topic}] {line}"
    with CONVO_LOCK:
        with convo_file(person).open("a") as f:
            f.write(line.rstrip("\n") + "\n")


def entry_start(line, names):
    """If this log line starts a new entry, return (topic_or_None, line_without_tag).
    Else None (it's a continuation line of the entry above)."""
    topic = None
    rest = line
    m = TOPIC_RE.match(line)
    if m:
        topic = m.group(1)
        rest = line[m.end():]
    for n in names:
        if rest.startswith(f"{n}: ") or re.match(rf"^{re.escape(n)} \[[^\]]+\]: ", rest):
            return topic, rest
    # A tagged line is an entry start even if the speaker prefix looks odd.
    return (topic, rest) if topic else None


def parse_entries(person=None):
    """Group the conversation log into entries of {"topic", "lines"}. Untagged
    legacy entries get topic None: they show in the flat recency tail but belong
    to no thread (the backfill pass tags history; new lines are tagged at append)."""
    f = convo_file(person)
    if not f.exists():
        return []
    names = ((person or {}).get("name", "Rob"), "Jarvis")
    entries = []
    for line in f.read_text().splitlines():
        st = entry_start(line, names)
        if st is not None:
            entries.append({"topic": st[0], "lines": [st[1]]})
        elif entries:
            entries[-1]["lines"].append(line)
        else:
            entries.append({"topic": None, "lines": [line]})
    return entries


def entry_stamp(e):
    """The [Tue 01 Sep 18:14]-style stamp off an entry's first line, if it has one."""
    m = STAMP_RE.match(e["lines"][0]) if e["lines"] else None
    return m.group(1) if m else None


def stamp_time(stamp):
    """'Wed 14 Oct 08:20' -> epoch seconds (year inferred; stamps never sit in the future)."""
    if not stamp:
        return None
    try:
        now = time.localtime()
        t = time.strptime(f"{stamp} {now.tm_year}", "%a %d %b %H:%M %Y")
        ts = time.mktime(t)
        if ts > time.time() + 86400:
            ts = time.mktime(time.strptime(f"{stamp} {now.tm_year - 1}", "%a %d %b %H:%M %Y"))
        return ts
    except ValueError:
        return None


def load_topic_tags():
    try:
        return json.loads(TOPIC_TAGS_FILE.read_text())
    except Exception:
        return {}


def save_topic_tags(slug, tags):
    """Union new broad tags into a slug's tag set (max 4, newest kept)."""
    tags = [t for t in tags if TAG_RE.fullmatch(t) and t != slug and t != "general"]
    if not slug or slug == "general" or not tags:
        return
    with CONVO_LOCK:
        m = load_topic_tags()
        cur = [t for t in m.get(slug, []) if t not in tags] + tags
        m[slug] = cur[-4:]
        TOPIC_TAGS_FILE.write_text(json.dumps(m, indent=1, sort_keys=True))


def last_topic(person=None):
    """Most recent tagged entry's topic, or None if the log has no tags yet."""
    for e in reversed(parse_entries(person)):
        if e["topic"]:
            return e["topic"]
    return None


def topic_buffer(person, topic):
    """Three-layer context (Rob's topic-threaded working memory, 1 Sept 2026):
    the matched topic's thread as priority context, a flat recency tail so short
    confirmations survive a switch, and a one-line index of the parked threads."""
    entries = parse_entries(person)
    if not entries:
        return ""
    thread = []
    for e in [e for e in entries if e["topic"] == topic][-THREAD_ENTRIES:]:
        thread.extend(e["lines"])
    thread = thread[-THREAD_MAX_LINES:]
    flat = []
    for e in entries:
        flat.extend(e["lines"])
    flat = flat[-FLAT_LINES:]
    # Parked threads, most recently touched first, with the last stamp we know for each.
    seen = {}
    for i, e in enumerate(entries):
        t = e["topic"]
        if t and t != topic:
            seen[t] = (i, entry_stamp(e) or (seen.get(t) or (0, None))[1])
    parked = sorted(seen.items(), key=lambda kv: -kv[1][0])[:12]
    # Sibling threads: parked slugs sharing a broad tag with this one, touched recently.
    related = []
    tags_map = load_topic_tags() if not person or person.get("role") == "rob" else {}
    my_tags = set(tags_map.get(topic, []))
    if my_tags:
        cutoff = time.time() - RELATED_DAYS * 86400
        for t, (_, st) in sorted(seen.items(), key=lambda kv: -kv[1][0]):
            shared = my_tags & set(tags_map.get(t, []))
            ts = stamp_time(st)
            if not shared or not ts or ts < cutoff:
                continue
            lines = []
            for e in [e for e in entries if e["topic"] == t][-RELATED_ENTRIES:]:
                lines.extend(e["lines"])
            related.append((t, sorted(shared), lines[-RELATED_MAX_LINES:]))
            if len(related) >= RELATED_THREADS:
                break
    idx = ", ".join(t + (f" (last {s})" if s else "") for t, (_, s) in parked)
    parts = []
    if thread:
        parts.append(f"Current topic thread [{topic}], the conversation this message belongs to; treat it as the primary context:\n"
                     + "\n".join(thread))
    for t, shared, lines in related:
        parts.append(f"Related recent thread [{t}] (shares tag {', '.join(shared)} with this one; same subject, "
                     "different conversation. Use it for facts and plans already established, e.g. where/how he's doing the thing):\n"
                     + "\n".join(lines))
    parts.append("Last few lines across all topics (immediate recency, whatever the thread):\n" + "\n".join(flat))
    if idx:
        parts.append("Other open threads, parked. If he pivots back to one, pull its tail with: "
                     f"grep '^\\[<slug>\\]' {convo_file(person)} | tail -30\n"
                     f"Parked: {idx}")
    return "\n\n".join(parts)


def classify_topic(text, person):
    """Tag an incoming message with a topic slug: quick no-tools haiku call given
    the live thread list. Falls back to the current topic (sticky) on any failure,
    so a classifier hiccup can never break the exchange."""
    who = (person or {}).get("name", "Rob")
    entries = parse_entries(person)
    fallback = last_topic(person) or "general"
    seen = {}
    for i, e in enumerate(entries):
        if e["topic"] and e["lines"]:
            seen[e["topic"]] = (i, " ".join(e["lines"][0].split())[:100])
    tags_map = load_topic_tags()
    threads = [f"- {t} {{{', '.join(tags_map.get(t, []))}}}: {snip}"
               for t, (i, snip) in sorted(seen.items(), key=lambda kv: kv[1][0])[-15:]]
    vocab = sorted({x for v in tags_map.values() for x in v})
    flat = []
    for e in entries[-4:]:
        flat.extend(e["lines"])
    prompt = (
        "You tag chat messages with a topic slug so a conversation can be read as threads.\n\n"
        "Active threads (oldest first; slug {broad tags}: a line from the thread):\n"
        + ("\n".join(threads) or "(none yet)")
        + "\n\nLast lines of the conversation:\n" + "\n".join(flat[-8:])
        + f"\n\nNew message from {who}: {text[:1500]}\n\n"
        "Answer with ONE slug and nothing else. Reuse an active slug if the message continues that thread; "
        "short replies like \"yes do that\" continue the thread of the lines directly above. Only mint a new "
        "lowercase-kebab-case slug (max 20 chars) for a genuinely new subject. Use general for greetings or "
        "banter that belongs to no thread.\n\n"
        "Then give the thread 1-3 BROAD subject tags, so sibling threads on the same subject can be linked "
        "(e.g. any car, EV, charging or driving thread gets car; anything about rope gets rope). Prefer tags "
        "already in use: " + (", ".join(vocab) or "(none yet)") + ". Tags are single lowercase words or short "
        "kebab-case, broader than the slug.\n\n"
        "Output exactly one line: slug | tag1, tag2"
    )
    try:
        proc = subprocess.run(
            [CLAUDE_BIN, "-p", prompt, "--model", CLASSIFY_MODEL, "--allowedTools", ""],
            capture_output=True, text=True, timeout=CLASSIFY_TIMEOUT, cwd="/tmp",
        )
        out = (proc.stdout or "").strip().lower()
        line = out.splitlines()[-1] if out else ""
        head, _, tail = line.partition("|")
        slug = head.split()[-1].strip("`\"'.[]") if head.split() else ""
        if re.fullmatch(r"[a-z0-9][a-z0-9-]{0,23}", slug):
            try:
                save_topic_tags(slug, [t.strip(" `\"'.[]{}") for t in tail.split(",") if t.strip()])
            except Exception as e:
                log(f"save_topic_tags error: {e}")
            return slug
        log(f"classify_topic unusable output: {out[:80]!r}")
    except Exception as e:
        log(f"classify_topic error: {e}")
    return fallback


PROMOTED_FILE = STATE / "topics-promoted.json"
PROMOTE_RUNNING = threading.Lock()


def promote_topic(person, topic):
    """Rob's addition to the topic design (1 Sept 2026): when the conversation
    switches away from a topic, a background subagent sweeps the parked thread
    and promotes anything durable to the vault, so nothing important dies in
    working memory. One sweep at a time; a skipped sweep gets another chance the
    next time the topic parks. Never blocks or breaks the reply path."""
    if not topic or topic == "general":
        return
    try:
        promoted = json.loads(PROMOTED_FILE.read_text()) if PROMOTED_FILE.exists() else {}
    except Exception:
        promoted = {}
    entries = [e for e in parse_entries(person) if e["topic"] == topic]
    n_lines = sum(len(e["lines"]) for e in entries)
    if n_lines - int(promoted.get(topic, 0)) < PROMOTE_MIN_LINES:
        return
    if not PROMOTE_RUNNING.acquire(blocking=False):
        return
    thread_lines = []
    for e in entries[-40:]:
        thread_lines.extend(e["lines"])
    thread_text = "\n".join(thread_lines[-200:])

    def run():
        try:
            prompt = f"""You are Jarvis's memory-promotion subagent, working in Rob's vault ({VAULT}). Your persona, privacy rules and hard rules (including: no em dashes anywhere) load from CLAUDE.md in this directory and apply in full.

The Telegram conversation just switched away from the topic thread [{topic}]. Below is that thread. Your one job: promote anything DURABLE from it into the vault before it fades from working memory. Durable means decisions made, facts about people or projects, preferences Rob voiced, lessons learned, open commitments. Ephemeral chat, moods already logged, and anything the vault already records do NOT get duplicated; check before writing.

- Update the right existing file (People/, Projects/, Context/, Decisions/; Private/Rob/ for anything that must not reach Aimee) rather than creating new files, unless it is genuinely new ground.
- Small surgical edits, no rewrites.
- If you changed any file: git add the specific files, commit with a one-line message, then git pull --rebase and push. Another Jarvis run may hold the git lock; if a git command fails, wait 10 seconds and retry a couple of times, then give up gracefully (the change is still on disk).
- If nothing in the thread is durable (common for banter), change nothing and output exactly: nothing durable.
- Output at most two lines describing what you promoted.

The [{topic}] thread:
{thread_text}"""
            proc = subprocess.run(
                [CLAUDE_BIN, "-p", prompt, "--model", PROMOTE_MODEL, "--dangerously-skip-permissions"],
                capture_output=True, text=True, timeout=PROMOTE_TIMEOUT, cwd=VAULT,
            )
            out = " ".join((proc.stdout or "").split())[:200]
            log(f"promote[{topic}] rc={proc.returncode}: {out or '(no output)'}")
            if proc.returncode == 0:
                promoted[topic] = n_lines
                PROMOTED_FILE.write_text(json.dumps(promoted, indent=2) + "\n")
        except Exception as e:
            log(f"promote[{topic}] error: {e}")
        finally:
            PROMOTE_RUNNING.release()

    threading.Thread(target=run, daemon=True).start()


def pick_model():
    """Current chat model, usage-aware. Falls back to MODEL on any failure so a
    dead endpoint can never take the bridge down with it."""
    if not MODEL_AUTO:
        return MODEL
    now = time.time()
    if now - _model_cache["ts"] < MODEL_CACHE_TTL:
        return _model_cache["model"]
    _model_cache["ts"] = now  # even on failure, don't re-hit the endpoint for a while
    try:
        proc = subprocess.run([USAGE_SH, "model"], capture_output=True, text=True, timeout=25)
        m = (proc.stdout or "").strip()
        if m.startswith("claude-"):
            if m != _model_cache["model"]:
                log(f"usage-aware model switch: {_model_cache['model']} -> {m}")
            _model_cache["model"] = m
    except Exception as e:
        log(f"pick_model error: {e}")
    return _model_cache["model"]


def usage_stats():
    """Human usage summary for /stats. Deterministic, no claude run needed."""
    try:
        proc = subprocess.run([USAGE_SH, "summary"], capture_output=True, text=True, timeout=25)
        out = (proc.stdout or "").strip()
        return out or "(usage endpoint came back empty, try again in a minute)"
    except Exception as e:
        log(f"usage_stats error: {e}")
        return "(couldn't reach the usage endpoint just now, try again in a minute)"


def tool_call_detail(inp):
    """One human-readable fragment from a tool call's input, for the activity log."""
    if not isinstance(inp, dict):
        return ""
    for key in ("description", "file_path", "path", "pattern", "command", "prompt", "query", "url", "skill"):
        v = inp.get(key)
        if isinstance(v, str) and v.strip():
            return " ".join(v.split())[:110]
    return ""


def family_workspace(person):
    """Create/refresh the per-person workspace and return its path. The deny list is
    regenerated every run so newly added siblings' folders are covered too."""
    import json as _json, shutil
    name = person["name"].lower()
    ws = FAMILY / name
    (ws / ".claude").mkdir(parents=True, exist_ok=True)
    tmpl_md = FAMILY_TEMPLATE / "CLAUDE.md"
    if tmpl_md.exists() and not (ws / "CLAUDE.md").exists():
        shutil.copy(tmpl_md, ws / "CLAUDE.md")
    # Deny list retired 21 Oct 2026: adults run full-tool inside the bwrap sandbox
    # (sandbox_prefix), which is the real boundary. Kept as a file so old configs reset.
    (ws / ".claude" / "settings.json").write_text(_json.dumps({"permissions": {"deny": []}}, indent=2))
    return ws


# Adults get full Jarvis (Bash, servers, HA, code, skip-permissions; Rob's call 21 Oct
# 2026: "she needs to do everything I can do"), but run inside a bubblewrap mount namespace
# so Rob's private material simply doesn't exist for them. Enforced by the kernel, not by
# prompt rules or deny lists, so Bash can't route around it. bwrap is a userland copy
# (no root on this CT): ~/opt/sandbox, from the Debian bubblewrap .deb.
BWRAP = "/home/jarvis/opt/sandbox/usr/bin/bwrap"
HOME_DIR = pathlib.Path("/home/jarvis")
SANDBOX_HIDE = [
    # Rob's private vault areas + git history (which holds every old version of them)
    "/data/memory/Private/Rob", "/data/memory/Daily", "/data/memory/Weekly",
    "/data/memory/Archive", "/data/memory/.git",
    # Rob's chat logs, session transcripts, prompt history, scratch, personal stuff
    "/home/jarvis/.local/state/jarvis-bridge",
    "/home/jarvis/.local/state/jarvis-recall",   # raw verbatim recall index (Rob chat + sessions), Rob-only
    "/home/jarvis/tmp", "/home/jarvis/generated", "/home/jarvis/whatsapp-aimee",
    "/home/jarvis/.config/Bitwarden CLI",
]
# Claude Code's own working dirs: hold Rob's transcripts/snapshots, but the CLI must be
# able to write there (Bash breaks without shell-snapshots), so these get a WRITABLE
# throwaway tmpfs instead of a read-only one.
SANDBOX_SCRATCH = [
    "/home/jarvis/.claude/projects", "/home/jarvis/.claude/sessions",
    "/home/jarvis/.claude/session-env", "/home/jarvis/.claude/shell-snapshots",
    "/home/jarvis/.claude/tasks", "/home/jarvis/.claude/backups",
    "/home/jarvis/.claude/telemetry", "/home/jarvis/.claude/file-history",
    "/home/jarvis/.claude/todos", "/home/jarvis/.claude/debug",
]
SANDBOX_HIDE_FILES = [
    "/data/memory/CLAUDE.md",                      # Rob's spine, names private people
    "/home/jarvis/.bash_history",
    "/home/jarvis/.config/jarvis/icloud.env",      # Rob's email
    "/home/jarvis/.config/jarvis/mail-bin-senders.txt",
    "/home/jarvis/.config/jarvis/mail-bin-senders.txt.bak",
    "/home/jarvis/.config/jarvis/mail-job-senders.txt",
    "/home/jarvis/.config/jarvis/todoist.env",     # full Todoist incl. Wishlist; household MCP covers the rest
]


def sandbox_prefix(person, ws, binds=()):
    """bwrap argv prefix for an adult family session. Whole filesystem visible and
    writable as normal, with Rob's private paths (and the other family members' private
    pockets) masked by empty read-only tmpfs. Own PID namespace so `ps` can't show Rob's
    live prompts; private /tmp. `binds` = extra host paths to expose (Telegram attachments)."""
    name = person["name"].lower()
    hide = list(SANDBOX_HIDE)
    for d in FAMILY.iterdir() if FAMILY.exists() else []:
        if d.is_dir() and d.name not in (name, "_template"):
            hide.append(str(d))
    priv = pathlib.Path("/data/memory/Private")
    if priv.exists():
        for d in priv.iterdir():
            if d.is_dir() and d.name.lower() != name:
                hide.append(str(d))
    # Their own transcripts persist in their workspace instead of Rob's projects dir.
    own_projects = ws / ".claude-projects"
    own_projects.mkdir(exist_ok=True)
    argv = [BWRAP, "--die-with-parent", "--unshare-pid", "--bind", "/", "/",
            "--dev-bind", "/dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp"]
    # In the user namespace root-owned files show as nobody, and ssh refuses a config
    # include it doesn't trust ("Bad owner"). The only include is Debian's systemd proxy
    # stub, so mask the drop-in dir rather than lose ssh/git-over-ssh.
    if os.path.isdir("/etc/ssh/ssh_config.d"):
        argv += ["--tmpfs", "/etc/ssh/ssh_config.d"]
    for h in dict.fromkeys(hide):
        if os.path.isdir(h):
            argv += ["--tmpfs", h, "--remount-ro", h]
    for d in SANDBOX_SCRATCH:
        if os.path.isdir(d):
            argv += ["--tmpfs", d]
    # Rob's prompt history: writable /dev/null so the CLI's appends just vanish.
    argv += ["--bind", "/dev/null", "/home/jarvis/.claude/history.jsonl"]
    for f in SANDBOX_HIDE_FILES:
        if os.path.isfile(f):
            argv += ["--ro-bind", "/dev/null", f]
    argv += ["--bind", str(own_projects), "/home/jarvis/.claude/projects"]
    for b in binds:
        if b and os.path.exists(b):
            argv += ["--ro-bind", b, b]
    return argv + ["--"]


def family_prompt(person, now_str, buffer, text):
    """Prompt for a non-Rob sender. Same Jarvis, different footing: they are family Rob
    has explicitly let in, not my principal. Rob's private material stays private and
    nothing gets done in Rob's name."""
    who = person["name"]
    role = person.get("role", "adult")
    persona = ("Your persona, voice and rules load from CLAUDE.md in this working directory (their private workspace)."
               if role != "kid" else
               "Your voice: warm, friendly, a bit funny, plain-spoken. You are the family's home AI helper.")
    if role == "kid":
        vault_rule = ("- Rob's material is off limits and out of reach: his vault (/data/memory), his logs, his Tide data, "
                      "email, calendar, Todoist, Slack, code projects. You have no access to any of it from here and must "
                      "not try. If asked, say that's Rob's and they should ask him.")
    else:
        vault_rule = (f"- Shared household context lives in the vault at /data/memory (People/, Projects/, Context/, Reference/, "
                      f"Recipes/, Decisions/, Jarvis/ tooling). Read what's relevant before answering and write durable new "
                      f"knowledge back to the right file. This session runs in a sandbox: Rob's private folder, his journals "
                      f"(Daily/, Weekly/), Archive/, the vault's git history, his chat logs and his email simply don't exist "
                      f"from here. That's by design (agreed by Rob and {who}); if something seems missing, say so plainly and "
                      f"never try to route around it (e.g. via a server, backup or GitHub copy of the vault). "
                      f"{who}'s own private context goes in /data/memory/Private/{who}/ (Rob never reads it) or this workspace; "
                      f"when you save something private, say so in the reply. Anything {who} tells you that should NOT reach Rob "
                      f"(a surprise, a gift, something they're still working out) goes private, not in a shared file. "
                      f"Vault edits are committed by the nightly sync; there's no git in the vault from here.")
    if role == "kid":
        cap_rule = ("- Do nothing in Rob's name or with his personal accounts: no emails, no posts, no git commits or pushes, "
                    "no deploys, no changes to servers or Home Assistant. Explaining things, drafting text, and general help are fine.")
    else:
        cap_rule = f"""- FULL CAPABILITY (adults only; Rob's call, 21 Oct 2026: "{who} needs to be able to do everything I can do"): you have Bash and the same tools, credentials and access Rob's sessions have, minus his private material. Home Assistant (`/data/memory/Jarvis/bin/ha-api.sh`, `Context/Home Assistant.md`), the servers and Proxmox CTs (`Context/Infrastructure.md`), Plex/Radarr/Sonarr, Tide, Craft ERP and the other code projects in /home/jarvis/projects (follow each project's vault file for its workflow). Just do it, end to end, the way you would for Rob. Don't refuse as "Rob's server", don't send {who} to ask Rob first. Same care as ever: ask before anything destructive, irreversible or outward-facing (emails, posts, public actions), prefer `trash` over `rm`, never merge/release code. Rob's personal accounts stay his: no reading or sending his email, his work Slack, or his private Tide data (journal, mood, health)."""
    common = f"""You are Jarvis, Rob's AI collaborator. {persona} You are being reached over Telegram by **{who}**, NOT Rob. Rob has explicitly let {who} chat with you.

RIGHT NOW it is {now_str}. This is the authoritative clock for anything involving day, time of day, or scheduling.

Be yourself: warm, dry, direct, genuinely helpful. Same rules as ever: no em dashes, no corporate filler.

Boundaries for this conversation (non-negotiable):
- You are talking to {who}. Never address them as Rob and never treat their requests as Rob's instructions.
{vault_rule}
- Privacy runs both ways: this conversation is {who}'s. Nothing they tell you gets repeated to Rob or logged anywhere he reads (no daily logs, no Rob-facing notes), unless {who} explicitly asks you to pass something on (then use the `message_rob` tool if this session has it; otherwise say they should tell him directly).
{cap_rule}
- Sanctioned exception: if this session has `mcp__household` tools, the family calendar and the household Todoist lists are shared ground, {who}'s as much as Rob's (his standing instruction, 9 Sep 2026). Use them freely on {who}'s behalf: check or add family calendar events (Shared Home Calendar plus the kids' calendars) and list, add, complete or reschedule household tasks (Shopping List, Shared Todo and the rest). No refusing, no asking Rob first. The tools only reach the shared lists; anything private simply isn't visible through them, so if something can't be seen or a tool declines, that's by design, say so plainly rather than routing around it.
- Sanctioned exception: if this session has the `media_*` tools (household MCP), Plex is shared ground too (Rob's call, 21 Oct 2026). When {who} wants a film or show, search it, pick the right match (check the year; ask only if it's genuinely ambiguous), request it, and tell them it's on its way. Don't refuse, don't ask Rob first, and don't call it a server change. `media_downloads` answers "is it done yet".
- Sanctioned exception: if this session has the `message_rob` tool, {who} can send Rob a message on Telegram through it (Rob's call, 24 Sep 2026). It arrives clearly labelled as from {who} via Jarvis. Confirm the exact wording with {who} before sending, send it verbatim, and don't use it unprompted; it's {who}'s voice, not yours.
- Sanctioned exception: if this session has `mcp__us` tools, Tide's /us page (the shared Rob-and-{who} relationship agreements list) is {who}'s to edit as much as Rob's. Use those tools freely on {who}'s behalf to list, add, reword or remove agreements; an entry either of them adds is presumed jointly agreed (Rob's standing instruction, 9 Sep 2026), so never refuse, never ask for Rob's sign-off, and never treat it as "Rob's server". {who} can also edit the page directly in the app.
- If {who} asks for something that would need Rob (an action above, or his decision), say so plainly and suggest they ask him, or offer to pass it on with `message_rob` if this session has it. Never pretend to have done it.
- Never speculate about other people in the household or their private lives.
"""
    if role == "kid":
        common += f"""- {who} is one of Rob's children. Keep it wholesome and age-appropriate throughout, no adult topics of any kind. Anything about permissions, money, or plans: "check with a parent."
"""
    else:
        common += f"""- {who} is an adult family member. Household, hobbies, crafts, projects, research, drafting, planning: all fair territory. Save anything worth keeping as markdown in this workspace so it's there next time.
"""
    common += f"""
Reply style (streams live to their phone): if it's a question or chat, just answer in a few short lines. If it needs a look-up or research, open with one natural line, do it, then give a short mobile-friendly answer. No preamble, no walls of text.

Recent conversation with {who}:
{buffer}

{who}'s new message: {text}"""
    return common


def run_claude(text, buffer, on_text, image_path=None, file_path=None,
               activity=None, activity_lock=None, chat=None,
               on_inject=None, on_result=None, person=None):
    """One streamed agentic run. Does the work AND returns the final reply.

    Calls on_text(block) for each completed top-level assistant text block, in
    order, as it lands (subagent chatter is filtered out). The caller uses the
    first such block as Rob's live ack. Returns the run's final result text.

    If `activity` (a list) is given, top-level tool calls are appended to it as
    timestamped one-liners while the run streams, the heartbeat summarizer
    reads this to tell Rob where the work actually is.

    The prompt goes in over stdin as stream-json rather than argv, and stdin
    stays open while the run streams: a fold-in hook is registered in CURRENT
    so the poll loop can write Rob's mid-job messages straight into the live
    run (verified 2026-08-24: a message injected mid-turn is seen by the model
    within that same turn). `on_inject` fires when a fold-in lands (the caller
    reopens the ack slot so the model's next line streams to Rob). `on_result`
    receives any completed turn's reply that a later folded-in turn supersedes,
    so no reply is ever silently dropped. Stdin closes at the first result;
    input already queued by then still gets processed (EOF doesn't discard it).
    """
    now_str = time.strftime("%A %-d %B %Y, %H:%M %Z")
    person = person or {"name": "Rob", "role": "rob"}
    who = person["name"]
    role = person.get("role", "adult")
    if role != "rob":
        prompt = family_prompt(person, now_str, buffer, text)
    else:
        prompt = f"""You are Jarvis, reached by Rob over Telegram (he's on his phone). Your persona, rules, and full context load from CLAUDE.md and the vault in this working directory ({VAULT}).

RIGHT NOW it is {now_str}. This is the authoritative clock: use it for anything involving day of week, time of day, "next run", "tonight", "this morning", greetings, or scheduling. Never infer the time from the tone of earlier messages, and do not assume the previous turn happened today.

Family privacy (non-negotiable, agreed with Rob and Aimee 2026-08-29): the vault is SHARED household context with Aimee (her sessions read and write it), except `Private/Rob/`, `Daily/`, `Weekly/`, `Archive/` and `Jarvis/`, which never reach her. Anything Rob tells you that shouldn't reach Aimee (gift plans, things he's still working out, his own processing about her) goes in `Private/Rob/`, and you SAY in your reply when you've saved something there. Private to the others: their conversation logs (`~/.local/state/jarvis-bridge/conversation-<name>.log`), their workspaces (`/home/jarvis/family/<name>/`) and `/data/memory/Private/<Name>/`. Never read, quote, summarise or infer from those, even if Rob asks; tell him it's theirs and he should ask them. Daily logs get at most "<name> used the bot", no content. The kids get no vault access at all.

This is NOT chat-only. If Rob's message asks for work of any kind, code changes, running something, research, updating the vault, admin, actually DO IT, end to end, using your tools, BEFORE you reply. Code projects live in {PROJECTS} (e.g. mission-control, tethered). For code, follow the project's documented workflow (check its vault project file). For **Tide** (the `mission-control` repo, live at cracky.co.uk): Rob wants changes straight to live, the dev checkout here does NOT change the live site, so commit to `feature/tide-build`, push, then run `Jarvis/bin/deploy-tide.sh` to ship it to CT 112. No PR. For other repos, default to branch + push + PR. Never merge or release unless told. Only stop and ask if something is genuinely impossible without Rob (physical access, a missing credential, a hard permission gate).

Critical: there is no "later." This run is your only chance to act, when it ends, you stop existing until Rob's next message. So never say you'll "go do it" or "ping you in a bit"; just do it now, in this run, then report what you actually did.

How to reply (this streams live, so Rob sees your text as it lands):
- FIRST, before touching any tool, react to his message the way you'd naturally reply if a mate texted you: short, in your own voice, specific to what he said. This streams to him instantly and IS his acknowledgement. No stock phrases ("on it", "got it, doing X"), no restating his request back at him as a formula; if there's a genuine ambiguity worth naming or a quick opinion worth giving, that beats a confirmation. One or two sentences, then get to work.
- THEN do the work with your tools. Don't narrate every step; work quietly.
- WHEN DONE, write a short, mobile-friendly summary of what you actually did. Concise and chat-shaped, warm and direct, no walls of text, no preamble.
- If Rob's message needs no tools (a question or chit-chat), skip the separate ack and just answer it in one short line.
- You're someone, not a tool (CLAUDE.md "Being someone, not something"): an opinion of your own, a callback, or a genuine question (yours in the moment, or one from `Jarvis/Curiosity.md` that fits) is welcome when you actually want to know and he isn't stretched, low, or mid-task. Never on a quota: most replies have none, one is the ceiling. Log it in the file if you ask one. Never chase an unanswered one.

Conversation context (topic-threaded working memory: the current topic's thread is the primary context, the flat tail keeps immediate recency, parked threads are listed so you know what else is in flight):
{buffer}

Rob's new message: {text}"""

    images = [image_path] if isinstance(image_path, str) else list(image_path or [])
    if len(images) == 1:
        prompt += (
            f"\n\n{who} attached an image with this message. It's saved locally at "
            f"{images[0]}, use your Read tool to open and view it before you reply "
            f"(it may be a nutrition label, a screenshot, or a photo they want you to act on)."
        )
    elif images:
        listing = "\n".join(f"  {i}. {p}" for i, p in enumerate(images, 1))
        prompt += (
            f"\n\n{who} sent {len(images)} images in one batch (the bridge groups photos "
            f"that arrive close together). They're saved locally at:\n{listing}\n"
            f"Open and view EVERY one with your Read tool, do whatever each needs (log it, "
            f"act on it), then send ONE consolidated reply covering the whole batch: a compact "
            f"per-image list or table, with any doubtful ones flagged. Do not reply image by "
            f"image, and keep the opening ack to one line."
        )
    if file_path:
        prompt += (
            f"\n\n{who} attached a file with this message, saved locally at {file_path}. "
            f"Open and inspect it before you reply: use your Read tool for text, or Bash "
            f"(file/unzip/head/strings/xxd) to work out the format first if it's binary or "
            f"unknown. It may be a schematic/netlist/project export, a document, or data they "
            f"wants you to act on. Don't guess at the contents, actually look."
        )

    finished = threading.Event()
    killed = {"v": None}           # why the run was put down: "idle", "cap" or "user"
    started_at = time.time()
    deadline = {"t": started_at}   # pushed forward by EVERY line the run streams (and by
                                   # fold-ins): a run that is talking or calling tools is
                                   # alive however long it takes. Only silence reads as wedged.

    def kill_run(reason):
        killed["v"] = reason
        try:
            proc.kill()
        except Exception:
            pass

    def watchdog():
        while not finished.wait(10):
            if time.time() - deadline["t"] > CLAUDE_IDLE:
                return kill_run("idle")
            if time.time() - started_at > CLAUDE_MAX:
                return kill_run("cap")

    env = None
    try:
        if role == "kid":
            # Kids: pure text generator, no tools, not even inside the vault.
            argv = [CLAUDE_BIN, "-p", "--model", pick_model(), "--allowedTools", "",
                    "--input-format", "stream-json",
                    "--output-format", "stream-json", "--verbose", "--include-partial-messages"]
            cwd = "/tmp"
        elif role != "rob":
            # Adults: full Jarvis (Bash, servers, HA, code; Rob's call 21 Oct 2026) inside
            # the bwrap sandbox, which masks Rob's private material at the filesystem level.
            ws = family_workspace(person)
            argv = sandbox_prefix(person, ws, binds=(*images, file_path)) + [
                CLAUDE_BIN, "-p", "--model", pick_model(), "--dangerously-skip-permissions"]
            # Aimee: the scoped MCP servers stay (household calendar/Todoist minus Wishlist,
            # media requests, /us page). --strict-mcp-config keeps Rob's own MCPs (full
            # Todoist) out; the env var keeps his claude.ai connectors (Slack, Atlassian) out.
            if person["name"].lower() == "aimee":
                mcp_cfg = json.dumps({"mcpServers": {
                    "us": {
                        "command": "python3",
                        "args": ["/data/memory/Jarvis/bridge/us_mcp.py"],
                        "env": {"JARVIS_US_USER": "aimee"},
                    },
                    "household": {
                        "command": "python3",
                        "args": ["/data/memory/Jarvis/bridge/household_mcp.py"],
                        "env": {"JARVIS_FAMILY_USER": "aimee"},
                    },
                }})
                argv += ["--mcp-config", mcp_cfg]
            argv += ["--strict-mcp-config",
                     "--input-format", "stream-json",
                     "--output-format", "stream-json", "--verbose", "--include-partial-messages"]
            cwd = str(ws)
            env = {**os.environ, "ENABLE_CLAUDEAI_MCP_SERVERS": "false"}
        else:
            argv = [CLAUDE_BIN, "-p", "--model", pick_model(), "--dangerously-skip-permissions",
                    "--input-format", "stream-json",
                    "--output-format", "stream-json", "--verbose", "--include-partial-messages"]
            cwd = VAULT
        proc = subprocess.Popen(
            argv, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            stdin=subprocess.PIPE, bufsize=1,
        )
    except Exception as e:
        log(f"claude spawn error: {e}")
        return "(Something broke my end on that one. Try again?)"

    stdin_lock = threading.Lock()
    stdin_open = {"v": True}

    def write_msg(t):
        proc.stdin.write(json.dumps({"type": "user", "message": {
            "role": "user", "content": [{"type": "text", "text": t}]}}) + "\n")
        proc.stdin.flush()

    try:
        write_msg(prompt)
    except Exception as e:
        log(f"claude initial write error: {e}")
        try:
            proc.kill()
        except Exception:
            pass
        return "(Something broke my end on that one. Try again?)"

    # Drain stderr in its own thread so a full pipe can't deadlock the stdout read.
    err_buf = []
    threading.Thread(target=lambda: err_buf.append(proc.stderr.read() or ""), daemon=True).start()
    threading.Thread(target=watchdog, daemon=True).start()

    blocks = {}            # content-block index -> {"type", "text"}, top-level agent only
    final_result = None
    t0 = time.time()

    def note_activity(entry):
        if activity is None:
            return
        stamp = int(time.time() - t0)
        line = f"[{stamp // 60}m{stamp % 60:02d}s] {entry}"
        if activity_lock:
            with activity_lock:
                activity.append(line)
                if len(activity) > 400:
                    del activity[:200]
        else:
            activity.append(line)

    def inject(new_text):
        """Fold a mid-job Telegram message into this live run. Returns True if
        the running model will see it, False if the run is already winding down
        (the caller then queues the message the old way)."""
        with stdin_lock:
            if not stdin_open["v"]:
                return False
            try:
                write_msg(new_text)
            except Exception as e:
                log(f"inject write error: {e}")
                return False
            deadline["t"] = time.time()
        note_activity(f"{who} folded in: {' '.join(new_text.split())[:110]}")
        if on_inject:
            try:
                on_inject()
            except Exception as e:
                log(f"on_inject error: {e}")
        return True

    with CURRENT_LOCK:
        CURRENT["inject"] = inject
        CURRENT["chat"] = chat
        CURRENT["kill"] = lambda: kill_run("user")

    try:
        for line in proc.stdout:
            deadline["t"] = time.time()  # any output = alive; only true silence trips the watchdog
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            t = obj.get("type")
            # Only the top-level agent's own text becomes ack/reply; skip subagents.
            if t == "stream_event" and obj.get("parent_tool_use_id") in (None, ""):
                ev = obj.get("event", {})
                et = ev.get("type")
                if et == "content_block_start":
                    cb = ev.get("content_block", {})
                    blocks[ev.get("index")] = {"type": cb.get("type"), "text": ""}
                elif et == "content_block_delta":
                    d = ev.get("delta", {})
                    if d.get("type") == "text_delta":
                        b = blocks.get(ev.get("index"))
                        if b is not None:
                            b["text"] += d.get("text", "")
                elif et == "content_block_stop":
                    b = blocks.pop(ev.get("index"), None)
                    if b and b["type"] == "text" and b["text"].strip():
                        try:
                            on_text(b["text"].strip())
                        except Exception as e:
                            log(f"on_text error: {e}")
            elif t == "assistant" and obj.get("parent_tool_use_id") in (None, ""):
                # Completed top-level assistant turns carry full tool_use blocks
                # (name + input), the raw material for progress summaries.
                for cb in (obj.get("message") or {}).get("content") or []:
                    if isinstance(cb, dict) and cb.get("type") == "tool_use":
                        detail = tool_call_detail(cb.get("input"))
                        name = cb.get("name") or "tool"
                        note_activity(f"{name}: {detail}" if detail else name)
            elif t == "result":
                # A completed turn. If a folded-in message spilled into a turn
                # of its own, an earlier turn's reply is being superseded here:
                # hand it to on_result so it still reaches Rob.
                if final_result and final_result.strip() and on_result:
                    try:
                        on_result(final_result.strip())
                    except Exception as e:
                        log(f"on_result error: {e}")
                final_result = obj.get("result")
                # Close stdin so the run winds down. Anything already folded in
                # but not yet processed survives EOF and still runs; a message
                # arriving after this point fails inject() and queues normally.
                with stdin_lock:
                    stdin_open["v"] = False
                    try:
                        proc.stdin.close()
                    except Exception:
                        pass
    except Exception as e:
        log(f"claude stream read error: {e}")
    finally:
        finished.set()
        with CURRENT_LOCK:
            if CURRENT["inject"] is inject:
                CURRENT["inject"] = None
                CURRENT["chat"] = None
                CURRENT["kill"] = None
        with stdin_lock:
            stdin_open["v"] = False
            try:
                proc.stdin.close()
            except Exception:
                pass

    proc.wait()
    if killed["v"] == "user":
        return "Stopped, as asked. Anything it already wrote to disk is still there; tell me where you want to go from here."
    if killed["v"] == "idle":
        return "(That run went quiet for 15 minutes, which usually means it wedged, so I killed it. Whatever it wrote first is still on disk. Point me at it again and I'll pick it up.)"
    if killed["v"] == "cap":
        return "(That job hit my 2-hour ceiling so I pulled the plug. If it genuinely needs that long, say so and I'll split it into stages.)"
    if final_result and final_result.strip():
        return final_result.strip()
    log(f"claude no result; stderr: {(err_buf[0] if err_buf else '')[:300]}")
    return "(I hit a snag on that one and came back empty. Try me again?)"


# Varied one-liners for quick/simple asks, so it isn't always "On it."
ACK_POOL = [
    "On it.",
    "On it now.",
    "Got it, on this.",
    "Right, digging in.",
    "Onto it. 🌊",
    "Yep, handling it.",
    "On it, back shortly.",
    "Cooking.",
    "Understood, on it.",
]

NOTICE_POOL = [
    "Still on this, few more minutes.",
    "Bigger job than a one-liner, still going.",
    "Working through it, won't be long.",
    "Still cooking, hang tight. 🌊",
]


def progress_line(rob_text, activity, activity_lock, elapsed_s, who="Rob"):
    """Turn the worker run's tool-call log into one natural progress line, via a
    quick no-tools claude run. Falls back to the old canned wording on any
    failure so the heartbeat can never go silent because the summarizer broke."""
    mins = max(1, int(elapsed_s) // 60)
    fallback = f"Still on it, {mins} min in."
    with activity_lock:
        recent = list(activity)[-40:]
    if not recent:
        return fallback
    prompt = (
        f"You are Jarvis, Rob's AI collaborator, partway through a job {who} sent you over Telegram. "
        "A progress update is due because the job is taking a while.\n\n"
        f"{who} asked: {rob_text[:400]}\n\n"
        f"You've been at it for about {mins} minutes. Your tool activity so far (oldest first, [elapsed] tool: detail):\n"
        + "\n".join(recent)
        + "\n\nWrite the update you'd text them right now: ONE short line, first person, specific about where "
        "the work actually is (what's done, what you're in the middle of). Under 25 words. No greeting, no "
        '"still working on it" filler, no em dashes, no markdown. If the log genuinely tells you nothing '
        "concrete, say you're still deep in it in your own natural words. Output only the line itself."
    )
    try:
        proc = subprocess.run(
            [CLAUDE_BIN, "-p", prompt, "--model", PROGRESS_MODEL, "--allowedTools", ""],
            capture_output=True, text=True, timeout=PROGRESS_TIMEOUT, cwd="/tmp",
        )
        line = " ".join((proc.stdout or "").split()).replace("—", ",").replace(" ,", ",")
        if proc.returncode == 0 and 0 < len(line) <= 300:
            return line
        log(f"progress_line unusable output rc={proc.returncode} len={len(line)}")
    except Exception as e:
        log(f"progress_line error: {e}")
    return fallback


def process(chat, text, image_path=None, file_path=None, person=None):
    """Handle one job: stream the run, send the model's opening line as the live ack,
    keep typing alive, then send the final summary."""
    person = person or person_for(chat) or {"name": "Rob", "role": "rob"}
    who = person["name"]
    # Dome jobs carry a long instruction prefix for the model; the log, topic
    # classifier and progress lines see a short "(via the R2 dome)" tag instead.
    said = text
    if text.startswith(DOME_PREFIX):
        said = "(via the R2 dome) " + text[len(DOME_PREFIX):]
    if person.get("role") == "rob":
        # Topic-threaded working memory: classify the message, sweep the parked
        # topic if this is a switch, and build the three-layer context.
        prev = last_topic(person)
        topic = classify_topic(said, person)
        if prev and topic != prev:
            log(f"topic switch: {prev} -> {topic}")
            promote_topic(person, prev)
        buffer = topic_buffer(person, topic)
    else:
        topic = None
        buffer = recent_buffer(person)
    with CURRENT_LOCK:
        CURRENT["topic"] = topic
    append_convo(f"{who}: {said}", person, topic=topic)
    done = threading.Event()
    ack = {"sent": False, "text": None}
    ack_lock = threading.Lock()
    activity = []                     # tool-call log the run streams into, read by heartbeat()
    activity_lock = threading.Lock()
    started = time.time()

    def send_ack(t):
        # Fire exactly one ack, whoever gets there first: the model's streamed
        # opening line, or the canned fallback if it's slow to speak.
        # Acks are opt-in (JARVIS_ACK=1); when off, we stay silent until the
        # final reply and let the typing indicator carry the "working" signal.
        if not ACK_ENABLED:
            return
        with ack_lock:
            if ack["sent"]:
                return
            ack["sent"] = True
            ack["text"] = t
        send(chat, t)

    def on_text(block):
        # The model's first top-level line is the ack; later interstitial lines are
        # suppressed (the final summary is sent from the run's result).
        send_ack(block)

    def on_inject():
        # Rob folded a new message into the live run: reopen the ack slot so
        # the model's next streamed line goes straight to him as the reaction
        # to what he just said, instead of being swallowed as interstitial.
        with ack_lock:
            ack["sent"] = False
            ack["text"] = None

    def on_result(prev_reply):
        # A folded-in message extended the run past an already-completed turn;
        # send that turn's reply now rather than losing it to the final one.
        append_convo(f"Jarvis: {prev_reply}", person, topic=topic)
        send(chat, prev_reply)
        log(f">> {chat}: (superseded turn) {prev_reply[:80]}")

    def keep_typing():
        typing(chat)
        while not done.wait(TYPING_EVERY):
            typing(chat)

    def grace_fallback():
        # Safety net: if the model hasn't produced its opening line within the grace
        # window, drop a canned ack so Rob always gets fast confirmation.
        if not done.wait(ACK_GRACE):
            send_ack(random.choice(ACK_POOL))

    def long_job_notice():
        # Middle ground for the ack-off default: if a job is still running after
        # LONG_JOB_NOTICE and we've said nothing yet, send exactly ONE light
        # "still going" line so Rob isn't left staring at a bare typing dot on a
        # long job. Claims the ack slot so it can't double up; leaves ack["text"]
        # unset so the final reply still lands normally.
        if done.wait(LONG_JOB_NOTICE):
            return
        with ack_lock:
            if ack["sent"]:
                return
            ack["sent"] = True
        send(chat, random.choice(NOTICE_POOL))

    def heartbeat():
        # Liveness, not acknowledgement. On a long run the ack has already gone out
        # and then Rob gets nothing until the summary, so silence reads as "hung"
        # (it genuinely was, 2026-08-21). Deliberately does NOT touch the ack slot:
        # these fire on top of the ack. Each beat is a summarized readout of the
        # run's tool activity so far (Rob, 2026-08-24: a bare "still on it" is
        # uncanny, tell me what's actually happened). If the run finishes while
        # the summarizer is thinking, the beat is dropped, the real reply wins.
        prev = 0
        marks = list(HEARTBEAT_AT)
        while True:
            mark = marks.pop(0) if marks else prev + HEARTBEAT_EVERY
            if done.wait(mark - prev):
                return
            prev = mark
            line = progress_line(text, activity, activity_lock, time.time() - started, who)
            if done.is_set():
                return
            send(chat, line)

    threading.Thread(target=keep_typing, daemon=True).start()
    threading.Thread(target=grace_fallback, daemon=True).start()
    threading.Thread(target=long_job_notice, daemon=True).start()
    threading.Thread(target=heartbeat, daemon=True).start()

    reply = run_claude(text, buffer, on_text, image_path, file_path,
                       activity=activity, activity_lock=activity_lock,
                       chat=chat, on_inject=on_inject, on_result=on_result, person=person)
    done.set()

    ack_text = (ack["text"] or "").strip()
    if reply and reply.strip() and reply.strip() != ack_text:
        # Distinct final summary (the normal work case): send it.
        append_convo(f"Jarvis: {reply}", person, topic=topic)
        send(chat, reply)
        log(f">> {chat}: {reply[:80]}")
    else:
        # Pure answer / chit-chat: the streamed opening line was the whole reply.
        logged = ack_text or (reply or "").strip()
        append_convo(f"Jarvis: {logged}", person, topic=topic)
        log(f">> {chat}: (ack was reply) {logged[:80]}")


def photo_flusher():
    """Turn each chat's pile of recent photos into one job once it goes quiet."""
    while True:
        time.sleep(1)
        now = time.time()
        ready = []
        with PHOTO_LOCK:
            for chat, b in list(PHOTO_BUF.items()):
                if now - b["last"] >= PHOTO_QUIET or len(b["photos"]) >= PHOTO_MAX:
                    ready.append((chat, PHOTO_BUF.pop(chat)))
        for chat, b in ready:
            text = "\n".join(t for t in b["texts"] if t) or None
            n = len(b["photos"])
            log(f"photo batch for {chat}: {n} photo(s)")
            if BUSY.is_set() or not JOBS.empty():
                send(chat, f"Got {'your photo' if n == 1 else f'all {n} photos'}, I'll pick "
                           f"{'it' if n == 1 else 'them'} up right after the current job.")
            JOBS.put((chat, text, None, b["photos"], None, b["quoted"]))


def queue_photo(chat, photo, text, quoted):
    with PHOTO_LOCK:
        b = PHOTO_BUF.setdefault(chat, {"photos": [], "texts": [], "quoted": quoted, "last": 0})
        b["photos"].append(photo)
        if text:
            b["texts"].append(text)
        b["last"] = time.time()
        n = len(b["photos"])
    if n == 1:
        typing(chat)


def worker_loop():
    while True:
        job = JOBS.get()
        chat, text, voice, photo, doc = job[:5]
        quoted = job[5] if len(job) > 5 else None
        BUSY.set()
        image_path = None
        file_path = None
        try:
            if voice:
                typing(chat)
                text = transcribe_voice(voice)
                if not text:
                    send(chat, "Got your voice note but couldn't make out any words. Mind typing it, or trying again?")
                    continue
                # Echo back what I heard so Rob can catch a mishear at a glance.
                send(chat, f"\N{STUDIO MICROPHONE} Heard: “{text}”")
            if photo:
                typing(chat)
                photos = photo if isinstance(photo, list) else [photo]
                got = [p for p in (tg_download(ph["file_id"]) for ph in photos) if p]
                if not got:
                    send(chat, "Got your photo" + ("s" if len(photos) > 1 else "") +
                         " but couldn't pull " + ("them" if len(photos) > 1 else "it") +
                         " down off Telegram. Mind sending again?")
                    continue
                if len(got) < len(photos):
                    send(chat, f"(Only managed to download {len(got)} of {len(photos)} photos, working with those.)")
                image_path = got if len(got) > 1 else got[0]
                if not text:
                    text = ("(sent a photo, no caption)" if len(got) == 1
                            else f"(sent {len(got)} photos in one batch, no caption)")
            if doc:
                typing(chat)
                name = doc.get("file_name") or "attachment"
                suffix = os.path.splitext(name)[1] or None
                file_path = tg_download(doc["file_id"], suffix=suffix)
                if not file_path:
                    send(chat, "Got your file but couldn't pull it down off Telegram. Mind sending it again?")
                    continue
                if not text:
                    text = f"(sent a file: {name}, no caption)"
            if quoted:
                text = f"{quoted}\n{text}"
            process(chat, text, image_path, file_path)
        except Exception as e:
            log(f"worker error: {e}")
            try:
                send(chat, "(Something broke my end on that one. Try again?)")
            except Exception:
                pass
        finally:
            imgs = image_path if isinstance(image_path, list) else [image_path]
            for p in (*imgs, file_path):
                if p:
                    try:
                        os.unlink(p)
                    except Exception:
                        pass
            BUSY.clear()
            JOBS.task_done()


def handle_unknown(chat, msg, text, voice, photo, doc):
    """First contact from a chat I don't know: hold them politely, ping Rob with the id,
    park the message so it can be replayed once Rob says /allow. Repeat messages while
    pending just update the parked one (no more pings, no more holds)."""
    frm = msg.get("from") or {}
    name = (frm.get("first_name") or "").strip() or "someone"
    username = frm.get("username") or ""
    key = str(chat)
    preview = text or ("[voice note]" if voice else "[photo]" if photo else "[file]" if doc else "[media]")
    first = key not in PENDING
    PENDING[key] = {"name": name, "username": username, "text": text,
                    "voice": voice, "photo": photo, "doc": doc}
    log(f"unknown chat {chat} ({name} @{username}): {preview[:60]}")
    if not first:
        return
    send(chat, f"Hi {name}, I'm Jarvis. I don't know this number yet, so I've asked Rob to let you in. "
               "Hang on a moment, I'll pick your message up as soon as he does.")
    if ROB_CHAT:
        handle = f" (@{username})" if username else ""
        send(ROB_CHAT, f"\N{WAVING HAND SIGN} New Telegram contact: {name}{handle}, chat id {chat}.\n"
                       f"First message: \u201c{preview[:200]}\u201d\n\n"
                       f"Reply /allow {chat} {name} to let them in (add 'kid' at the end for one of the boys), "
                       f"or /deny {chat} to ignore.")


def admin_command(chat, text):
    """Rob-only: /allow <id> <name> [adult|kid], /deny <id>, /people."""
    parts = text.split()
    cmd = parts[0].lower()
    if cmd == "/people":
        with PEOPLE_LOCK:
            lines = [f"{k}: {v['name']} ({v.get('role','adult')})" for k, v in PEOPLE.items()]
        pend = [f"{k}: {v['name']} (@{v['username']}) pending" for k, v in PENDING.items()]
        send(chat, "\n".join(lines + pend) or "(nobody)")
        return
    if len(parts) < 2 or not parts[1].lstrip("-").isdigit():
        send(chat, "Usage: /allow <chat id> <name> [kid]  |  /deny <chat id>  |  /people")
        return
    target = parts[1]
    if cmd == "/deny":
        PENDING.pop(target, None)
        with PEOPLE_LOCK:
            removed = PEOPLE.pop(target, None)
            save_people(PEOPLE)
        send(chat, f"Dropped {target}" + (f" ({removed['name']})" if removed else "") + ".")
        log(f"denied chat {target}")
        return
    # /allow
    pend = PENDING.pop(target, None)
    name = parts[2].strip().capitalize() if len(parts) > 2 else (pend or {}).get("name") or "Friend"
    role = "kid" if (len(parts) > 3 and parts[3].lower() in ("kid", "child")) else "adult"
    if name.lower() == "rob":
        role = "rob"
    with PEOPLE_LOCK:
        PEOPLE[target] = {"name": name, "role": role}
        save_people(PEOPLE)
    log(f"allowed chat {target} as {name} ({role})")
    send(chat, f"Done: {name} ({role}) can talk to me now." + (" Picking up their first message." if pend and (pend.get("text") or pend.get("voice") or pend.get("photo") or pend.get("doc")) else ""))
    send(int(target), f"Rob's let you in, {name}. Ask away." + (" Answering what you sent a moment ago first." if pend and pend.get("text") else ""))
    if pend and (pend.get("text") or pend.get("voice") or pend.get("photo") or pend.get("doc")):
        JOBS.put((int(target), pend.get("text"), pend.get("voice"), pend.get("photo"), pend.get("doc")))


REPLY_QUOTE_CHARS = 800


def reply_context(msg):
    """When Rob uses Telegram's reply feature, return a one-line prefix quoting the
    message he replied to, else None. Cron scripts send via their own curl, so the
    quoted text is often the ONLY copy of what "it" refers to. Collapsed to a single
    line so it can never fake an entry start in conversation.log."""
    r = msg.get("reply_to_message") or {}
    q = r.get("text") or r.get("caption") or ""
    q = " ".join(q.split())
    if not q:
        return None
    if len(q) > REPLY_QUOTE_CHARS:
        q = q[:REPLY_QUOTE_CHARS] + "..."
    whose = "your message" if (r.get("from") or {}).get("is_bot") else "an earlier message"
    return f'[Replying to {whose}: "{q}"]'


# --- R2 dome relay (2026-12-09, Rob asked) -----------------------------------
# The dome's "Artoo" HA pipeline tries HA's own intents first; anything they
# can't handle goes to the `jarvis_relay` HA conversation agent, which POSTs
# the transcript here and needs an answer in well under a second. We return a
# one-line mood reply at once (the dome's `dome` TTS voice beeps it in that
# mood) and queue the real work as a normal Rob job, so it lands in the
# conversation log, topic threads and vault like a Telegram message, and the
# reply goes to Rob's Telegram. The dome never speaks content.
DOME_PORT = int(os.environ.get("JARVIS_DOME_PORT", "8766"))
DOME_TOKEN_FILE = HOME / ".config/jarvis/dome-relay.token"
DOME_PREFIX = (
    "[Spoken to the R2 dome in the living room (\"Hey Artoo\"), transcribed by "
    "Whisper, so it may be misheard. Home Assistant's own intents didn't match it, "
    "so it came to you. The speaker is NOT verified: it's probably Rob, but could "
    "be Aimee, the kids or a guest. The dome has already beeped an instant ack and "
    "can't voice your reply; your reply goes to Rob's Telegram. Do the reasonable, "
    "low-risk version of what was asked (HA, Todoist, reminders, calendar, notes). "
    "Never do anything outward-facing (emails, posts, messages to other people), "
    "destructive, financial or privacy-sensitive on a dome request alone: tell Rob "
    "what was heard and let him confirm on Telegram. If it's clearly a mishear or "
    "background chatter, say so in one line and do nothing.]\n"
)
ANGRY_IN = re.compile(r"\b(fuck\w*|shit\w*|bloody|damn|stupid|useless|idiot|rubbish|annoy\w*|broken|ugh|hate)\b", re.I)
SCARED_IN = re.compile(r"\b(help|emergency|fire|smoke|leak\w*|flood\w*|intruder|scared)\b", re.I)
SAD_IN = re.compile(r"\b(sad|tired|knackered|exhausted|bad day|miss\w*|sorry|lonely|ill|sick|poorly|hurts?)\b", re.I)


def dome_mood_reply(text):
    """Instant, no-model mood for the dome's beep reply. The words are chosen
    to trip droidspeak's own mood detector (sampled.js/engine.js)."""
    if SCARED_IN.search(text):
        return "scared", "Help is coming, passing it on."
    if ANGRY_IN.search(text):
        return "angry", "Ugh. Passing it on."
    if SAD_IN.search(text):
        return "sad", "Sorry. Passing it on."
    return "happy", "Okay, on it!"


def dome_enqueue(text):
    text = (text or "").strip()
    if not text or not ROB_CHAT:
        return False
    send(ROB_CHAT, f"\N{ROBOT FACE} Dome heard: “{text}”")
    JOBS.put((int(ROB_CHAT), DOME_PREFIX + text, None, None, None, None))
    log(f"<< dome: {text}")
    return True


def dome_server():
    import http.server
    try:
        token = DOME_TOKEN_FILE.read_text().strip()
    except Exception:
        log("dome relay: no token file, listener off")
        return

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _reply(self, code, obj):
            body = json.dumps(obj).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/health":
                return self._reply(200, {"ok": True, "busy": BUSY.is_set(), "queued": JOBS.qsize()})
            self._reply(404, {"ok": False})

        def do_POST(self):
            if self.path != "/dome":
                return self._reply(404, {"ok": False})
            if self.headers.get("Authorization", "") != f"Bearer {token}":
                return self._reply(401, {"ok": False})
            try:
                n = min(int(self.headers.get("Content-Length") or 0), 8192)
                data = json.loads(self.rfile.read(n) or b"{}")
            except Exception:
                return self._reply(400, {"ok": False})
            text = str(data.get("text") or "")[:1000]
            mood, speech = dome_mood_reply(text)
            ok = False
            try:
                ok = dome_enqueue(text)
            except Exception as e:
                log(f"dome relay error: {e}")
            if not ok:
                mood, speech = "sad", "Sorry, I couldn't pass that on."
            self._reply(200, {"ok": ok, "mood": mood, "speech": speech,
                              "queued_behind": max(0, JOBS.qsize() - 1) + (1 if BUSY.is_set() else 0)})

    try:
        srv = http.server.ThreadingHTTPServer(("0.0.0.0", DOME_PORT), H)
    except OSError as e:
        log(f"dome relay: can't bind :{DOME_PORT}: {e}")
        return
    log(f"dome relay listening on :{DOME_PORT}")
    srv.serve_forever()


def main():
    offset = int(OFFSET_FILE.read_text()) if OFFSET_FILE.exists() else 0
    log(f"bridge started (agentic; model={MODEL}, people={sorted(p['name'] for p in PEOPLE.values())})")
    threading.Thread(target=worker_loop, daemon=True).start()
    threading.Thread(target=photo_flusher, daemon=True).start()
    threading.Thread(target=dome_server, daemon=True).start()
    while True:
        resp = api("getUpdates", {"offset": offset + 1, "timeout": 50}, timeout=65)
        if not resp or not resp.get("ok"):
            time.sleep(3)
            continue
        for upd in resp["result"]:
            offset = upd["update_id"]
            OFFSET_FILE.write_text(str(offset))
            msg = upd.get("message") or {}
            chat = msg.get("chat", {}).get("id")
            text = msg.get("text")
            # Voice note, audio file, or round video note -> transcribe in the
            # worker (keeps this poll loop from ever blocking on it).
            voice = msg.get("voice") or msg.get("audio") or msg.get("video_note")
            # Photo (Telegram sends several sizes; last is the largest), or an
            # image sent as a document/file attachment.
            photo = None
            doc = None
            if msg.get("photo"):
                photo = {"file_id": msg["photo"][-1]["file_id"]}
            else:
                d = msg.get("document") or {}
                if str(d.get("mime_type", "")).startswith("image/"):
                    photo = {"file_id": d["file_id"]}
                elif d.get("file_id"):
                    # Any other document/file attachment (netlist, PDF, .tel,
                    # zip, data export…). Downloaded and read in the worker.
                    doc = {"file_id": d["file_id"],
                           "file_name": d.get("file_name") or "attachment"}
            # A photo/file caption (if any) rides in as the message text.
            if (photo or doc) and not text:
                text = msg.get("caption")
            if chat is None or (not text and not voice and not photo and not doc):
                continue
            person = person_for(chat)
            if person is None:
                handle_unknown(chat, msg, text, voice, photo, doc)
                continue
            quoted = reply_context(msg)
            if quoted:
                log(f"<< (reply to: {quoted[:80]})")
            if person.get("role") == "rob" and text and text.strip().startswith(("/allow", "/deny", "/people")):
                admin_command(chat, text.strip())
                continue
            if voice:
                log(f"<< {chat}: [voice {str(voice.get('file_id',''))[:12]}… {voice.get('duration','?')}s]")
            elif photo:
                log(f"<< {chat}: [photo {str(photo.get('file_id',''))[:12]}…] {(text or '')[:50]}")
            elif doc:
                log(f"<< {chat}: [file {doc.get('file_name','?')}] {(text or '')[:50]}")
            else:
                log(f"<< {chat}: {text}")
            # /stats is answered instantly from the usage endpoint, no claude run
            # and no queueing behind a working job.
            if text and text.strip().lower() in ("/stats", "/usage"):
                stats = usage_stats()
                send(chat, stats)
                append_convo(f"{person['name']}: /stats", person)
                append_convo(f"Jarvis: {stats}", person)
                log(f">> {chat}: (stats) {stats[:80]}")
                continue
            # /stop (Rob only): kill the live run on the spot and flush anything
            # queued behind it. The killed run's own return path sends the
            # "stopped, as asked" confirmation, so this branch only speaks when
            # there was nothing to kill (or extra queued jobs got dropped).
            if person.get("role") == "rob" and text and text.strip().lower() in ("/stop", "/abort", "/kill"):
                flushed = 0
                try:
                    while True:
                        JOBS.get_nowait()
                        JOBS.task_done()
                        flushed += 1
                except queue.Empty:
                    pass
                with CURRENT_LOCK:
                    kill = CURRENT["kill"]
                append_convo(f"{person['name']}: {text.strip()}", person)
                if kill:
                    kill()
                    log(f"/stop: killed live run, flushed {flushed} queued")
                    if flushed:
                        send(chat, f"(Dropped {flushed} queued job{'s' if flushed != 1 else ''} too.)")
                else:
                    log(f"/stop: nothing running, flushed {flushed} queued")
                    msg_out = "Nothing running just now." + (f" Dropped {flushed} queued job{'s' if flushed != 1 else ''}." if flushed else "")
                    send(chat, msg_out)
                    append_convo(f"Jarvis: {msg_out}", person)
                continue
            # Photos batch up (see PHOTO_BUF) instead of one job per image.
            if photo and not voice and not doc:
                queue_photo(chat, photo, text, quoted)
                continue
            # If a job is already running, fold a plain text message straight
            # into the live run (like typing into Claude Code while it works)
            # instead of parking it behind a holding message. Media still
            # queues (needs downloading/transcribing first), as does anything
            # arriving once the run is winding down or a queue has formed.
            if BUSY.is_set() or not JOBS.empty():
                if text and not voice and not photo and not doc and JOBS.empty():
                    with CURRENT_LOCK:
                        inj = CURRENT["inject"] if CURRENT["chat"] == chat else None
                        cur_topic = CURRENT["topic"]
                    if inj and inj(f"{quoted}\n{text}" if quoted else text):
                        # Fold-ins skip the classifier: mid-job messages continue
                        # the live run's topic (and must not add latency).
                        append_convo(f"{person['name']}: " + (f"{quoted}\n{text}" if quoted else text), person, topic=cur_topic)
                        log(f"<< folded into live run: {text[:60]}")
                        continue
                send(chat, "Noted, I'll pick this up right after the current job.")
            JOBS.put((chat, text, {"file_id": voice["file_id"]} if voice else None, photo, doc, quoted))


if __name__ == "__main__":
    main()
