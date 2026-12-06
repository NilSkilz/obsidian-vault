#!/usr/bin/env bash
# Keep HA's "same room" acknowledge chime swapped for an R2 chirp.
# HA plays assist_pipeline/acknowledge.mp3 (a stock Alexa-ish ding) instead of TTS when every
# device a voice command touched is in the satellite's area, so the dome never beeps like R2
# for "turn on the lights". There is no setting for it in 2026.12, so we overwrite the file
# inside the homeassistant container. A core update restores the stock file; this re-applies it.
# Source chirp: /config/r2_ack.mp3 (from droidspeak assets/r2-ack.wav). Stock backup: /config/acknowledge.orig.mp3.
# Run from voice-keepalive.sh (hourly at most). Undo: copy acknowledge.orig.mp3 back over it.
set -uo pipefail
ACK=/usr/src/homeassistant/homeassistant/components/assist_pipeline/acknowledge.mp3
out=$(ssh -o ConnectTimeout=10 proxmox "qm guest exec 101 --timeout 30 -- docker exec homeassistant sh -c 'test -f /config/r2_ack.mp3 || exit 3; cmp -s /config/r2_ack.mp3 $ACK && exit 0; cp -n $ACK /config/acknowledge.orig.mp3; cp /config/r2_ack.mp3 $ACK && exit 10'" 2>&1)
code=$(printf '%s' "$out" | python3 -c 'import json,sys
try: print(json.load(sys.stdin).get("exitcode",99))
except Exception: print(99)')
case "$code" in
  0) ;;
  10) echo "$(date -Is) r2-ack: stock chime was back (HA update?), re-applied R2 chirp" ;;
  *) echo "$(date -Is) r2-ack: check failed (exit $code): ${out:0:200}" ;;
esac
exit 0
