# R2-D2 Build (life-size, 3D printed)

Dormant project. Rob backed **Michael Baddeley (Mr Baddeley)** on Patreon for his printable full-size R2-D2 / astromech files. Stalled on the electronics: hobby servos for the dome/body hatches never worked reliably.

## Where the files are (checked 2026-12-02)
- **Patreon pledge:** 23 Jun 2021, made from the **rob@cracky.co.uk** Patreon account (welcome email forwarded to iCloud: "Here's your confirmation for Michael Baddeley"). Files were in Mike's OneDrive "Patreon Share" (main archive / Early bird / Exclusive). The 2021 share link now returns 403 (dead).
- **Patreon account trouble:** the rob_stokes@me.com Patreon account was suspended June 2021 ("suspicious activity", ticket #1241977, Trust & Safety asked for ID/payment verification 27 Jun 2021). Outcome unknown.
- **Not on the 12TB Elements media drive** (/mnt/media), no STLs anywhere on it. Not on data1/data2.
- **Google Drive:** only a shared "Mr. Baddeleys R2-D2 print list" sheet (owned by ben.riess, shared 11 Jun 2022). No STLs.
- Not checked: Rob's Mac / any local SD cards / slicer folders, and the rob@cracky.co.uk IONOS mailbox. That mailbox does NOT auto-forward anywhere (checked 2 Dec 2026): the Patreon welcome only reached iCloud because Rob forwarded it by hand. Any later Patreon mail (download links, post notifications) would be sitting in IONOS webmail.

## Getting the files back
Log into Patreon as rob@cracky.co.uk; current Patreon Share links live in Mike's pinned posts. Needs an active pledge to see them.

## Servo lessons (for when it restarts)
Cheap SG90-class servos are the usual failure: plastic gears, weak torque, jitter. Fixes in order: separate 5-6V supply (UBEC) with common ground, not the Arduino's 5V; PCA9685 driver board; metal-gear MG90S or better; free-move each hatch by hand first, binding kills servos.
