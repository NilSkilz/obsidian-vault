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

## 2026-11-29: Proxmox host reboot pending (kernel update)
- Problem: updates.sh upgraded the host kernel; reboot needed to load it.
- Option: Rob picks a quiet window and reboots; everything is down ~5 min and the dead CMOS battery may need F1 at the console.
- Risk: whole house stack (HA, me) goes dark until booted. Not urgent.
