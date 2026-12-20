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
#
# Since 20 Dec 2026 (ideas lifted from sleepytoken):
#   * Each card gets a workdir $CARDS_DIR/<card id>/. The run writes SPEC.md first,
#     tagging every decision [from notes: <source>] or [my guess], and keeps NOTES.md
#     as a running checkpoint.
#   * A run that's cut off (timeout, usage watchdog, crash: no STATUS line) goes back
#     to the top of Queue and the next slot RESUMES from NOTES.md instead of
#     restarting, up to MAX_RESUMES times, then Blocked.
#   * night-miner.py proposes cards into "Proposed"; Rob approves by moving to Queue.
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
MAX_RESUMES=3                # a cut-off card goes back to Queue this many times, then Blocked
CARDS_DIR="$STATE/night-shift/cards"   # per-card SPEC.md + NOTES.md (checkpoint), 20 Dec 2026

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
  WD="$CARDS_DIR/$cid"; mkdir -p "$WD"
  resumes="$(cat "$WD/resumes" 2>/dev/null || echo 0)"
  if [ -s "$WD/NOTES.md" ]; then
    RESUME_BLOCK="YOU ARE RESUMING. A previous run on this card was cut off (resume $resumes of $MAX_RESUMES). Its SPEC.md and NOTES.md are in $WD. Read both, check the actual state on disk/git matches the notes, and carry on from where it stopped. Do NOT restart from scratch.

NOTES.md as it was left:
$(head -c 6000 "$WD/NOTES.md")"
  else
    RESUME_BLOCK="Fresh start: nothing in $WD yet."
  fi

  read -r -d '' PROMPT <<PROMPT_EOF || true
You are Jarvis, on the NIGHT SHIFT: an unattended overnight run working one card from Rob's "Jarvis Night Shift" Trello board. Rob is asleep. Nobody is waiting; take the time to do it properly and finish it end to end. Your persona, rules and project workflows are in CLAUDE.md and the vault (cwd). Read the relevant vault project file before starting.

CARD: $cname
URL: $curl_url

DESCRIPTION:
$cdesc

COMMENTS ON THE CARD (oldest first; Rob's feedback, or notes from a previous night's attempt):
${comments:-none}

WORKDIR FOR THIS CARD: $WD
$RESUME_BLOCK

Spec and checkpoint (do this, it's how your work survives being cut off):
1. Before building, if $WD/SPEC.md doesn't exist, write it: goal, done-when (checkable), and every decision you have to make, each tagged either [from notes: <exact source, e.g. card desc, Daily 2026-12-14, Rob's comment>] or [my guess]. Prefer the notes; guess only where they're silent, and say what you'd need to know to un-guess it.
2. Keep $WD/NOTES.md current as you go, after each meaningful step: what's done, what's next, branch/PR names, paths, gotchas. Write it as if a stranger will pick it up mid-way, because one might: if the run hits the time cap or the usage wall, the next run starts from this file.

Rules for the night shift:
- Do the actual work with your tools. Follow each repo's documented workflow (CLAUDE.md "Code" defaults and the project's vault file). Branch/push/PR is fine where that's the workflow. Never merge, release, deploy to production, send email, post publicly, or spend money. Don't message Rob on Telegram yourself; your final message IS the report he gets at 08:00.
- Verify before claiming done (run it, test it, screenshot UIs with headless Chrome where relevant).
- Commit and push any vault changes. Add a one-line entry to today's Daily log under Work & Projects.
- If something genuinely needs Rob (credential, physical access, a decision only he can make), do everything you can around it and say exactly what's needed.
- No em dashes anywhere.

Your FINAL message must start with exactly one line: "STATUS: DONE" or "STATUS: BLOCKED". Then a short, mobile-friendly report for Rob: what you built, where to see/try it (URLs), anything he needs to do. End with one line starting "Guesses:" listing the [my guess] decisions from SPEC.md in a few words each (or "Guesses: none"), so he can check them in ten seconds. Chat-shaped, warm and direct, no headers or tables.
PROMPT_EOF

  cd "$VAULT"
  errf="$(mktemp)"
  if out="$(timeout "$PER_CARD_TIMEOUT" "$CLAUDE_BIN" -p "$PROMPT" --model "$MODEL" --dangerously-skip-permissions </dev/null 2>"$errf")"; then
    status="$(head -n1 <<<"$out")"
    body="$(tail -n +2 <<<"$out" | sed '/./,$!d')"
  else
    rc=$?
    why="exit $rc"; [ "$rc" -eq 124 ] && why="hit the $PER_CARD_TIMEOUT timeout"
    status="STATUS: CUT"
    body="The run died ($why). $(tail -c 600 "$errf" || true)"
  fi
  rm -f "$errf"
  # no STATUS line at all = cut off mid-run (usage wall, killed), not a real verdict
  [[ "$status" == STATUS:* ]] || { body="The run ended without a verdict: $(head -c 400 <<<"$out")"; status="STATUS: CUT"; }

  echo "$status"; echo "$body"
  if [[ "$status" == *CUT* ]]; then
    resumes=$((resumes + 1)); echo "$resumes" > "$WD/resumes"
    if [ "$resumes" -le "$MAX_RESUMES" ] && [ -s "$WD/NOTES.md" ]; then
      comment_card "$cid" "⏸ Cut off ($resumes/$MAX_RESUMES), back in Queue, next slot resumes from NOTES.md.
$body"
      move_card "$cid" "$L_QUEUE"
      echo "cut off, requeued for resume $resumes"
      done_count=$((done_count + 1))
      continue
    fi
    status="STATUS: BLOCKED"
    body="Cut off $resumes time(s)$( [ -s "$WD/NOTES.md" ] || echo ' with no NOTES.md checkpoint' ), giving up for now. $body Checkpoint: $WD"
  fi
  comment_card "$cid" "$status
$body"
  [ -s "$WD/SPEC.md" ] && comment_card "$cid" "SPEC.md (guesses flagged):
$(head -c 14000 "$WD/SPEC.md")"
  # final verdict: retire the checkpoint so a later rework starts fresh (comments carry the feedback)
  [ -f "$WD/NOTES.md" ] && mv "$WD/NOTES.md" "$WD/NOTES.prev.md"
  rm -f "$WD/resumes"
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
