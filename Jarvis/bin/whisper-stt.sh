#!/bin/bash
# Wyoming faster-whisper STT for HA Assist (tcp 10300). HA's own Whisper app can't run: the HA VM's CPU type lacks x86-64-v2.
pgrep -f "wyoming-faster-whisper --uri tcp://0.0.0.0:10300" >/dev/null && exit 0
cd ~/.local/share/whisper
setsid nohup ~/.venvs/whisper/bin/wyoming-faster-whisper --uri tcp://0.0.0.0:10300 \
  --model small-int8 --data-dir ~/.local/share/whisper --language en --beam-size 1 --cpu-threads 4 \
  >> ~/.local/state/whisper/server.log 2>&1 < /dev/null &
