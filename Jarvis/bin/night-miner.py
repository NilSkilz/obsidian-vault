#!/usr/bin/env python3
"""Night Shift miner: keep the Night Shift queue fed.

Night Shift only ever built what Rob remembered to put on the board, so most
nights it found an empty queue and went back to bed. This job (run by
quiet-jobs.py, every night, BEFORE the card runner) looks at what Rob keeps
coming back to and proposes ONE self-contained card into the board's
"Proposed" list. Nothing gets built until Rob approves it by dragging it to
Queue (or telling me to). Idea lifted from sleepytoken (Inspiration Log,
20 Dec 2026), built our own way because sleepytoken reads every agent session
on the box, and that includes family conversations I must never read.

Sources, Rob-only and hand-picked (NOT every session on the box):
  * Follow-ups sections of the last 21 Daily logs
  * "We could riff on this by" lines from Ideas/Inspiration Log.md (last 40)
  * Ops/Proposals.md (open entries)
  * Rob's chat topic threads, ranked by how many days he came back to each
  * jarvis-recall hits on Rob's own wish phrases in chat, last 30 days
    (the recall db already excludes every family log and Private/Aimee)
  * Every card ever on the board, archived too, so nothing is re-proposed

The ranking runs as `claude -p` with NO tools: it only sees the text above and
returns JSON. Cheap (Sonnet, one shot) and can't wander into private pockets.

    night-miner.py          normal run (skips if Queue has work or Proposed is full)
    night-miner.py --dry    gather + rank, print the proposal, create nothing
Exit 0 = ran or skipped cleanly.
"""
import datetime as dt
import glob
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request

VAULT = "/data/memory"
BIN = f"{VAULT}/Jarvis/bin"
STATE = os.path.expanduser("~/.local/state")
LOG = f"{STATE}/jarvis-night-miner.log"
REPORT = f"{STATE}/night-shift-report.txt"   # shared with night-shift.sh's 08:00 report
MODEL = "claude-sonnet-5-5"
CLAUDE = os.path.expanduser("~/.local/bin/claude")

BOARD = "6b13615af68ec0b6612152a0"
L_PROPOSED = "6b27cbe642c54233bf8cf155"
L_QUEUE = "6b13615a220d975c4c7ba950"
MAX_PENDING = 2        # don't pile up unreviewed proposals
DAILY_DAYS = 21
RECALL_DAYS = 30
WISH_QUERIES = [
    '"would be nice" OR "be good if" OR "wish"',
    '"at some point" OR "one day" OR "eventually"',
    '"we should" OR "could we" OR "can we build" OR "can you build"',
    '"remind me" OR "don\'t forget" OR "need to sort"',
    '"annoying" OR "keeps breaking" OR "every time"',
]

DRY = "--dry" in sys.argv


def log(msg):
    with open(LOG, "a") as f:
        f.write(f"{dt.datetime.now():%Y-%m-%d %H:%M:%S} {msg}\n")
    print(msg)


def env_file(path):
    out = {}
    for line in open(os.path.expanduser(path)):
        line = line.strip()
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            out[k.replace("export ", "").strip()] = v.strip().strip('"').strip("'")
    return out


T = env_file("~/.config/jarvis/trello.env")
AUTH = {"key": T["TRELLO_KEY"], "token": T["TRELLO_TOKEN"]}


def trello(method, path, **params):
    q = urllib.parse.urlencode({**AUTH, **({} if method == "POST" else params)})
    data = urllib.parse.urlencode(params).encode() if method == "POST" else None
    req = urllib.request.Request(f"https://api.trello.com/1{path}?{q}", data=data, method=method)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def daily_followups():
    cutoff = dt.date.today() - dt.timedelta(days=DAILY_DAYS)
    out = []
    for p in sorted(glob.glob(f"{VAULT}/Daily/2*.md")):
        try:
            d = dt.date.fromisoformat(os.path.basename(p)[:10])
        except ValueError:
            continue
        if d < cutoff:
            continue
        text = open(p).read()
        m = re.search(r"^## Follow-ups\s*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
        if m and m.group(1).strip():
            out.append(f"[{d}]\n{m.group(1).strip()}")
    return "\n\n".join(out)


def inspiration_riffs():
    lines = open(f"{VAULT}/Ideas/Inspiration Log.md").read().splitlines()
    out, heading = [], ""
    for ln in lines:
        if ln.startswith("#"):
            heading = ln.lstrip("# ").strip()
        elif re.match(r"^\s*-\s*\*\*", ln):
            heading = re.sub(r"[*\[\]]", "", ln.strip("- ").split(":")[0])[:90]
        if "riff on this" in ln.lower():
            out.append(f"[{heading}] {ln.split(':*', 1)[-1].strip()}")
    return "\n".join(out[-40:])


def proposals():
    try:
        t = open(f"{VAULT}/Ops/Proposals.md").read()
    except OSError:
        return ""
    return "\n".join(re.findall(r"^## .+$", t, re.M))


def recall_wishes():
    since = str(dt.date.today() - dt.timedelta(days=RECALL_DAYS))
    seen, out = set(), []
    for q in WISH_QUERIES:
        r = subprocess.run([f"{BIN}/jarvis-recall", q, "--source", "chat", "--role", "rob",
                            "--since", since, "-n", "15", "--recent"],
                           capture_output=True, text=True, timeout=60)
        for block in r.stdout.split("\n\n"):
            lines = [l.strip() for l in block.strip().splitlines() if l.strip() and not l.strip().startswith("->")]
            if len(lines) < 2:
                continue
            head = re.sub(r"^#\d+\s+", "", lines[0])
            body = " ".join(lines[1:]).replace("[[", "").replace("]]", "")[:400]
            if body in seen:
                continue
            seen.add(body)
            out.append(f"{head}: {body}")
    return "\n".join(out[:60])


CONVO = os.path.expanduser("~/.local/state/jarvis-bridge/conversation.log")  # Rob's own log only
LINE = re.compile(r"^\[([a-z0-9-]+)\] Rob \[\w{3} (\d{1,2} \w{3}) \d\d:\d\d\]: (.*)")


def topic_recurrence():
    """Rob's topic threads over the last RECALL_DAYS: how many distinct days he
    came back to each, plus his latest words there. Recurrence is the signal."""
    today = dt.date.today()
    cutoff = today - dt.timedelta(days=RECALL_DAYS)
    topics = {}
    with open(CONVO, errors="replace") as f:
        for ln in f:
            m = LINE.match(ln)
            if not m:
                continue
            slug, dm, text = m.groups()
            try:
                d = dt.datetime.strptime(f"{dm} {today.year}", "%d %b %Y").date()
            except ValueError:
                continue
            if d > today:
                d = d.replace(year=today.year - 1)
            if d < cutoff:
                continue
            t = topics.setdefault(slug, {"days": set(), "n": 0, "last": []})
            t["days"].add(d)
            t["n"] += 1
            t["last"] = (t["last"] + [f"{d:%d %b}: {text.strip()[:220]}"])[-3:]
    ranked = sorted(topics.items(), key=lambda kv: (len(kv[1]["days"]), kv[1]["n"]), reverse=True)[:25]
    return "\n\n".join(f"[{slug}] {len(t['days'])} days, {t['n']} msgs, last {max(t['days']):%d %b}\n  " +
                        "\n  ".join(t["last"]) for slug, t in ranked)


def board_history():
    cards = trello("GET", f"/boards/{BOARD}/cards/all", fields="name,idList,closed")
    lists = {l["id"]: l["name"] for l in trello("GET", f"/boards/{BOARD}/lists", filter="all")}
    return cards, "\n".join(f"- {c['name']} ({lists.get(c['idList'], '?')}{', archived' if c['closed'] else ''})"
                            for c in cards)


PROMPT = """You are Jarvis's Night Shift miner. Rob is asleep. Your only job: from the material below, pick the ONE thing most worth building overnight as an unattended Night Shift card, or decide nothing qualifies.

A good card:
- Comes from something Rob keeps coming back to (mentioned on more than one day, or a follow-up that keeps rolling over) or a riff that clearly fits his live projects. Recurrence beats novelty.
- Can be finished end to end by an unattended agent in under ~2 hours on this box: code, a script, research written up, a prototype, a vault doc. It may branch/push/open a PR, but never merge, deploy to production, spend money, email, post publicly or message anyone.
- Doesn't need Rob mid-way (no physical access, credentials he hasn't given, decisions only he can make).
- Is technical or practical. NEVER propose anything touching Aimee, the kids, relationships, ENM/kink social life, health/mood, money decisions or private feelings. Builds for kink hardware projects already in the vault (e.g. Saline Pump) are fine.
- Is NOT already on the board (list below, archived ones included: those were done or rejected, never re-propose them or a near-duplicate).

Be picky. If nothing clears the bar, say so: an empty night is better than a filler card.

Return ONLY a JSON object, no prose, no code fence:
{{"propose": true|false,
  "skip_reason": "<if false, one line>",
  "title": "<card title, <70 chars>",
  "why": "<1-2 sentences: why this, why now, citing where it keeps coming up with dates>",
  "sources": ["<date + source, e.g. 'Daily 2026-12-14 follow-ups'>", ...],
  "spec": "<the card description the overnight agent will work from: Goal, Done when (checkable), Constraints, Where (repo/path), and an 'Open questions' list where each has your answer tagged [from notes: <source>] or [my guess]. Self-contained: the agent sees only this card.>"}}

No em dashes anywhere in your output.

=== TODAY ===
{today}

=== ALREADY ON THE BOARD (never repeat) ===
{board}

=== DAILY LOG FOLLOW-UPS (last {daily_days} days) ===
{followups}

=== OPEN OPS PROPOSALS (these need Rob's yes; only propose prep work around them) ===
{proposals}

=== INSPIRATION LOG: "we could riff on this by" (latest 40) ===
{riffs}

=== WHAT ROB KEEPS COMING BACK TO: his chat topics, last {recall_days} days, ranked by distinct days (his latest lines in each) ===
{topics}

=== ROB'S OWN WORDS IN CHAT, wish/annoyance phrases (last {recall_days} days) ===
{wishes}
"""


def main():
    try:
        queue = trello("GET", f"/lists/{L_QUEUE}/cards", fields="name")
        pending = trello("GET", f"/lists/{L_PROPOSED}/cards", fields="name")
    except Exception as e:
        log(f"trello unreachable: {e}")
        return 1
    if queue and not DRY:
        log(f"queue has {len(queue)} card(s), nothing to mine")
        return 0
    if len(pending) >= MAX_PENDING and not DRY:
        log(f"{len(pending)} proposals already waiting for Rob, not adding more")
        return 0

    cards, board = board_history()
    prompt = PROMPT.format(
        today=f"{dt.date.today():%A %d %B %Y}", board=board or "(empty)",
        daily_days=DAILY_DAYS, followups=daily_followups() or "(none)",
        proposals=proposals() or "(none)", riffs=inspiration_riffs() or "(none)",
        recall_days=RECALL_DAYS, topics=topic_recurrence() or "(none)",
        wishes=recall_wishes() or "(none)")
    log(f"mining: prompt {len(prompt)} chars")

    r = subprocess.run([CLAUDE, "-p", prompt, "--model", MODEL, "--tools", ""],
                       capture_output=True, text=True, timeout=900, cwd="/tmp", stdin=subprocess.DEVNULL)
    m = re.search(r"\{.*\}", r.stdout, re.S)
    if r.returncode != 0 or not m:
        log(f"claude failed rc={r.returncode}: {(r.stdout + r.stderr)[-500:]}")
        return 1
    try:
        p = json.loads(m.group(0))
    except json.JSONDecodeError as e:
        log(f"bad JSON from claude: {e}: {m.group(0)[:500]}")
        return 1

    if not p.get("propose"):
        log(f"no proposal tonight: {p.get('skip_reason', '?')}")
        return 0
    title = p["title"].strip()[:100]
    if any(c["name"].strip().lower() == title.lower() for c in cards):
        log(f"duplicate title, dropped: {title}")
        return 0
    desc = (f"{p['spec'].strip()}\n\n---\n**Why this (miner, {dt.date.today()}):** {p['why'].strip()}\n"
            f"**Sources:** " + "; ".join(p.get("sources", [])))
    if DRY:
        print(f"\nWOULD PROPOSE: {title}\n\n{desc}")
        return 0

    card = trello("POST", "/cards", idList=L_PROPOSED, name=title, desc=desc[:16000], pos="top")
    log(f"proposed: {title} {card['shortUrl']}")
    with open(REPORT, "a") as f:
        f.write(f"💡 New proposal: {title}\n{p['why'].strip()}\n"
                f"Drag it to Queue to approve (or just tell me \"go on the proposal\"), archive it to reject.\n"
                f"{card['shortUrl']}\n\n")
    return 0


if __name__ == "__main__":
    os.makedirs(STATE, exist_ok=True)
    sys.exit(main())
