# R2-D2 Build (life-size, 3D printed)

**Status (2 Dec 2026): parked until after Christmas** (or after the Lego Falcon rebuild). Dome is mostly printed and stored in the loft. See [[3D Print Queue]].

Dormant project. Rob backed **Michael Baddeley (Mr Baddeley)** on Patreon for his printable full-size R2-D2 / astromech files. Stalled on the electronics: hobby servos for the dome/body hatches never worked reliably.

## Where the files are (checked 2026-12-02)
- **Patreon pledge:** 23 Jun 2021, made from the **rob@cracky.co.uk** Patreon account (welcome email forwarded to iCloud: "Here's your confirmation for Michael Baddeley"). Files were in Mike's OneDrive "Patreon Share" (main archive / Early bird / Exclusive). The 2021 share link now returns 403 (dead).
- **Patreon account trouble:** the rob_stokes@me.com Patreon account was suspended June 2021 ("suspicious activity", ticket #1241977, Trust & Safety asked for ID/payment verification 27 Jun 2021). Outcome unknown.
- **5 Dec 2026:** Rob couldn't get the login code for the rob@cracky account (IONOS mailbox, nothing arrived). Suggested a fresh account on `rob_stokes+patreon@me.com` (iCloud plus-address, lands in me.com so Jarvis can read codes; plain me.com is tied to the suspended 2021 account).
- **Not on the 12TB Elements media drive** (/mnt/media), no STLs anywhere on it. Not on data1/data2.
- **Google Drive:** only a shared "Mr. Baddeleys R2-D2 print list" sheet (owned by ben.riess, shared 11 Jun 2022). No STLs.
- Not checked: Rob's Mac / any local SD cards / slicer folders, and the rob@cracky.co.uk IONOS mailbox. That mailbox does NOT auto-forward anywhere (checked 2 Dec 2026): the Patreon welcome only reached iCloud because Rob forwarded it by hand. Any later Patreon mail (download links, post notifications) would be sitting in IONOS webmail.

## Update 2 Dec 2026
Rob has found the STLs again (on his Mac, zipped as r2d2.zip). Instructions are the missing bit.

## Instructions (there's no official manual)
Baddeley never shipped a PDF build guide; the build knowledge is community-held:
- **Ben's FAQ for Mr Baddeley's Printed R2-D2** (v1.3, Jan 2020), by Ben Riess, the same person who shared the "print list" sheet in Rob's Google Drive. Print settings, part list, electronics. Mirror: https://www.scribd.com/document/819991855/Bens-F-a-Q-for-Mr-Baddeleys-Printed-R2-D2-v1-3-01-2020
- **Resource list Google Doc:** https://docs.google.com/document/d/1sEdePmSvd3TvrXh05-UN_JkLYgAaKN2NpQoJO4XIPhA
- **AstroBuilders:** step-by-step video tutorials built on Baddeley's plans (free tier + paid tier with dome wiring diagrams): https://astrobuilders.my.canva.site/
- **MrBaddeley Printed Droid** Facebook group, astromech.net (R2 Builders Club) forum and wiki.
- **Printables add-ons:** data panel servo replacement kit (https://www.printables.com/model/582762), V2 tool lifter.

## Files back (5 Dec 2026)
Rob re-subscribed on Patreon (new account, see above) and got both shares:
- **Main Patreon share (Google Drive, public link):** https://drive.google.com/drive/folders/1HFJKr2-LeiB3dOgAp78-E1I68r-ZAub1 . Main Archive / EarlyBird / Exclusives / START HERE / Printer Profiles etc. **Current R2 = `EarlyBird/MK4 Astromech`** (427 files; body, MK4.1 dome, legs, centre ankle/foot, outer feet + drives, Jerrod Hofferth mods). `Main Archive/Astromech/Print Files` holds MKIII and v2, both labelled "Legacy, use MK4". `Main Archive/Astromech/Instructions` = MKIII/v2 PDF guides + Ben's FAQ + electronics BOQ + Padawan/Maestro control board.
- **$5 "Dedicated share" (OneDrive):** baby astromechs, BR-2U, EggBot, KITT, Mousedroid, speeders etc, plus Fusion f3d + STEP source for everything (incl. "Mini & Micro", useful for the mini astromech idea). 943 files, 9.4GB. Readable anonymously via the OneDrive "badger" token API (see Technical Lessons).
- **Downloaded to `/home/jarvis/r2d2/`:** `Instructions/` (MKIII+v2 guides) and `MK4 docs/` (every MK4 PDF/txt). STLs NOT mirrored (Rob has r2d2.zip on his Mac, probably the 2021 v2/MKIII set, so likely legacy now).
- Sent to Rob on Telegram: "R2 MK4 core build guides.zip" and "R2 MKIII + v2 build guides.zip".
- Parts overview sheet (Tiffany Bell-Horwath): https://docs.google.com/spreadsheets/d/1Q31WSJ8cIGnfoEhcMxKOSwyjHLp2DKnG8eaIaG6LK7M
- MK4 flythrough video: https://youtu.be/UN1oApwIy_c

## Getting the files back
Log into Patreon as rob@cracky.co.uk; current Patreon Share links live in Mike's pinned posts. Needs an active pledge to see them.

## Servo lessons (for when it restarts)
Cheap SG90-class servos are the usual failure: plastic gears, weak torque, jitter. Fixes in order: separate 5-6V supply (UBEC) with common ground, not the Arduino's 5V; PCA9685 driver board; metal-gear MG90S or better; free-move each hatch by hand first, binding kills servos.

### Rob's actual failure (2 Dec 2026)
Cheap 9g servos would open a panel but not close it, and were inconsistent. Diagnosis: closing is the loaded stroke (fighting the hinge/friction/gravity, often driven past the physical stop), so a weak plastic servo stalls there; brownouts make it worse when several move at once; cheap pots/deadband explain the inconsistency.
Plan: (1) MG90S as the cheap drop-in (same 9g footprint, metal gears), or a digital micro (EMAX ES08MD II / ES9051) for repeatability, Hitec HS-5065MG if he wants the best; (2) PCA9685 + 5-6V UBEC 3A+, common ground, 1000uF cap on the servo rail; (3) calibrate endpoints a few degrees short of the hard stop, never stall against it; (4) detach/stop pulsing once in position so they don't buzz and cook.


### Root cause found in Mike's own guide (5 Dec 2026)
`R2 Ver2Arduino and Servos v1.pdf` is the recipe Rob likely followed, and it bakes the failure in: SG90s; Arduino + PCA9685 + servos all on ONE 2-3A 5V supply; dome servos fed 5V through the 6-wire slip ring (thin wires, voltage drop); `setPWMFreq(60)` with raw counts; endpoints found by driving "till I got to the limit of the servo"; positions held forever (no release). Rob kept V2 (5 Dec), so the fix applies to the V2 build.
- **PanelBench sketch** written + compiled (Uno and Mega): `/home/jarvis/r2d2/servo-bench/PanelBench/PanelBench.ino`, sent to Rob on Telegram. Serial-driven: per-channel calibrate in microseconds at 50Hz, eased moves, release after each move, closed set a hair short of the stop, `t N` soak test, prints an open/close table to paste into the Padawan sketch.
- **5 Dec: Rob chose digital servos.** Pick: **EMAX ES08MD II** (~£8.95 at Unmanned Tech Shop, 23x11.5x24mm, 2.0kg.cm @6V, 4.8-6V; one vendor lists it discontinued, so buy the lot in one go). Premium: **Hitec HS-5065MG** (~£29-36 UK, 23.6x11.6x24mm, 2.2kg.cm @6V). Both near the 9g footprint but test-fit one against an SG90 mount before buying a bag. Digital-specific: run the UBEC at 6V; bump it to 5A (digitals pull harder, especially stalled); never let one stall against the stop (it fights harder and cooks faster than an analogue); check with PanelBench `r` whether it goes limp or holds when pulses stop (varies by model); stagger panel moves rather than firing all at once. PanelBench works unchanged at 50Hz.
- Suggested bench: one panel, one servo, UBEC + PCA9685 + cap, 20-cycle soak before buying a box of MG90S. Small magnet in the frame to pull the last mm shut, since a released servo doesn't hold.

## Spin-off idea: mini astromech voice assistant (5 Dec 2026)
Rob's idea: build the mini astromech (plans come with the Baddeley R2 files) as an Echo-style house assistant that answers in beeps and boops.
- **Brain:** Home Assistant Assist pipeline, fully local (openWakeWord/microWakeWord, faster-whisper STT, HA intents). Body = ESP32-S3 + I2S mic + I2S amp running ESPHome `voice_assistant`, same as the HA Voice PE. Custom wake word ("Hey Artoo") via microWakeWord training.
- **The fun bit:** a custom Wyoming "droidspeak TTS" server: takes HA's text reply and generates procedural R2 beeps whose length/pitch contour follows the sentence (rising = question, happy chirp = done, low raspberry = failed). I can build this end to end.
- **The catch:** beeps carry mood, not information. "Is the back door locked?" needs a real answer. Fix: dome LED/holo-projector colour + dome turn (nod/shake) for yes/no, and a "translate" fallback that speaks the answer in a plain voice (or pushes it to phone/DAKboard) when the reply contains facts.
- **Mechanical:** dome rotation on a small geared N20 or stepper, NOT an SG90 (see servo lessons above).
- **Droidspeak generator: BUILT (night shift, 5 Dec 2026).** Repo `/home/jarvis/projects/droidspeak` (local git, no GitHub yet). Zero-dep JS engine (`src/engine.js`): text in, WAV out, original synthesis (sine/FM chirps, trills, whistles, blip burbles, fluttering raspberry). Deterministic per text + variation seed; length ~85 ms per syllable, capped ~40 syllables; mood auto-detected (trailing ? > sad words > question opener > happy words > neutral) or forced. Test bench UI at **http://192.168.1.11:3090** (presets, mood dropdown, waveform + pitch track, variation knob, pitch/speed/chirpiness). WAV API `GET /api/tts?text=...`. **Wyoming TTS server on tcp 10290** (voices `droid`, `droid-happy/-question/-sad/-neutral`), verified with the official wyoming client incl. HA's streaming path, NOT wired into HA yet (steps in the repo README). Served by `Jarvis/bin/droidspeak-preview.sh` (cron `@reboot`). Next: translate fallback for factual replies + LED/dome yes/no.

## V2 or MK4? (5 Dec 2026)
Rob has a V2 dome (mostly done, in the loft) and half a V2 body printed. Checked the MK4 guides: **MK4 is built to be backwards compatible.** Both MK4 body guides say "Full compatibility with V2 & MK3 legs / domes / drives" and that the MK4 body "can be combined with ... all the Domes, both v2 and MK3". Ben's FAQ says the same for V2/MK3 ("3 modules, dome, body, legs, they're compatible").
- **Advice given:** keep the V2 dome, bin (or keep as spares) the half V2 body and print the **MK4 Simple Body** + MK4 legs. The body is where MK4 improves most (fewer seams, alignment slots, body bars, less sanding). Simple body first (no opening panels); Mike recommends the Complex body only for experienced builders. Reprint the dome as MK4.1 later only if the V2 one annoys him.
- **Printer answered: Ender 3 V2 (220x220x250).** Measured every STL in the MK4 "250mm Cut / Current Body" set (downloaded from the Drive share, bounding boxes in every orientation): **none of the 12 body shells fit**. Footprints run 227x228 (TopFront, CentreFront) up to 238x253 (CentreLeft/Right), and rotating them on the bed doesn't help (they're curved, so the diagonal buys nothing). The four 308mm body bars don't fit either; the leg body bars (287mm) only fit diagonally. MK4 leg pieces (LeftLeg/LeftShoulder 250x204x44) only fit stood on end at 249-250mm, which is the Ender's whole Z height, so a tall, thin, wobbly print. "250mm cut" really means "for a 256mm bed" (Bambu class).
- **Revised advice (5 Dec, after measuring):** on the Ender, **carry on with V2**. The V2 body was cut for 200mm beds, so it's made for his printer, and he already has half of it. Splitting every MK4 shell in the slicer adds the seams MK4 exists to remove. MK4 only makes sense with a bigger-bed printer (256mm+). If he later gets one, the modules are interchangeable, so a V2 droid can take MK4 parts piecemeal.
- Mike's own print reference: Bambu X1, PETG-CF, 0.2 standard, 2 walls, 15% grid, +5C.
- **Upgrade question (5 Dec):** MK4 needs a 256x256 bed minimum (Bambu class). Recommended Bambu P2S (256³, enclosed, Mike-adjacent ecosystem; UK ~£375-450 standalone, ~£560-620 AMS combo in the Christmas sale to 5 Jan, prices unverified per listing). P1S cheaper (~£300-430) but older. X1C/H2D overkill for an R2. PETG-CF needs a hardened nozzle; plain PETG/PLA is fine for a static droid. Ender stays useful for small parts.
- **Mini droid hardware pick (5 Dec):** Rob wants a mini design with a spinning dome, plus mic + speaker. His last attempt failed with everything on one serial line (likely DFPlayer-style UART audio). Plan: zero UART devices. ESP32-S3 with PSRAM (DevKitC-1 N16R8, or XIAO ESP32-S3 if space is tight) running ESPHome; INMP441 I2S mic on one I2S port, MAX98357A I2S amp + 28-40mm 4ohm speaker on the other; dome = 28BYJ-48 + ULN2003 (ESPHome `stepper: uln2003`) on a printed gear, hall sensor + magnet to home "front", 6-wire capsule slip ring for dome LEDs; WS2812 LEDs on RMT; 5V 3A USB-C wall supply, no battery. Alternative brain: Seeed ReSpeaker Lite + XIAO S3 (XMOS echo cancel, dual mic) if it needs to hear you while beeping. Not yet checked which Mini & Micro designs actually spin.
- **Mini astromech voice assistant:** Rob likes the baby/mini astromechs from the $5 OneDrive share ("Mini & Micro") as the body for the HA droid.
