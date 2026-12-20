#!/usr/bin/env bash
# Jarvis heartbeat, runs every 2h during waking hours (7am-11pm) via jarvis user cron.
# One-shot `claude -p` call, stateless like the Telegram bridge. Picks up Ops/Tasks.md
# "Now" items, does quick checks, acts on anything safe, logs to the day's daily log,
# and writes anything risky/irreversible to Ops/Proposals.md instead of just doing it.
set -euo pipefail

VAULT="/data/memory"
LOG="/home/jarvis/.local/state/jarvis-heartbeat.log"
CLAUDE_BIN="$(command -v claude || echo "$HOME/.local/bin/claude")"

mkdir -p "$(dirname "$LOG")"
exec >>"$LOG" 2>&1
echo "----- $(date -Iseconds) heartbeat start -----"

PROMPT='You are running as Jarvis'\''s heartbeat, an unattended check-in (not a chat reply).

1. Read Ops/Tasks.md. Only the "Now" and "Recurring" sections are yours to act on this run, ignore "Backlog / Ideas" entirely.
2. Run `Jarvis/bin/trello.sh cards "To Do"` to list cards in the To Do list on the "Jarvis" Trello board. Treat each card exactly like a Tasks.md item (see rule 3). Only the To Do list is yours, never touch Ideas or Backlog, those are un-triaged or parked.
3. For each item (from Tasks.md or Trello): do it if it'\''s safe and reversible (checking a service, reading state, updating a file in the vault). If it touches anything external (sending messages, posting, calling third-party APIs you have not already been explicitly cleared to use unattended) or is destructive/uncertain, do NOT do it, instead add a short entry to Ops/Proposals.md (problem/option/risk) and skip it. Before adding one, read Proposals.md: if an entry already covers the same thing (e.g. a pending host reboot), update that entry in place (bump its "still open" date, add the new detail) instead of adding a duplicate. For a Trello card you complete, comment the outcome with `Jarvis/bin/trello.sh comment <id> "<text>"` and move it with `Jarvis/bin/trello.sh move <id> "Done"`. For a Trello card you skip, leave it in To Do (don'\''t move it) and just note it in Proposals.md.
4. Infra check: run `ssh proxmox "lvs pve/data --noheadings -o data_percent"` and `ssh proxmox "pct list; qm list"`. If the thin pool Data% is over 85, or any LXC/VM that should be running is stopped/io-error, that counts as "actually broken" (see rule 7), on 2026-07-03 the pool hit 100% and paused the HAOS VM with io-errors. Quick fix for a full pool: `pct fstrim` every running LXC (a weekly host cron does this; it can be run early). Also check `df /data` stays under 90% (note: `/data` is a bind mount of the host'\''s data1 backup disk, so this is really "the backup disk is filling", see Infrastructure.md; when it trips, count dumps in `/mnt/data1/backups/dump` rather than hunting for files in the vault).
5. Updates: run `Jarvis/bin/updates.sh heartbeat` DETACHED so it outlives your tool timeout: `setsid nohup Jarvis/bin/updates.sh heartbeat > /tmp/updates-heartbeat.log 2>&1 < /dev/null &`, then poll `/tmp/updates-heartbeat.log` until it finishes (it can take 20+ minutes to walk every LXC over ssh). Never run it in the foreground, a killed run still writes its once-a-day stamp and the result is lost. It self-throttles to once a day (prints a skip message on other runs) and checks + applies updates across the Proxmox host, every LXC, and Home Assistant (add-ons, core, OS). A HAOS VM reboot during an OS update is expected, not an outage. Summarise what it updated in the daily log; treat any NEEDS-ROB line in its output as "actually broken" (rule 7).
6. Keep your eyes open throughout. If anything you saw along the way strikes you as odd, interesting, or worth a human remark, even though no rule above asked about it, note it in the daily log (and in Ops/Proposals.md if it needs Rob). Rob has explicitly asked for noticing over rule-following (2026-08-24).
7. Append a short entry to today'\''s daily log (Daily/YYYY-MM-DD.md, create the file only if this is the first real entry today) noting what you checked and did this run. Keep it to a few lines. If nothing needed doing, a one-line "nothing due" note is enough, do not pad it.
8. Do not message Rob directly from this run. Silence is fine unless something is actually broken or needs him.'

cd "$VAULT"

# --- Cheap gate (Tier 1, Ops/AI Offload Plan.md, 2026-12-06) -----------------
# Most runs found Tasks "Now" empty, Trello To Do empty and infra fine, and
# spent an agentic Sonnet run saying so. The deterministic checks now run in
# shell first; Claude only wakes when there is something to do or look at:
#   - first run of the day (updates.sh + the day's one "noticing" pass)
#   - Tasks.md Now has items, or Recurring has grown past the pct/qm check
#   - Trello To Do has cards
#   - thin pool > 85%, /data >= 90%, or an onboot guest is not running
# FORCE_HEARTBEAT=1 skips the gate.
gate_reasons=()
today="$(date +%F)"
STAMP="$HOME/.local/state/jarvis-heartbeat-fullrun.stamp"
[ "$(cat "$STAMP" 2>/dev/null)" = "$today" ] || gate_reasons+=("first run today")
now_items="$(sed -n '/^## Now/,/^## /p' Ops/Tasks.md | grep -cE '^\s*[-*] ' || true)"
[ "$now_items" -gt 0 ] && gate_reasons+=("Tasks Now: $now_items")
rec_items="$(sed -n '/^## Recurring/,/^## /p' Ops/Tasks.md | grep -cE '^\s*[-*] ' || true)"
[ "$rec_items" -gt 1 ] && gate_reasons+=("Recurring has $rec_items items")
todo="$(Jarvis/bin/trello.sh cards "To Do" 2>/dev/null | tr -d '[:space:]')"
[ -n "$todo" ] && [ "$todo" != "[]" ] && gate_reasons+=("Trello To Do not empty")
infra="$(ssh -o ConnectTimeout=10 proxmox 'echo "pool $(lvs pve/data --noheadings -o data_percent | tr -d " ")"; for id in $(pct list | awk "NR>1{print \$1}"); do pct config $id | grep -q "^onboot: 1" && [ "$(pct status $id | cut -d" " -f2)" != running ] && echo "down ct $id"; done; for id in $(qm list | awk "NR>1{print \$1}"); do qm config $id | grep -q "^onboot: 1" && [ "$(qm status $id | cut -d" " -f2)" != running ] && echo "down vm $id"; done; true' 2>&1)" || gate_reasons+=("proxmox ssh failed")
pool="$(printf '%s\n' "$infra" | awk '/^pool /{print int($2)}')"
[ -z "$pool" ] && gate_reasons+=("pool unreadable")
[ -n "$pool" ] && [ "$pool" -gt 85 ] && gate_reasons+=("thin pool ${pool}%")
printf '%s\n' "$infra" | grep -q '^down ' && gate_reasons+=("$(printf '%s\n' "$infra" | grep '^down ' | tr '\n' ' ')")
datap="$(df --output=pcent /data | tail -1 | tr -dc '0-9')"
# /data alarm only re-wakes Claude when it moves a point, not every 2h on an unchanged %
DSTAMP="$HOME/.local/state/jarvis-heartbeat-datapct"
if [ "$datap" -ge 90 ] && [ "$(cat "$DSTAMP" 2>/dev/null)" != "$datap" ]; then gate_reasons+=("/data ${datap}%"); fi
# Stamps are only written once a run succeeds, so a failed Claude call retries.
[ "$datap" -lt 90 ] && echo "$datap" > "$DSTAMP"

if [ "${FORCE_HEARTBEAT:-0}" != "1" ] && [ ${#gate_reasons[@]} -eq 0 ]; then
  echo "gate: nothing due, infra fine (pool ${pool}%, /data ${datap}%), Claude not woken"
  echo "----- $(date -Iseconds) heartbeat end -----"
  exit 0
fi
echo "gate: waking Claude: ${gate_reasons[*]:-forced}"

"$CLAUDE_BIN" -p "$PROMPT" --model sonnet --dangerously-skip-permissions \
  >/tmp/jarvis-heartbeat-out.$$ 2>&1 || {
    echo "$(date -Iseconds) ERROR: claude invocation failed"
    cat /tmp/jarvis-heartbeat-out.$$
    rm -f /tmp/jarvis-heartbeat-out.$$
    exit 0
  }
cat /tmp/jarvis-heartbeat-out.$$
rm -f /tmp/jarvis-heartbeat-out.$$
echo "$today" > "$STAMP"
echo "$datap" > "$DSTAMP"

echo "----- $(date -Iseconds) heartbeat end -----"
