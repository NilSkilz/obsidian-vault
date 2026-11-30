#!/bin/sh
# Record an automated (cron/script) Telegram message to Rob in the bridge's
# conversation.log, so when he replies "fix it pls" the bridge's topic classifier
# and context builder can see what "it" was. Cron scripts send via their own curl,
# so without this the bridge never knows they spoke (30 Nov 2026, second time).
#
# Usage: tg-convo-log.sh <slug> <text> [chat_id]
#        tg-convo-log.sh <slug> - [chat_id]      (text on stdin)
#   slug:    topic slug, [a-z0-9][a-z0-9-]{0,23} (e.g. seo-review, email-check)
#   chat_id: the chat the message went to. If given and it is NOT Rob's chat
#            (TELEGRAM_CHAT_ID in telegram.env), this is a no-op: Aimee's and
#            everyone else's logs stay out of it.
#
# Writes one entry the bridge parses as a Jarvis entry with a topic and a stamp:
#   [<slug>] Jarvis [Mon 30 Nov 10:10]: (automated <slug> message) <first line>
#   <continuation lines>
# Continuation lines that could pass for a new entry start ("[x] ...", "Rob: ...",
# "Name [..]: ...") get a leading space. One flock-guarded O_APPEND write.
# TG_CONVO_STAMP="Mon 30 Nov 10:12" overrides the stamp (for backfills).
# Never fails the caller: any error is swallowed (exit 0).
SLUG="$1"; TEXT="$2"; CHAT="$3"
[ -z "$SLUG" ] && { echo "usage: tg-convo-log.sh <slug> <text|-> [chat_id]" >&2; exit 0; }
[ "$TEXT" = "-" ] && TEXT="$(cat)"
TCONF="$HOME/.config/jarvis/telegram.env"
ROB_CHAT="$(sed -n 's/^TELEGRAM_CHAT_ID=//p' "$TCONF" 2>/dev/null | tr -d '"'"'"' ' | head -1)"
if [ -n "$CHAT" ] && [ "$CHAT" != "$ROB_CHAT" ]; then exit 0; fi
LOGFILE="${JARVIS_CONVO_LOG:-$HOME/.local/state/jarvis-bridge/conversation.log}"
python3 - "$SLUG" "$TEXT" "$LOGFILE" <<'PY' 2>/dev/null || true
import fcntl, os, re, sys, time
slug, text, path = sys.argv[1], sys.argv[2], sys.argv[3]
slug = re.sub(r"[^a-z0-9-]", "-", slug.lower()).strip("-")[:24] or "automated"
if not re.match(r"[a-z0-9]", slug):
    slug = "a" + slug[:23]
lines = [l.rstrip() for l in text.strip("\n").splitlines()] or ["(empty)"]
risky = re.compile(r"^(\[[^\]]*\]|[^\s:\[]+(\s\[[^\]]*\])?:\s)")
stamp = os.environ.get("TG_CONVO_STAMP") or time.strftime('%a %d %b %H:%M')
out = [f"[{slug}] Jarvis [{stamp}]: (automated {slug} message) {lines[0]}"]
out += [(" " + l) if risky.match(l) else l for l in lines[1:]]
data = ("\n".join(out) + "\n").encode()
os.makedirs(os.path.dirname(path), exist_ok=True)
with open(path + ".lock", "a") as lk:
    fcntl.flock(lk, fcntl.LOCK_EX)
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    try:
        os.write(fd, data)
    finally:
        os.close(fd)
PY
exit 0
