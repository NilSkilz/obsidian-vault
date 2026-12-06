#!/usr/bin/env bash
# Finish the move of Jarvis from the Superdry Team seat to Rob's personal plan (Dec 2026).
# Usage: claude-account-swap.sh <code-from-browser>
# 1. pastes the code into the pending login in tmux session "claude-login" (CLAUDE_CONFIG_DIR=~/.claude-personal)
# 2. verifies the new login, refuses if it's still a superdry.com account
# 3. backs up the live creds + oauthAccount, swaps the personal ones in
set -euo pipefail
CODE="${1:?need the code}"
P=/home/jarvis/.claude-personal; L=/home/jarvis/.claude; TS=$(date +%Y%m%d-%H%M)
if [ ! -s "$P/.credentials.json" ]; then
  tmux send-keys -t claude-login -l "$CODE"; tmux send-keys -t claude-login Enter
  for i in $(seq 1 30); do [ -s "$P/.credentials.json" ] && break; sleep 1; done
fi
tmux capture-pane -p -J -t claude-login | tail -5
[ -s "$P/.credentials.json" ] || { echo "FAIL: no personal credentials written"; exit 1; }
ST=$(CLAUDE_CONFIG_DIR=$P claude auth status)
echo "$ST"
EMAIL=$(echo "$ST" | jq -r .email)
case "$EMAIL" in *superdry*) echo "FAIL: that's the work account again"; exit 2;; esac
mkdir -p "$L/backups"
cp -p "$L/.credentials.json" "$L/backups/credentials-superdry-$TS.json"
cp -p /home/jarvis/.claude.json "$L/backups/claude.json-superdry-$TS"
cp -p "$P/.credentials.json" "$L/.credentials.json"
PJ=$(ls "$P"/.claude.json /home/jarvis/.claude-personal.json 2>/dev/null | head -1 || true)
if [ -n "$PJ" ] && jq -e .oauthAccount "$PJ" >/dev/null 2>&1; then
  jq --slurpfile p "$PJ" '.oauthAccount = $p[0].oauthAccount' /home/jarvis/.claude.json > /tmp/cj.$$ && cat /tmp/cj.$$ > /home/jarvis/.claude.json && rm /tmp/cj.$$
fi
echo "--- live status now:"; claude auth status
echo "OK swapped. Superdry backup: $L/backups/credentials-superdry-$TS.json"
