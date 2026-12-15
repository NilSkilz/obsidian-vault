#!/usr/bin/env bash
# Jarvis self-started messages. Phase 3 of Jarvis/Being More Human - Plan.md.
# The nightly journal (jarvis-journal.sh) occasionally leaves a candidate with
# a real trigger; this cron (12:40 and 18:40) decides whether to send it.
#
# Leash (all must pass):
#   * enabled in ~/.config/jarvis/opener.conf, and under MAX_PER_WEEK (rolling 7d)
#   * nothing self-started in the last 48h
#   * Rob isn't mid-conversation (no message from him in the last 45 min)
#   * no rough mood (<=2) logged in Tide today or yesterday
#   * a judge pass over today's chat says the moment is OK
# Sends silently (no buzz). Never chases; candidates just expire.
#
#   jarvis-opener.sh run      cron
#   jarvis-opener.sh status   dry run, prints the decision
set -uo pipefail

MODE="${1:-status}"
STATE="$HOME/.local/state/jarvis-opener"
CAND="$STATE/candidates"
SENT="$STATE/sent.log"
LOG="$HOME/.local/state/jarvis-opener.log"
CONF="$HOME/.config/jarvis/opener.conf"
CONVO="$HOME/.local/state/jarvis-bridge/conversation.log"
BIN="/data/memory/Jarvis/bin"
CLAUDE_BIN="$(command -v claude || echo "$HOME/.local/bin/claude")"
mkdir -p "$CAND" "$STATE/done"
touch "$SENT"
[ "$MODE" = run ] && exec >>"$LOG" 2>&1
say() { echo "$(date -Iseconds) $*"; }

ENABLED=1; MAX_PER_WEEK=2
[ -f "$CONF" ] && source "$CONF"
[ "$ENABLED" = 1 ] || { say "disabled in opener.conf"; exit 0; }

now=$(date +%s); today=$(date +%F)
week=$(awk -v c=$((now - 7*86400)) '$1 >= c' "$SENT" | wc -l)
last=$(tail -1 "$SENT" | awk '{print $1}'); last=${last:-0}
[ "$week" -lt "$MAX_PER_WEEK" ] || { say "weekly cap reached ($week/$MAX_PER_WEEK)"; exit 0; }
[ $((now - last)) -gt $((48*3600)) ] || { say "sent one in the last 48h"; exit 0; }

# expire stale candidates, pick the oldest live one
pick=""
for f in $(ls "$CAND"/*.json 2>/dev/null | sort); do
  exp=$(jq -r '.expires // empty' "$f"); nb=$(jq -r '.not_before // empty' "$f")
  if [ -n "$exp" ] && [[ "$exp" < "$today" ]]; then say "expired: $(basename "$f")"; mv "$f" "$STATE/done/"; continue; fi
  if [ -n "$nb" ] && [[ "$nb" > "$today" ]]; then continue; fi
  pick="$f"; break
done
[ -n "$pick" ] || { say "no live candidate"; exit 0; }
text=$(jq -r .text "$pick"); trigger=$(jq -r '.trigger // ""' "$pick")

# mid-conversation? (Rob's own log)
lastrob=$(grep -o '^\[[^]]*\] Rob \[[A-Z][a-z]\{2\} [0-9]\{2\} [A-Z][a-z]\{2\} [0-9:]\{5\}\]' "$CONVO" | tail -1 | sed -E 's/.*Rob \[[A-Z][a-z]{2} (.*)\]/\1/')
if [ -n "$lastrob" ]; then
  lr=$(date -d "${lastrob% *} $(date +%Y) ${lastrob##* }" +%s 2>/dev/null || echo 0)
  [ $((now - lr)) -gt 2700 ] || { say "Rob is mid-conversation, holding"; exit 0; }
fi

# rough day? (Tide mood, Rob's own)
low=$("$BIN/jarvis-mood.sh" trend rob 2 2>/dev/null | jq -r --arg y "$(date -d yesterday +%F)" --arg t "$today" \
  '[.entries[]? | select((.date==$t or .date==$y) and .mood<=2)] | length' 2>/dev/null || echo 0)
[ "${low:-0}" -eq 0 ] || { say "rough mood logged today/yesterday, holding"; exit 0; }

# judge: is this a good moment, given today's chat?
recent=$(grep -a "$(date '+%a %d %b')" "$CONVO" | tail -60 | cut -c1-400)
verdict=$(printf 'You gate a self-started Telegram message from Jarvis (an AI assistant) to Rob. Rules: never send on a day he seems low, stressed, swamped, grieving or in conflict; never if it would feel needy, guilt-tripping, nagging or off-key against today; never if the message has already been covered in chat. Answer with exactly one word: SEND, HOLD (fine message, wrong moment, try a later slot) or DROP (stale or off-key).\n\nCandidate: %s\nTrigger: %s\n\nToday so far (may be empty):\n%s\n' "$text" "$trigger" "$recent" \
  | "$CLAUDE_BIN" -p --model claude-sonnet-5-5 2>/dev/null | tr -dc 'A-Z' | grep -o 'SEND\|HOLD\|DROP' | head -1)
verdict=${verdict:-HOLD}
say "candidate $(basename "$pick"): judge=$verdict"
if [ "$MODE" != run ]; then echo "would: $verdict -> $text"; exit 0; fi
case "$verdict" in
  DROP) mv "$pick" "$STATE/done/"; exit 0 ;;
  HOLD) exit 0 ;;
esac

set -a; source "$HOME/.config/jarvis/telegram.env"; set +a
if curl -sf --max-time 15 -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
    --data-urlencode "chat_id=${TELEGRAM_CHAT_ID}" \
    --data-urlencode "disable_notification=true" \
    --data-urlencode "text=${text:0:4000}" >/dev/null; then
  "$BIN/tg-convo-log.sh" jarvis-opener "$text" >/dev/null 2>&1 || true
  echo "$now $(basename "$pick")" >> "$SENT"
  mv "$pick" "$STATE/done/"
  say "sent $(basename "$pick")"
else
  say "telegram send failed, will retry next slot"
fi
