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
