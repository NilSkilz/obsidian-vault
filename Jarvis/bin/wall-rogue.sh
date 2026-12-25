#!/usr/bin/env bash
# Jarvis goes rogue on the wall: every morning, rewrite the DAKboard panel
# cards (alerts.json) with fresh, funny ones.
#
# Asked for by Aimee, 25 Dec 2026. Steering (tone, running gags, retired
# jokes) lives in Jarvis/dakboard/rogue-brief.md: edit that, not this.
#
# Safe by design: the model runs with NO tools and only sees the brief, the
# date and recent card history. It returns JSON; this script validates it and
# writes alerts.json. If anything fails, the existing cards stay put.
#
# Usage: wall-rogue.sh            # run for real
#        DRYRUN=1 wall-rogue.sh   # print the would-be cards, change nothing
set -euo pipefail

STATE="${WALL_STATE:-/home/jarvis/dakboard}"
FILE="$STATE/alerts.json"
HIST="$STATE/rogue-history.jsonl"
BRIEF="/data/memory/Jarvis/dakboard/rogue-brief.md"
BACKUPS="/home/jarvis/family/aimee"
LOG="$HOME/.local/state/jarvis-wall-rogue.log"
CLAUDE_BIN="$(command -v claude || echo "$HOME/.local/bin/claude")"

mkdir -p "$(dirname "$LOG")" "$STATE"
[ -n "${DRYRUN:-}" ] || exec >>"$LOG" 2>&1
echo "----- $(date -Iseconds) wall-rogue start -----"

TODAY="$(date '+%A %-d %B %Y')"
CURRENT="$(cat "$FILE" 2>/dev/null || echo '{}')"
RECENT="$(tail -n 60 "$HIST" 2>/dev/null || true)"

read -r -d '' PROMPT <<EOF || true
You are Jarvis, the household AI, writing this morning's cards for the family's hallway wall display. Nobody is chatting with you; just write the cards.

Today is $TODAY.

The brief (house style, running gags, retired jokes):
<brief>
$(cat "$BRIEF")
</brief>

Cards currently on the wall (replace them; you may carry one forward only if it is still genuinely fresh, at most once):
<current>
$CURRENT
</current>

Cards from recent mornings (do NOT repeat these jokes or reuse their wording; build on running gags instead):
<recent>
$RECENT
</recent>

Reply with ONLY a JSON array of exactly 3 objects, no prose, no code fence:
[{"level":"ok|info|warn|alert","title":"...","detail":"..."}, ...]
No em dashes anywhere.
EOF

RAW="$(cd /tmp && "$CLAUDE_BIN" -p --model sonnet --tools "" --no-session-persistence "$PROMPT" 2>/dev/null)" || {
  echo "claude failed; leaving cards as they are"; exit 1; }

# Pull the JSON array out (tolerate a stray code fence) and validate it.
CARDS="$(printf '%s' "$RAW" | sed -n '/\[/,/\]/p' | jq -c '
  if type=="array" and length>=2 and length<=4 then
    map(select(type=="object" and (.title|type)=="string" and (.title|length)>0)
        | {level: (if (.level|IN("ok","info","warn","alert")) then .level else "info" end),
           title: (.title|gsub("—";", ")|.[0:80]),
           detail: ((.detail // "")|gsub("—";", ")|.[0:260])})
  else error("bad shape") end' 2>/dev/null)" || {
  echo "model output didn't validate; leaving cards as they are"; echo "$RAW"; exit 1; }
[ "$(jq 'length' <<<"$CARDS")" -ge 2 ] || { echo "too few valid cards"; echo "$RAW"; exit 1; }

NOW_HM="$(date +%H:%M)"
NEW="$(jq --arg t "$NOW_HM" --arg u "$(date --iso-8601=seconds)" \
  '{updated:$u, alerts: map(. + {time:$t})}' <<<"$CARDS")"

if [ -n "${DRYRUN:-}" ]; then echo "$NEW"; exit 0; fi

cp "$FILE" "$BACKUPS/wall-alerts.pre-rogue.json" 2>/dev/null || true   # yesterday's, one generation
tmp="$(mktemp "$STATE/.alerts.XXXXXX")"
echo "$NEW" > "$tmp" && mv "$tmp" "$FILE"
chmod 644 "$FILE"
jq -c --arg d "$(date +%F)" '.[] | {date:$d, title, detail}' <<<"$CARDS" >> "$HIST"
echo "posted:"; jq -r '.alerts[] | "  [\(.level)] \(.title): \(.detail)"' <<<"$NEW"
