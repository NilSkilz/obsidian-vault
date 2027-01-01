#!/usr/bin/env bash
# Serve Jetty (33.7 key-clamp rig sandbox, static Vite build) on :3110.
# Public at https://jetty.cracky.co.uk via NPM (host on .14) -> 192.168.1.11:3110.
# Rebuild with `npm run build` in ~/projects/jetty; this just serves dist/.
# Cron: @reboot as jarvis. Safe to re-run; kills any existing server first.
set -euo pipefail
pkill -f "^python3 -m http\.server 3110"  2>/dev/null || true
sleep 1
setsid python3 -m http.server 3110 --directory /home/jarvis/projects/jetty/dist >>"$HOME/.local/state/jetty-preview.log" 2>&1 < /dev/null &
