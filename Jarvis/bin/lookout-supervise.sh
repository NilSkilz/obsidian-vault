#!/bin/bash
# Keeps the Lookout HA collector running (no systemd user bus in this CT, so
# cron supervises it, same pattern as the bridge). Cron: @reboot + */5.
exec 9>/tmp/lookout-ha.lock
flock -n 9 || exit 0   # already running (the running daemon holds the lock)
cd /data/memory/Jarvis/bin
exec python3 lookout-ha.py >> /home/jarvis/.local/state/jarvis-lookout-ha.out 2>&1
