#!/usr/bin/env bash
# Serve Locker (laser drawer-cube generator, static Vite build) on :3100.
# Public at https://locker.cracky.co.uk via NPM (host on .14) -> 192.168.1.11:3100.
# Rebuild with `npm run build` in ~/projects/locker; this just serves dist/.
# Cron: @reboot as jarvis. Safe to re-run; kills any existing server first.
set -euo pipefail
pkill -f "^python3 -m http\.server 3100"  2>/dev/null || true
sleep 1
setsid python3 -m http.server 3100 --directory /home/jarvis/projects/locker/dist >>"$HOME/.local/state/locker-preview.log" 2>&1 < /dev/null &
