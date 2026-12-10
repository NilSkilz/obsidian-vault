#!/usr/bin/env bash
# Flip Jarvis's live Claude login between Rob's personal Pro and the Superdry Team seat.
# Usage: claude-account-mode.sh work|personal|status
# Slots live in ~/.claude/accounts/<name>/{credentials.json,oauthAccount.json}.
# Before flipping, the CURRENT live creds are saved back into their slot (tokens rotate on refresh).
set -euo pipefail
L=/home/jarvis/.claude; CJ=/home/jarvis/.claude.json; A=$L/accounts
mkdir -p "$A/work" "$A/personal"; chmod 700 "$A"
cur_slot() { case "$(jq -r '.oauthAccount.emailAddress // empty' "$CJ")" in *superdry*) echo work;; *) echo personal;; esac; }
save_live() { local s; s=$(cur_slot); cp -p "$L/.credentials.json" "$A/$s/credentials.json"; jq .oauthAccount "$CJ" > "$A/$s/oauthAccount.json"; }
case "${1:-status}" in
  status) echo "live: $(cur_slot)"; claude auth status | jq -c '{email,subscriptionType}'; exit 0;;
  work|personal) TARGET=$1;;
  *) echo "usage: $0 work|personal|status"; exit 1;;
esac
[ "$(cur_slot)" = "$TARGET" ] && { echo "already on $TARGET"; exit 0; }
[ -s "$A/$TARGET/credentials.json" ] || { echo "FAIL: no saved $TARGET creds"; exit 2; }
save_live
cp -p "$A/$TARGET/credentials.json" "$L/.credentials.json"
jq --slurpfile o "$A/$TARGET/oauthAccount.json" '.oauthAccount = $o[0]' "$CJ" > /tmp/cj.$$ && cat /tmp/cj.$$ > "$CJ" && rm /tmp/cj.$$
echo "switched to $TARGET"; claude auth status | jq -c '{email,subscriptionType}'
