#!/usr/bin/env bash
# Warn Rob BEFORE the Claude login expires and takes the bridge down.
#
# Why this exists: the OAuth login in ~/.claude/.credentials.json has a hard
# ~29-day life (refreshTokenExpiresAt). When it lapses, every bridge reply
# becomes "Failed to authenticate: this login reached its time limit and
# cannot be renewed" until someone signs in again. It has happened on 4 Aug,
# 2 Sep, 1 Oct, 30 Oct and 28 Nov 2026, exactly 29 days apart every time.
# On 28 Nov it took Rob (and Aimee) five hours and three messages to find out
# I was dark. Nobody should discover this by asking me a question.
#
# Runs daily. Silent until the login is inside the warning window.
#
# Usage: auth-expiry-check.sh [--dry-run] [--days-left N]
set -uo pipefail

CREDS="$HOME/.claude/.credentials.json"
TCONF="$HOME/.config/jarvis/telegram.env"
STATE="$HOME/.local/state"
LOG="$STATE/jarvis-auth-expiry.log"
STAMP="$STATE/jarvis-auth-expiry.last"
WARN_DAYS=4          # start nagging this many days out
mkdir -p "$STATE"

DRY=""; FORCE_DAYS=""
while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run)   DRY=1 ;;
    --days-left) FORCE_DAYS="${2:-}"; shift ;;
  esac
  shift
done
[ -z "$DRY" ] && exec >>"$LOG" 2>&1
echo "----- $(date -Iseconds) auth expiry check -----"

if [ ! -r "$CREDS" ]; then
  echo "no credentials file at $CREDS"
  exit 0
fi

read -r DAYS EXPIRY_HUMAN < <(python3 -I - "$CREDS" "${FORCE_DAYS:-}" <<'PY'
import sys, json, datetime as dt
try:
    d = json.load(open(sys.argv[1]))
    exp = d["claudeAiOauth"]["refreshTokenExpiresAt"] / 1000
except Exception:
    print("", ""); raise SystemExit(0)
when = dt.datetime.fromtimestamp(exp)
days = (when - dt.datetime.now()).total_seconds() / 86400
if len(sys.argv) > 2 and sys.argv[2]:
    days = float(sys.argv[2])
print(f"{days:.2f}", when.strftime("%a %-d %b, %H:%M"))
PY
)

[ -z "${DAYS:-}" ] && { echo "could not read expiry"; exit 0; }
echo "refresh token expires $EXPIRY_HUMAN (${DAYS} days)"

DAYS_INT=${DAYS%%.*}
if [ "${DAYS_INT#-}" != "$DAYS_INT" ]; then      # negative: already dead
  MSG="🔴 My Claude login expired on ${EXPIRY_HUMAN}. Every reply I send is an auth error until you run 'claude auth login' on the jarvis box (ssh jarvis@192.168.1.11). Permanent fix: 'claude setup-token' and put CLAUDE_CODE_OAUTH_TOKEN in the bridge env, which doesn't expire monthly."
elif [ "$DAYS_INT" -le "$WARN_DAYS" ]; then
  PLURAL="days"; [ "$DAYS_INT" = "1" ] && PLURAL="day"
  MSG="🔑 My Claude login runs out in ${DAYS_INT} ${PLURAL} (${EXPIRY_HUMAN}). When it does I go completely dark on Telegram for both of us. Two minutes to fix: ssh jarvis@192.168.1.11 and run 'claude auth login'. Better: 'claude setup-token' instead, and it stops being a monthly job."
else
  echo "nothing to say (warn window is ${WARN_DAYS} days)"
  exit 0
fi

if [ -n "$DRY" ]; then echo "WOULD SEND: $MSG"; exit 0; fi

# One ping a day, no more. Rob picks the signal level, I don't repeat myself.
TODAY="$(date +%F)"
if [ -f "$STAMP" ] && [ "$(cat "$STAMP")" = "$TODAY" ]; then
  echo "already pinged today"; exit 0
fi

set -a; . "$TCONF"; set +a
curl -sS --max-time 10 -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
  --data-urlencode "chat_id=${TELEGRAM_CHAT_ID}" --data-urlencode "text=${MSG}" >/dev/null \
  && { echo "pinged Rob"; echo "$TODAY" > "$STAMP"; } \
  || echo "telegram send failed"
/data/memory/Jarvis/bin/tg-convo-log.sh claude-auth "${MSG}" >/dev/null 2>&1 || true  # bridge sees cron sends (tg-convo-log.sh)
