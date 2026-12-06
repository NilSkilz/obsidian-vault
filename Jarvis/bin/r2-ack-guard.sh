#!/usr/bin/env bash
# Keep the dome talking R2 for EVERY reply, including same-room commands.
#
# HA 2026.12: when every device a voice command touched is in the satellite's area,
# the pipeline skips TTS and plays assist_pipeline/acknowledge.mp3 (a stock Alexa-ish
# ding) instead. No setting exists for it. Two layers, both re-applied after HA updates:
#   1. PATCH (primary, since 6 Dec 2026 15:30): default_pipeline.py's
#      `if all_targets_in_satellite_area:` becomes `if False and all_targets_in_satellite_area:`
#      so TTS always runs and the dome's Wyoming voice ("dome": ack chirp + mood phrase)
#      answers every command.
#   2. FALLBACK: acknowledge.mp3 overwritten with an R2 chirp (/config/r2_ack.mp3, from
#      droidspeak assets/r2-ack.wav; stock backup /config/acknowledge.orig.mp3), in case
#      the patch line ever stops matching after an HA update.
# GOTCHA: HA converts the ack sound once and caches it IN MEMORY until core restarts,
# so a file swap alone does nothing until a restart. Hence: if anything had to be
# re-applied, this script restarts HA core.
# Run from voice-keepalive.sh (hourly at most). Undo: copy acknowledge.orig.mp3 back,
# drop the "False and " from default_pipeline.py, restart core.
set -uo pipefail
C=/usr/src/homeassistant/homeassistant/components/assist_pipeline
ACK=$C/acknowledge.mp3
PIPE=$C/default_pipeline.py
inner="rc=0
test -f /config/r2_ack.mp3 || exit 3
cmp -s /config/r2_ack.mp3 $ACK || { cp -n $ACK /config/acknowledge.orig.mp3; cp /config/r2_ack.mp3 $ACK && rc=10; }
if ! grep -q 'if False and all_targets_in_satellite_area:' $PIPE; then
  if grep -q '^ *if all_targets_in_satellite_area:' $PIPE; then
    sed -i 's/^\( *\)if all_targets_in_satellite_area:/\1if False and all_targets_in_satellite_area:/' $PIPE && rc=10
  else exit 4; fi
fi
exit \$rc"
out=$(ssh -o ConnectTimeout=10 proxmox "qm guest exec 101 --timeout 30 -- docker exec homeassistant sh -c $(printf '%q' "$inner")" 2>&1)
code=$(printf '%s' "$out" | python3 -c 'import json,sys
try: print(json.load(sys.stdin).get("exitcode",99))
except Exception: print(99)')
case "$code" in
  0) ;;
  10) echo "$(date -Is) r2-ack: stock ack/TTS-skip was back (HA update?), re-applied; restarting HA core"
      ssh -o ConnectTimeout=10 proxmox "qm guest exec 101 --timeout 60 -- docker restart homeassistant" >/dev/null 2>&1 ;;
  4) echo "$(date -Is) r2-ack: default_pipeline.py no longer has the all_targets_in_satellite_area line; patch needs redoing (R2 chirp file still guarded)" ;;
  *) echo "$(date -Is) r2-ack: check failed (exit $code): ${out:0:200}" ;;
esac
exit 0
