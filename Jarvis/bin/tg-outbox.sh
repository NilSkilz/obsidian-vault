#!/usr/bin/env bash
# Telegram outbox: hold messages produced overnight and deliver them at a
# sensible hour, silently (no buzz). Used by quiet-jobs.sh: it sets
# JARVIS_OUTBOX_AT=<epoch> and each job's send_tg() calls `add` instead of
# sending. Rob 6 Dec 2026: "run them when I'm asleep and queue the messages".
#
#   tg-outbox.sh add <release-epoch> <topic-tag> <text>
#   tg-outbox.sh flush        cron, sends everything whose release time has passed
#   tg-outbox.sh list
set -uo pipefail
DIR="$HOME/.local/state/tg-outbox"
LOG="$HOME/.local/state/jarvis-tg-outbox.log"
mkdir -p "$DIR"

case "${1:-}" in
  add)
    at="$2"; tag="$3"; text="$4"
    f="$DIR/${at}-$(date +%s%N)__${tag}.msg"
    printf '%s' "$text" > "$f.tmp" && mv "$f.tmp" "$f"
    echo "$(date -Iseconds) queued $tag for $(date -d "@$at" '+%a %d %b %H:%M')" >> "$LOG"
    ;;
  flush)
    exec 9>"$DIR/.lock"; flock -n 9 || exit 0
    set -a; source "$HOME/.config/jarvis/telegram.env"; set +a
    now=$(date +%s)
    for f in $(ls "$DIR"/*.msg 2>/dev/null | sort); do
      b=$(basename "$f" .msg); at=${b%%-*}; tag=${b##*__}
      [ "$at" -le "$now" ] || continue
      text=$(cat "$f")
      if curl -sf --max-time 15 -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
          --data-urlencode "chat_id=${TELEGRAM_CHAT_ID}" \
          --data-urlencode "disable_notification=true" \
          --data-urlencode "text=${text:0:4000}" >/dev/null; then
        /data/memory/Jarvis/bin/tg-convo-log.sh "$tag" "${text:0:4000}" >/dev/null 2>&1 || true
        rm -f "$f"
        echo "$(date -Iseconds) sent $tag" >> "$LOG"
        sleep 1
      else
        echo "$(date -Iseconds) telegram send failed for $tag, will retry" >> "$LOG"
      fi
    done
    ;;
  list)
    for f in $(ls "$DIR"/*.msg 2>/dev/null | sort); do
      b=$(basename "$f" .msg); echo "$(date -d "@${b%%-*}" '+%a %d %b %H:%M')  ${b##*__}"
    done
    ;;
  *) echo "usage: tg-outbox.sh add <epoch> <tag> <text> | flush | list" >&2; exit 1 ;;
esac
