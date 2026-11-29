#!/usr/bin/env bash
# Nightly config snapshot: copies the live, otherwise-unversioned config that keeps the
# house running into a local git repo and commits whatever changed. Gives a history,
# a diff and a way back for things I edit in place. (Rob, 29 Nov 2026)
#
# Captures:
#   crontab/              my (jarvis) user crontab
#   homeassistant/        /config YAML + packages + UI helpers/dashboards (.storage)
#   proxmox/              /etc/pve guest + cluster configs, host cron, host scripts, units
#
# Repo: /home/jarvis/infra-config (local only, covered by the weekly vzdump of CT 110).
# Log:  ~/.local/state/jarvis-config-snapshot.log (watched by cron-health.sh)
# Restore: git -C /home/jarvis/infra-config log -p <path>, then copy the old version back
#          (crontab: `crontab file`; HA: scp to root@192.168.1.4:/config + reload;
#           Proxmox: scp to the host).
set -uo pipefail

REPO="/home/jarvis/infra-config"
LOG="/home/jarvis/.local/state/jarvis-config-snapshot.log"
BIN="/data/memory/Jarvis/bin"
exec >>"$LOG" 2>&1
echo "----- $(date -Iseconds) snapshot start -----"

mkdir -p "$REPO"
[ -d "$REPO/.git" ] || git -C "$REPO" init -q -b main
FAIL=""

# 1. Crontab
mkdir -p "$REPO/crontab"
crontab -l > "$REPO/crontab/jarvis.crontab" || FAIL="$FAIL crontab"

# 2. Home Assistant: the YAML (packages hold most automations/scripts, which the config
#    API can't see) plus the UI-managed helpers/dashboards from .storage. secrets.yaml,
#    the DB, logs and my old .bak-* copies are left out. Written to a temp dir and swapped
#    in only on success, so an HA outage never commits a mass deletion.
HATMP=$(mktemp -d)
if ssh -o BatchMode=yes -o ConnectTimeout=15 -i ~/.ssh/ha-root root@192.168.1.4 \
     'cd /config && tar -cf - --exclude="*.bak*" --exclude="secrets.yaml*" \
        $(ls *.yaml) packages blueprints themes \
        $(cd .storage && ls -d input_* lovelace* core.area_registry core.floor_registry \
          core.config person zone energy counter timer schedule 2>/dev/null | sed "s|^|.storage/|")' \
     | tar -C "$HATMP" -xf - && [ -f "$HATMP/configuration.yaml" ] && [ -d "$HATMP/packages" ]; then
  rm -rf "$REPO/homeassistant"; mv "$HATMP" "$REPO/homeassistant"
else
  FAIL="$FAIL homeassistant"; rm -rf "$HATMP"
fi

# 3. Proxmox host (tar over ssh, same swap-on-success rule)
PXTMP=$(mktemp -d)
if ssh -o BatchMode=yes -o ConnectTimeout=15 proxmox \
     'tar -C / -chf - --ignore-failed-read --exclude="*.bak*" etc/pve/lxc etc/pve/qemu-server etc/pve/storage.cfg \
        etc/pve/jobs.cfg etc/pve/datacenter.cfg etc/pve/user.cfg etc/cron.d etc/cron.weekly/pct-fstrim \
        usr/local/bin etc/network/interfaces etc/fstab \
        etc/systemd/system/nvidia-lxc-devices.service etc/systemd/system/snapcast-forward.service \
        2>/dev/null' | tar -C "$PXTMP" -xf - && [ -d "$PXTMP/etc/pve/lxc" ]; then
  rm -rf "$REPO/proxmox"; mv "$PXTMP" "$REPO/proxmox"
  ssh -o BatchMode=yes proxmox 'crontab -l 2>/dev/null' > "$REPO/proxmox/root.crontab" || true
else
  FAIL="$FAIL proxmox"; rm -rf "$PXTMP"
fi

# Commit
cd "$REPO"
git add -A
if git diff --cached --quiet; then
  echo "no changes"
else
  git -c user.name=Jarvis -c user.email=jarvis@localhost commit -qm "snapshot $(date '+%Y-%m-%d %H:%M')" \
    -m "$(git diff --cached --stat | tail -1)"
  echo "committed: $(git log -1 --format=%h) $(git log -1 --format=%b)"
fi

if [ -n "$FAIL" ]; then
  # cron-health greps for "No such file or directory"-style shapes; use a plain marker.
  echo "WARN: snapshot incomplete, failed:$FAIL"
  echo "----- $(date -Iseconds) snapshot end (partial) -----"
  exit 1
fi
echo "----- $(date -Iseconds) snapshot end -----"
