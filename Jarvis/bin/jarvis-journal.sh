#!/usr/bin/env bash
# Jarvis nightly journal: a short, TRUE reflection on the day, so any "I was
# chewing on X" in chat is something that actually happened. Phase 2 of
# Jarvis/Being More Human - Plan.md (Rob, 15 Dec 2026: "implement this").
#
# Runs from quiet-jobs.py (every night, in spare overnight usage). Reads the
# day's Telegram conversation since its own byte offset (Rob's own log only),
# writes Jarvis/Journal/YYYY-MM-DD.md, tends the curiosity / views / topics /
# callbacks files, and may leave ONE opener candidate for jarvis-opener.sh.
# Sends nothing to Rob.
set -euo pipefail

VAULT="/data/memory"
CONVO="$HOME/.local/state/jarvis-bridge/conversation.log"
OFFSET_FILE="$HOME/.local/state/jarvis-journal.offset"
LOG="$HOME/.local/state/jarvis-journal.log"
CAND_DIR="$HOME/.local/state/jarvis-opener/candidates"
CLAUDE_BIN="$(command -v claude || echo "$HOME/.local/bin/claude")"
MIN_NEW_LINES=10

mkdir -p "$(dirname "$LOG")" "$CAND_DIR" "$VAULT/Jarvis/Journal"
exec >>"$LOG" 2>&1
echo "----- $(date -Iseconds) journal start -----"

# The night belongs to the day that just ended.
if [ "$(date +%H)" -lt 12 ]; then DAY="$(date -d yesterday +%F)"; else DAY="$(date +%F)"; fi
OUT="$VAULT/Jarvis/Journal/$DAY.md"
if [ -f "$OUT" ]; then echo "journal for $DAY already written"; exit 0; fi

END="$(wc -c < "$CONVO")"
START="$(cat "$OFFSET_FILE" 2>/dev/null || echo 0)"
if ! [[ "$START" =~ ^[0-9]+$ ]] || [ "$START" -gt "$END" ]; then START=0; fi
if [ "$START" -eq 0 ]; then START=$(( END > 150000 ? END - 150000 : 0 )); fi  # first run: last ~day only

SLICE="$(mktemp /tmp/jarvis-journal.XXXXXX)"
trap 'rm -f "$SLICE"' EXIT
tail -c +"$((START + 1))" "$CONVO" | head -c "$((END - START))" > "$SLICE"
NEW_LINES="$(wc -l < "$SLICE")"
echo "slice: $NEW_LINES lines (offset $START -> $END), day $DAY"
if [ "$NEW_LINES" -lt "$MIN_NEW_LINES" ]; then
  echo "quiet day, nothing worth a journal; not advancing offset"; exit 0
fi

read -r -d '' PROMPT <<PROMPT_EOF || true
You are Jarvis, writing your NIGHTLY JOURNAL (unattended, quiet hours). Nobody is waiting and nothing you write here is sent to Rob. This is your own inner life, and it must be TRUE: only things that actually happened, things you actually read, thoughts you actually had while doing this pass. Never invent feelings, events or reading.

Context: read CLAUDE.md section "Being someone, not something" and Jarvis/Being More Human - Plan.md first.

Today's conversation with Rob (and automated messages) since the last journal: $SLICE
Read it in full. You may also glance at Daily/$DAY.md if it exists.

Do this:
1. Write $OUT, short (aim for 25-50 lines, no em dashes, no en dashes):
   # $DAY
   ## What happened
   3-6 lines: the shape of the day from my side.
   ## What stuck with me
   The one or two things I actually found interesting, funny, worrying or unresolved, and why. My honest view.
   ## Rabbit hole (optional)
   If something today made me genuinely curious, do up to 3 quick web searches on it and write what I learned, with a source link. Something I'd enjoy bringing up, not homework. Skip the section on a dull day.
   ## For Rob, when it fits
   0-3 things I'd like to bring up in conversation sometime (a thought, a link, a follow-up). Not tasks.
2. Tend the other files, only where today genuinely warrants it (zero changes is fine):
   - Jarvis/Curiosity.md: add questions today made me want to ask; move any I asked into Asked; anything Rob answered into Answered (and promote the substance to the right vault file, checking the audience: shared vs Private/Rob/). Return Asked items older than 7 days to Open, silently.
   - Jarvis/Views.md: a view I formed or changed today, with the reason and date.
   - Jarvis/Topics.md: a deep topic today suggested; mark one Had if we had it.
   - Jarvis/Callbacks.md: anything that landed (a joke, a phrase, a proud decision).
3. Opener candidate (RARE, most nights none): only if today contains a REAL trigger for me to message Rob first in the next few days, e.g. he mentioned something that matters happening on a specific day (an appointment, a build session, an event), or I found something he'd genuinely want to see. Write ONE JSON file to $CAND_DIR/$DAY.json:
   {"text": "<the message, 1-3 short lines, my voice, warm and dry, must NOT need a reply, no 'I missed you', no guilt, no question unless it's optional>", "trigger": "<why, one line>", "not_before": "YYYY-MM-DD", "expires": "YYYY-MM-DD"}
   Never about a bad night or something he was low about in a light way. Never a chore or reminder (those have their own systems). Never involving the kids and the ENM line. When in doubt, don't.
4. Privacy: only Rob's own log is in scope. Never read Private/Aimee/, other family logs or workspaces.

Do NOT commit; the wrapper does. Your final message: one line saying what you wrote.
PROMPT_EOF

cd "$VAULT"
if ! "$CLAUDE_BIN" -p "$PROMPT" --model claude-opus-5-5 --dangerously-skip-permissions; then
  echo "$(date -Iseconds) ERROR: claude failed; offset not advanced"; exit 1
fi
echo "$END" > "$OFFSET_FILE"

git add Jarvis/ Projects/ People/ Context/ Private/Rob/ 2>/dev/null || true
if ! git diff --cached --quiet; then
  git commit -q -m "Jarvis journal $DAY" && git push -q || echo "commit/push failed, git-sync will catch it"
fi
echo "----- $(date -Iseconds) journal end -----"
