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

## Proxmox host reboot pending, kernel update (first raised 2026-11-29, still open 2026-12-11)
**Problem:** host kernel updates are applied but not loaded; `/var/run/reboot-required` is set. As of 11 Dec the host still runs 7.0.14-29 while -32 and -33 are installed, so it is now three kernel bumps behind (merged the duplicate 09 Dec entry into this one).
**Option:** Rob picks a quiet window with someone able to reach the console, then reboot. Everything, me included, is down for a few minutes.
**Risk:** the CMOS battery is dead. I have only seen it stop at F1 after a power cut, but I can't promise a soft reboot won't. Not doing it unattended.

## Plausible v3.2.1 -> v3.2.2 (2026-12-07)
**Problem:** docker-updates.sh flagged CT 111 as pinned one release behind.
**Option:** check the release notes for migrations, bump the tag in `/opt/plausible-ce/compose.yml`, then compose pull and up.
**Risk:** a migration could break analytics, so not doing it from a heartbeat.

## 2026-12-12: Proxmox host reboot pending (kernel update)
- Problem: heartbeat updates applied a host kernel update; reboot needed. Not done unattended.
- Option: Rob picks a quiet moment (reboot takes everything down, and dead CMOS battery means he must press F1, see host F1 note).
- Risk: I stay dark until F1 is pressed.
- Also: /data at 89% (206G, 228 dumps in /mnt/data1/backups/dump), close to the 90% line. Worth pruning old dumps.

## 2026-12-13 Proxmox host reboot pending
- Problem: kernel update applied, host wants a reboot.
- Option: Rob picks a quiet window and reboots; host CMOS battery is dead so may need F1 at boot (see reference_host_f1_power_cut).
- Risk: every guest, including me, goes down until it's back.

## 2026-12-15 Proxmox host reboot still pending
- Problem: another kernel update applied this morning; reboot still outstanding (same item as 12-13, now stacked).
- Option: Rob picks a quiet window; may need F1 at boot (dead CMOS battery).
- Risk: all guests incl. me down during reboot.

## 2026-12-16 Proxmox host reboot still pending
- Problem: another kernel update applied this morning; reboot outstanding (stacked on 12-13 and 12-15 items).
- Option: Rob picks a quiet window; may need F1 at boot (dead CMOS battery).
- Risk: all guests incl. me down during reboot.

## 2026-12-17: Proxmox host reboot pending after updates
- Problem: updates.sh upgraded the host (kernel) and flags a reboot needed.
- Option: Rob reboots at a quiet time; all CTs/VMs go down briefly, including me.
- Risk: Dead CMOS battery, so a bad boot may need F1 at the console. Not done unattended.

## 2026-12-18: Proxmox host reboot pending (kernel update)
- Problem: heartbeat updates applied a kernel update; host wants a reboot.
- Option: Rob reboots at a convenient time. Dead CMOS battery means he must press F1 at the console afterwards, and everything (incl. me, HA) is dark until then. Not worth doing while he is away from the house.
- Risk: low if deferred; running kernel stays old until then.

## 2026-12-20: Proxmox host wants a reboot after updates
- Problem: updates.sh upgraded the host (kernel/pve packages); reboot pending.
- Option: Rob picks a quiet moment to reboot 192.168.1.2 (all LXCs/HAOS go down a few minutes; check it comes back, CMOS battery dead so a hang at boot may need F1).
- Risk: brief household outage (HA, Plex, me). Not rebooting unattended.
