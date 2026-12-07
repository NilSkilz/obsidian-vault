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

## Proxmox host reboot pending (kernel update) (first raised 2026-11-29, still open 2026-12-05)
**Problem:** updates.sh has applied host kernel updates on 192.168.1.2; a reboot is needed to load them. Pending for a week now.
**Option:** Rob picks a quiet window and reboots the host. Everything (me, HAOS, all 17 LXCs) goes down for a few minutes.
**Risk:** the dead CMOS battery means the boot may stop at F1 until someone presses it (see host-F1 note), so this needs Rob physically at the console. Not doing it unattended.

## 2026-12-06 Proxmox host pending reboot (kernel update)
- Problem: heartbeat updates applied a kernel update on the host; it wants a reboot.
- Option: Rob picks a quiet time to reboot (takes every CT/VM and me offline for a few minutes). Not done unattended.
- Risk: low, but HAOS and everything else blips. Dead CMOS battery means a clean reboot should be fine, only a hard power cut needs F1.

## /data nearing 90% (heartbeat 2026-12-06)
- Problem: backup disk 89%, 228 dumps/206G. VM 130 (android-temp, stopped) is still in the nightly vzdump.
- Option: exclude VM 130 from the backup job and delete its old dumps.
- Risk: deleting dumps is irreversible; low value though, it's a temp VM.

## /data at 91% (2026-12-06 heartbeat)
- Problem: backup disk 91% full. 55G is `/data/memory/.scratch` (wake-word training data, gitignored).
- Option: after the Artoo v3 train finishes, delete `.scratch/negative_datasets`, `features`, `features_ha`, `uvcache` (~50G, all regenerable). Then move future training scratch to `~/scratch` or similar off the vault.
- Risk: deleting mid-train breaks it, so wait. Nothing else reclaimable cheaply (dumps already at retention).
