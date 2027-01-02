# Proposals

Things I've spotted that are worth doing but shouldn't do unilaterally (new
automations, deleting stuff, anything touching external systems, anything
irreversible or uncertain). Written here instead of just acting. Rob reviews,
approves or rejects, then I build it. Once actioned, delete the entry — this
file is a queue, not a log.

Format per entry:

```
## <short title> (YYYY-MM-DD)
**Problem:** what's wrong or missing
**Option:** what I'd do about it
**Risk:** what could go wrong / why I didn't just do it
```

## Proxmox host reboot pending, kernel update (first raised 2026-11-29, still open 2027-01-02)
**Problem:** host kernel/pve updates are applied but not loaded; `/var/run/reboot-required` is set. On 11 Dec it was already three kernel bumps behind, and the daily updates have stacked more on top every few days since (12, 13, 15, 16, 17, 18, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31 Dec, 1 Jan, 2 Jan). The heartbeat had been filing a new copy of this entry each time; merged them all here on 20 Dec.
**Option:** Rob picks a quiet window with someone able to reach the console, then reboot. Everything, me included, HA and Plex, is down for a few minutes. Not worth doing while he's away from the house.
**Risk:** the CMOS battery is dead, so a hang at boot may need F1 at the console (see the host F1 note). Not doing it unattended.
**Related:** /data is 84% on 25 Dec (82% on 21 Dec). It was at 89% on 12 Dec (206G, 228 dumps in /mnt/data1/backups/dump). The Night Shift miner has proposed a read-only DR runbook + /data prune-candidates audit (Trello "Proposed").

## Plausible v3.2.1 -> v3.2.2 (2026-12-07)
**Problem:** docker-updates.sh flagged CT 111 as pinned one release behind.
**Option:** check the release notes for migrations, bump the tag in `/opt/plausible-ce/compose.yml`, then compose pull and up.
**Risk:** a migration could break analytics, so not doing it from a heartbeat.
