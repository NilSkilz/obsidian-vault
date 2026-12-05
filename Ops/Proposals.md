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

## 2026-11-29: Proxmox host kernel update pending reboot (still open 2026-12-01)
- Problem: updates.sh upgraded the host kernel; reboot needed to load it.
- Option: Rob picks a quiet moment to reboot; whole stack (incl. me) goes down a few minutes.
- Risk: dead CMOS battery means the host may stop at F1 until someone presses it (see reference_host_f1_power_cut). Needs Rob physically present.

## 2026-12-03: Proxmox host needs a reboot (kernel update)
- Problem: heartbeat updates applied a kernel update; host has a pending reboot.
- Option: Rob picks a quiet moment to reboot. Remember the dead CMOS battery means F1 at the console on boot, and it takes every LXC (me included) and HAOS down meanwhile.
- Risk: low if attended, long outage if not. Not rebooted by me.

## 2026-12-05: Proxmox host reboot pending (kernel update)
- Problem: updates.sh applied a kernel update on the host (192.168.1.2); a reboot is needed to load it.
- Option: Rob picks a quiet window and reboots. Everything (me, HAOS, all LXCs) goes down briefly.
- Risk: dead CMOS battery means a reboot that hits the BIOS may need F1 at the console (see host-F1 note). Not doing it unattended.
