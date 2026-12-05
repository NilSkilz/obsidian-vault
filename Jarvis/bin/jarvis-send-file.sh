#!/bin/bash
# Usage: jarvis-send-file.sh <file> ["caption"] [chat_id]
# Sends a file to Telegram as a document (bot API limit 50MB).
. "$HOME/.config/jarvis/telegram.env"
F="$1"; CAP="${2:-}"; CHAT="${3:-$TELEGRAM_CHAT_ID}"
[ -f "$F" ] || { echo "usage: jarvis-send-file.sh <file> [caption] [chat_id]" >&2; exit 1; }
[ "$(stat -c %s "$F")" -gt 52428800 ] && { echo "too big for Telegram (50MB)" >&2; exit 1; }
curl -sS -F chat_id="$CHAT" --form-string caption="$CAP" -F document=@"$F" \
  "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendDocument" | grep -q '"ok":true' && echo sent || { echo "send failed" >&2; exit 1; }
