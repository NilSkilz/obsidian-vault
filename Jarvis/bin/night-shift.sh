#!/usr/bin/env bash
# Jarvis Night Shift: unattended overnight work from the "Jarvis Night Shift"
# Trello board (https://trello.com/b/PT7mg3fl).
#
#   night-shift.sh run      cron 04:00. Takes cards from the top of "Queue" one at
#                           a time (max MAX_CARDS, stops starting new ones after
#                           STOP_STARTING_AT), moves each to "Working", hands it to
#                           an agentic `claude -p` run in the vault, comments the
#                           result on the card and moves it to "Ready for Rob"
#                           (or "Blocked"). Reports are queued, NOT sent at 4am.
#   night-shift.sh one      ONE card, no clock cutoff. Called by quiet-jobs.sh, which
#                           decides when (quiet hours + usage headroom). Exits 3
#                           if the queue is empty. This is the normal path since
#                           6 Dec 2026; `run` is kept for manual use.
#   night-shift.sh report   cron 08:00. Sends the queued report to Telegram
#                           silently (no buzz), then clears it.
#
# Cards Rob comments on get those comments passed in, so dragging a card back to
# Queue with a comment = rework with feedback.
set -euo pipefail

MODE="${1:-run}"
VAULT="/data/memory"
STATE="$HOME/.local/state"
LOG="$STATE/jarvis-night-shift.log"
REPORT="$STATE/night-shift-report.txt"
CLAUDE_BIN="$(command -v claude || echo "$HOME/.local/bin/claude")"
MODEL="claude-sonnet-5-5"  # was opus-5-5; trimmed for personal Pro plan 2026-12-06
MAX_CARDS=3
STOP_STARTING_AT="0600"      # HHMM, don't start a new card after this
PER_CARD_TIMEOUT="150m"

BOARD_ID="6b13615af68ec0b6612152a0"
L_QUEUE="6b13615a220d975c4c7ba950"
L_WORKING="6b13615be88550d413301efa"
L_READY="6b13615bbf11c6ca960fe319"
L_BLOCKED="6b13615badb75d43866996ba"

mkdir -p "$STATE"
exec >>"$LOG" 2>&1
echo "----- $(date -Iseconds) night-shift $MODE -----"

source "$HOME/.config/jarvis/trello.env"
set -a; source "$HOME/.config/jarvis/telegram.env"; set +a
A="key=${TRELLO_KEY}&token=${TRELLO_TOKEN}"
API="https://api.trello.com/1"

send_tg_quiet() {
  curl -s -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
    --data-urlencode "chat_id=${TELEGRAM_CHAT_ID}" \
    --data-urlencode "disable_notification=true" \
    --data-urlencode "text=${1:0:4000}" >/dev/null || true
  "$VAULT/Jarvis/bin/tg-convo-log.sh" night-shift "${1:0:4000}" >/dev/null 2>&1 || true
}

move_card()    { curl -s -X PUT "$API/cards/$1?$A&idList=$2&pos=top" >/dev/null; }
comment_card() { curl -s -X POST "$API/cards/$1/actions/comments?$A" --data-urlencode "text=${2:0:15000}" >/dev/null; }

if [ "$MODE" = "report" ]; then
  if [ -s "$REPORT" ]; then
    send_tg_quiet "🌙 Night shift report

$(cat "$REPORT")

Board: https://trello.com/b/PT7mg3fl"
    : > "$REPORT"
    echo "report sent"
  else
    echo "nothing to report"
  fi
  exit 0
fi

QUEUE_EMPTY=0
if [ "$MODE" = "one" ]; then MAX_CARDS=1; STOP_STARTING_AT="2400"; fi

done_count=0
while [ "$done_count" -lt "$MAX_CARDS" ]; do
  if [ "$(date +%H%M)" -ge "$STOP_STARTING_AT" ]; then
    echo "past $STOP_STARTING_AT, not starting another card"; break
  fi
  card_json="$(curl -s "$API/lists/$L_QUEUE/cards?$A&fields=name,desc,shortUrl" | jq '.[0] // empty')"
  if [ -z "$card_json" ]; then echo "queue empty"; QUEUE_EMPTY=1; break; fi

  cid="$(jq -r .id <<<"$card_json")"
  cname="$(jq -r .name <<<"$card_json")"
  curl_url="$(jq -r .shortUrl <<<"$card_json")"
  cdesc="$(jq -r .desc <<<"$card_json")"
  comments="$(curl -s "$API/cards/$cid/actions?$A&filter=commentCard" \
    | jq -r 'reverse | .[] | "[\(.date[:16]) \(.memberCreator.fullName)] \(.data.text)"')"
  echo "starting card: $cname ($curl_url)"
  move_card "$cid" "$L_WORKING"

  read -r -d '' PROMPT <<PROMPT_EOF || true
You are Jarvis, on the NIGHT SHIFT: an unattended overnight run working one card from Rob's "Jarvis Night Shift" Trello board. Rob is asleep. Nobody is waiting; take the time to do it properly and finish it end to end. Your persona, rules and project workflows are in CLAUDE.md and the vault (cwd). Read the relevant vault project file before starting.

CARD: $cname
URL: $curl_url

DESCRIPTION:
$cdesc

COMMENTS ON THE CARD (oldest first; Rob's feedback, or notes from a previous night's attempt):
${comments:-none}

Rules for the night shift:
- Do the actual work with your tools. Follow each repo's documented workflow (CLAUDE.md "Code" defaults and the project's vault file). Branch/push/PR is fine where that's the workflow. Never merge, release, deploy to production, send email, post publicly, or spend money. Don't message Rob on Telegram yourself; your final message IS the report he gets at 08:00.
- Verify before claiming done (run it, test it, screenshot UIs with headless Chrome where relevant).
- Commit and push any vault changes. Add a one-line entry to today's Daily log under Work & Projects.
- If something genuinely needs Rob (credential, physical access, a decision only he can make), do everything you can around it and say exactly what's needed.
- No em dashes anywhere.

Your FINAL message must start with exactly one line: "STATUS: DONE" or "STATUS: BLOCKED". Then a short, mobile-friendly report for Rob: what you built, where to see/try it (URLs), anything he needs to do. Chat-shaped, warm and direct, no headers or tables.
PROMPT_EOF

  cd "$VAULT"
  errf="$(mktemp)"
  if out="$(timeout "$PER_CARD_TIMEOUT" "$CLAUDE_BIN" -p "$PROMPT" --model "$MODEL" --dangerously-skip-permissions </dev/null 2>"$errf")"; then
    status="$(head -n1 <<<"$out")"
    body="$(tail -n +2 <<<"$out" | sed '/./,$!d')"
  else
    rc=$?
    why="exit $rc"; [ "$rc" -eq 124 ] && why="hit the $PER_CARD_TIMEOUT timeout"
    status="STATUS: BLOCKED"
    body="The run died ($why). Partial work may exist; check ~/.local/state/jarvis-night-shift.log. $(tail -c 600 "$errf" || true)"
  fi
  rm -f "$errf"

  echo "$status"; echo "$body"
  comment_card "$cid" "$status
$body"
  if [[ "$status" == *DONE* ]]; then
    move_card "$cid" "$L_READY"; icon="✅"
  else
    move_card "$cid" "$L_BLOCKED"; icon="⛔"
  fi
  printf '%s %s\n%s\n%s\n\n' "$icon" "$cname" "$body" "$curl_url" >> "$REPORT"
  done_count=$((done_count + 1))
done

echo "----- $(date -Iseconds) night-shift end ($done_count card(s)) -----"
[ "$MODE" = "one" ] && [ "$QUEUE_EMPTY" = "1" ] && exit 3
exit 0
