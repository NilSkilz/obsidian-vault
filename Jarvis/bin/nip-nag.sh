#!/usr/bin/env bash
# Hourly nag for Rob to name himself as driver on the D&C NIP (asked 30 Dec 2026:
# "remind me tomorrow, every hour from 11am ... nag me till I do it").
# Cron: 0 11-22 * * *. Starts 31 Dec. Stops (and strips its own cron line) when
# the Todoist task is completed/deleted, ~/.local/state/nip-nag.done exists,
# or after the 12 Jan legal deadline.
set -euo pipefail
TASK="6jCf95qJ644fH5F5"
DONE="$HOME/.local/state/nip-nag.done"
LOG="$HOME/.local/state/nip-nag.log"
exec >>"$LOG" 2>&1
echo "--- $(date -Iseconds) ---"
strip(){ ( crontab -l 2>/dev/null | grep -v "nip-nag.sh" ) | crontab - || true; echo "stopped: $1"; exit 0; }

TODAY="$(date +%F)"
[[ "$TODAY" < "2026-12-31" ]] && { echo "not started yet"; exit 0; }
[[ "$TODAY" > "2027-01-12" ]] && strip "past deadline"
[ -f "$DONE" ] && strip "done flag"

source "$HOME/.config/jarvis/todoist.env"
STATE="$(curl -s -m 20 -H "Authorization: Bearer $TODOIST_TOKEN" "https://api.todoist.com/api/v1/tasks/$TASK" \
  | python3 -I -c 'import json,sys
try: d=json.load(sys.stdin); print("done" if d.get("checked") or d.get("is_deleted") else "open")
except Exception: print("unknown")')"
[ "$STATE" = "done" ] && strip "todoist task complete"

H=$(date +%-H)
case $(( H % 4 )) in
  0) HEAD="⏰ NIP nag. Still not done. Five minutes, then I shut up." ;;
  1) HEAD="⏰ Hourly reminder you asked for: name yourself on the police NIP." ;;
  2) HEAD="⏰ Me again. The NIP. You told me to nag, so I'm nagging." ;;
  3) HEAD="⏰ NIP still open. Every hour this stays undone, I come back." ;;
esac
MSG="$HEAD

Portal: https://devon-cornwall.rsportal.org.uk/
Notice: 0503162144877920
PIN: 819324
Licence no: STOKE812143RM9ZJ (from your Sept 2024 email, check vs the card)

Name yourself as the driver and submit. Then tick the Todoist task (or tell me \"done\") and these stop. Hard deadline ~12 Jan."

source "$HOME/.config/jarvis/telegram.env"
curl -s -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
  --data-urlencode "chat_id=${TELEGRAM_CHAT_ID}" --data-urlencode "text=${MSG}" \
  --data-urlencode "disable_web_page_preview=true" >/dev/null
/data/memory/Jarvis/bin/tg-convo-log.sh reminder "$MSG" >/dev/null 2>&1 || true
echo "sent (todoist=$STATE)"
