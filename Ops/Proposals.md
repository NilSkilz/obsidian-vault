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

## Backup disk (/data) at 90% (first raised 2026-12-07)
**Update 11 Dec:** `features`/`features_ha`/`uvcache` are gone; `.scratch` is now 31G (25G of it `negative_datasets`), /data at 87%. Remaining ask is just `negative_datasets`.
**Problem:** 43G free on 8 Dec (92% before an early container trim). Weekly backup sets are about 52G, four kept. `/data/memory/.scratch` is 55G of wake-word training data. The "Hey Artoo" v3 train finished 6 Dec 16:49, so nothing is using it now.
**Option:** delete `.scratch/negative_datasets`, `features`, `features_ha` and `uvcache` (about 50G), and put future training scratch outside the vault.
**Risk:** irreversible, and another retrain would mean downloading and regenerating it all. Needs Rob's OK. (Excluding VM 130 from backups, suggested earlier, would save only a few MB, so I've dropped it.)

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
