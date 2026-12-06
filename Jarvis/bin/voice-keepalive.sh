#!/usr/bin/env bash
# Restart the HA voice backends on CT 110 if their Wyoming port has gone away.
# droidspeak TTS (tcp 10290, voice r2) + faster-whisper STT (tcp 10300). Cron */5.
listening() { ss -ltn "sport = :$1" | grep -q LISTEN; }
listening 10290 || { echo "$(date -Is) droidspeak down, restarting"; /data/memory/Jarvis/bin/droidspeak-preview.sh; }
listening 10300 || { echo "$(date -Is) whisper down, restarting"; /data/memory/Jarvis/bin/whisper-stt.sh; }
# Hourly: make sure HA's same-room acknowledge chime is still the R2 chirp (core updates revert it).
st="$HOME/.local/state/r2-ack-guard.stamp"
if [ -z "$(find "$st" -mmin -60 2>/dev/null)" ]; then touch "$st"; /data/memory/Jarvis/bin/r2-ack-guard.sh; fi
touch "$HOME/.local/state/voice-keepalive.log"  # mtime = liveness for cron-health
exit 0
