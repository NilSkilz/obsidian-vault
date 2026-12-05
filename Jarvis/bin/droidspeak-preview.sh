#!/usr/bin/env bash
# Serve the Droidspeak test bench (mini astromech voice) on the LAN.
# UI + WAV API: http://192.168.1.11:3090   Wyoming TTS: tcp://192.168.1.11:10290
# Cron: @reboot as jarvis. Safe to re-run; kills only the existing Droidspeak server first.
set -euo pipefail

cd /home/jarvis/projects/droidspeak
pkill -f "^node /home/jarvis/projects/droidspeak/server.js" 2>/dev/null || true
sleep 1
mkdir -p "$HOME/.local/state"
PORT=3090 WYOMING_PORT=10290 setsid node /home/jarvis/projects/droidspeak/server.js >>"$HOME/.local/state/droidspeak-preview.log" 2>&1 < /dev/null &
