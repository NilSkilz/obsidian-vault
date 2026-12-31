#!/bin/bash
# Lookout 15-minute pass (phase 1, silent): detect deviations, write the digest files. No model calls, no messages.
# Cron: */15 * * * *   (nightly baseline: 10 4 * * * lookout-run.sh baseline)
cd /data/memory/Jarvis/bin || exit 1
LOG=/home/jarvis/.local/state/jarvis-lookout.log
{
  if [ "${1:-}" = "baseline" ]; then
    python3 lookout-baseline.py
  else
    python3 lookout-detect.py && python3 lookout-digest.py
  fi
} >> "$LOG" 2>&1
# keep the log bounded
[ "$(stat -c %s "$LOG")" -gt 1000000 ] && tail -n 2000 "$LOG" > "$LOG.tmp" && mv "$LOG.tmp" "$LOG"
exit 0
