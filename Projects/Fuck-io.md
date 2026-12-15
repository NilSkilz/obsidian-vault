# Fuck-io

**Status:** LIVE, revived 22 Sept 2026. After a day of hunting for "the project", Rob picked this one on the fun-first framing: build it because it's motors + firmware + signal processing and every layer is a skill worth levelling, money/audience irrelevant. The Mary motivation is gone (that closed 14 Sep); the users are the household, the demo audience is people like [[Fen]]. This supersedes the 18 Sept parking.

## Phase 1: first steps (22 Sept 2026)

1. ~~Measure the v1 rail~~ **DONE 22 Sept, verdict corrected same evening after a second photo.** First photo read as a bare round rod + bushing (verdict: bin it). Second photo shows the truth: it's a complete **belt-driven linear stage**, ~50cm. Flat steel rail with countersunk mounting holes along its length, carriage riding it, **toothed belt already fitted**, bearing idler, a motor mount plate, and the endstop. Printer/scanner salvage, but the whole drivetrain, not just a rod. **Revised verdict: reuse it for the bench prototype.** It gets StrokeEngine + the servo moving for £0 while we learn what the real loads are. Two physical checks gate promoting it to the final machine: (a) wiggle test, grab the carriage and check for slop/flex in every axis (plastic carriage on flat rail is the credibility question under thrust), (b) belt tooth pitch, measure tooth-to-tooth: 2mm = GT2, stock pulleys fit; anything else (MXL/XL) means matching the motor pulley to the belt. Motor mount bore also needs checking against the iHSV57 (NEMA23 face); if it's NEMA17-sized, print a new mount. **MGN12H 500mm + belt kit stays on the Wishlist marked HOLD**, order only if the salvage flunks the wiggle test.
2. **Order the motor.** iHSV57-class closed-loop integrated servo + 36V PSU, £90-130 (see Motor recommendation below). Independent of the rail measurement, and it's the long-lead item, so order early. On the Wishlist.
3. **While parts ship:** design the mounting saddle for the 33.7mm scaffold tube (or dig out spare key-clamp fittings), and get StrokeEngine compiling on a bare ESP32 on the bench, no motor needed to start reading the code.

**Full parts list: [[Fuck-io BOM]]** (started 9 Dec 2026, the one place to track what is bought vs still needed).

The plug (headless Edge-o-Matic, see [[Fuck-io Edge-o-Matic Build]]) is Phase 2; don't buy plug parts until the machine moves under its own power.

## Decisions (9 Sept 2026, Rob via Telegram)

- **Mount the machine on the [[Scaffold Rig]]** (33.7mm key-clamp build). Solves the v1 tripod-wobble problem outright: clamp the machine to the rig's tube instead of building a separate sled/frame. Needs a mounting plate or printed saddle that grips 33.7 tube (or a pair of spare 101 tees / half clamps bolted to the machine base).
- **Reuse the v1 linear rail.** Confirmed 22 Sept (after one false alarm off a bad first photo): the surviving part is a complete ~50cm belt-driven stage (rail + carriage + toothed belt + idler + motor mount + endstop). Reused for the bench prototype; promotion to the final machine depends on the wiggle test (see Phase 1). MGN12H 500mm stays Wishlisted on HOLD as the fallback. The architecture decision (**belt-driven rail**, OSSM-style) stands either way.
- **Motor is the main purchase.** The old NEMA 23 was poached for another project, so plan on buying the drive.
- **Edge-o-Matic: build it, DIY, headless, on the machine's own ESP32** (revised same evening). No screen/encoder/SD/MOSFET, no second board: just the pressure sensor into the machine ESP32's ADC, arousal algorithm ported from nogasm-wifi v0.4.0, everything exposed via one web app. Plug side drops to ~£35-55 incl. the inflatable. Full detail + revised BOM: [[Fuck-io Edge-o-Matic Build]].
- **Firmware base: custom, with StrokeEngine as the motion library** (follows from the merge above; we're writing firmware either way, and stock OSSM firmware assumes its own UI/remote ecosystem). Rob's 2021 FuckIO-UI is the web-app prior art.

### Motor recommendation

Given the 2021 stall history and that this thing will be remote-driven (a silent stall mid-session is exactly what closed loop prevents), the OSSM-standard **closed-loop integrated servo (iHSV57 / 57AIM30 class, £90-130 with a 36V PSU)** is the right buy. Budget fallback: NEMA 23 3Nm + DM542 digital driver + 36V 10A PSU, ~£60-80 all in, but it can still stall. Firmware base is now settled (custom + StrokeEngine, see Decisions), and StrokeEngine drives either motor via step/dir, so the servo choice is purely about stall immunity, not firmware compatibility.

## Whole-system layout (13 Dec 2026)

Rob was trying to picture the whole thing (control box, E-stop, motor cables, air pipe; materials 3D print, 3mm ply or acrylic). Mock-up:

![[Fuck-io - system layout.png]]
![[Fuck-io - control box panels.png]]

- **Machine** on the 33.7 post (U-bolt plate, see [[Scaffold Rig]]). **Control box hung on the same post below it** on a printed bracket, so it's off the floor (away from spills and lube) and the 3m motor and encoder leads run up the post with the spare coiled.
- **Box ~250 x 210 x 85mm.** Inside: JoyNano at the back, HBS57 driver and carrier PCB in front. **Shell is 3mm ply, finger-jointed, cut on the M1**, because the JoyNano is 215mm long and the box won't print in one piece on the Ender's 220 bed. Front and rear panels are 3mm black acrylic, engraved. Printed parts: post bracket, standoffs, light pipes, cable clips, a cover over the PSU mains terminals.
- **Front (bed side):** E-stop, 4 LEDs (PWR hardwired, ARMED/RUN/LINK on PL9823), Luer air bulkhead. **Rear (post side):** IEC inlet with fuse and switch, PG9 glands for motor and encoder, optional USB-C extension.
- **One E-stop, on the box front panel (decided 13 Dec).** No pendant: Rob judged two overkill and the max-depth limit enough for the wearer, so the button is for whoever's in the room. 22mm NC mushroom wired as the driver ENA loop (J4 on the carrier). **Check ENA polarity when the driver lands:** the loop must be wired so OPEN = disabled. Loop state also goes to GPIO35 so the firmware and web UI know.
- The wearer holds only the plug's squeeze bulb.
- Model: `~/generated/fuckio/system/model_json.py` (build123d), scene `~/tools/house-render/fuckio.html`, panel drawing `fuckio-panels.html`. Blocks only, nothing measured.
- **Level shifter: 74HCT245, DIP-20 socketed, ~£1.** Converts the ESP32's 3.3V STEP/DIR/ENA signals to 5V for the HBS57's opto-isolated inputs (which may miss steps at 3.3V) and for the PL9823 LED data line. 4 of its 8 channels used (STEP, DIR, ENA, LED data), 4 spare. HCT family treats 3.3V as a valid high; powered from 5V it outputs clean 5V. Wire DIR pin fixed A-to-B, OE tied to ground (always on). Cheap insurance, stays in the basket even if the driver might tolerate 3.3V unshifted.

## Motor deal check (2 Dec 2026)

Rob asked for deals on the Wishlist motor. Verified listings:
- **Best value: StepperOnline UK kit 1-CLYS30-V20, £53.73** ("from", VAT not stated on page). 3Nm closed-loop NEMA23 (23HS40-5004D-E1000, 8mm shaft, 1000PPR encoder) + separate CL57Y-V20 driver (24-50VDC, pulse/dir-style input, 0-200kHz) + 36V 5.9A PSU. Ships from China (stock 50) or Germany (+£9.42). Driver-only version 1-CL57Y-S30-V20 £41.96. Closed-loop stepper: corrects lost steps and alarms on position error instead of silently stalling, which covers the 2021 failure mode at half the servo price. Trade-off vs servo: more noise, torque falls off at high RPM.
- **Servo route:** JMC iHSV57-30-18-36 (180W, 0.6Nm continuous) at Skysmotor £88.12 motor only, ships from factory, shipping at checkout, plus a PSU. 57AIM30 ~$78 at SMC Powers (site cert expired, unverified).

## The idea

A stepper-motor fucking machine, built on an existing open source design, paired with an orgasm-detecting butt plug, with remote control over the internet. Working name: **fuck-io**.

Three parts:

1. **Machine.** Stepper-driven linear actuator. Rob has done this before: `FuckIO-UI` on GitHub (Dec 2021) was a React/MUI control panel for theelims' **FuckIO** ESP32 firmware (speed / depth / stroke / sensation / pattern, start/stop, sent as GET params to an ESP32 at `fuckio.pidgeonsnest.uk`). The other big open source option is **OSSM** (Open Source Sex Machine, KinkyMakers): ESP32 + closed-loop servo/stepper (iHSV57 style), belt-driven rail, big community, active firmware. FuckIO's motion library (StrokeEngine) is the more elegant motion model; OSSM has the hardware momentum. Decide which base to build on before buying anything.
2. **Orgasm detection.** The known open source design is the **Edge-o-Matic 3000** (MausTec, evolved from the nogasm project): inflatable butt plug + pressure sensor, detects the rhythmic pelvic-floor contractions of orgasm as pressure spikes. Its firmware already exposes a WebSocket API and can drive external toys, so the plug side is mostly integration work, not invention. It can also be built DIY (ESP32 + pressure sensor + inflatable plug) rather than bought.
3. **Remote control over the internet.** The 2021 UI already did this (crudely, plain GET to a public hostname, no auth). Proper version: machine and plug both talk to a broker/backend, web UI for the remote party, auth, and an in-room hard stop that the remote side cannot override.

## The interesting bit

The plug closes the loop. Orgasm detected -> machine reacts (stop for denial/edging, or hold/ramp for forced). The remote operator gets the same signal live. That feedback loop is what makes it more than a machine plus a remote.

## Safety notes (non-negotiable if this gets built)

- Physical E-stop on the machine, wired to the driver enable, not to the microcontroller.
- Stroke depth and speed limits set locally by the person on the machine; the remote side operates within them, cannot raise them.
- Network dropout = machine stops, never "hold last command".
- Inflatable plug: pressure ceiling in firmware, manual deflate valve.

## Motivation

Came up unprompted in Rob's Fet chat with [[Mary]] (1 Sept 2026): she's obsessed with fucking machines and has used one before. Rob mentioned the old motor got poached for another project and floated remote-controlling it for her once she's back in Oxford in October. Not a commitment, just a live reason to actually revive this rather than let it stay an idea.

## Existing assets

- `github.com/NilSkilz/FuckIO-UI` (private): CRA + MUI slider UI, axios GET to firmware. Scaffold only, one App.js, but it shows the parameter model Rob liked.
- Rob's 2021 hardware: the surviving rail (photo'd twice, 22 Sept 2026) is a **complete ~50cm belt-driven linear stage** (flat steel rail, carriage, toothed belt, idler, motor mount plate, endstop). Reusable for the bench prototype; final-machine fitness pending the wiggle test and belt-pitch check (Phase 1). The **NEMA 23 did not** (poached for another project, confirmed 9 Sept, superseding the 28 Aug "believed to survive" note); driver status moot since the motor's being replaced. For the record, the 2021 rig **stalled sometimes**: almost certainly driver/PSU starved (a 2A-class driver on 12V will do exactly that to a NEMA 23), or crank binding, not a dead motor. Check the driver label before reusing it. It was mounted on a tripod, which was unstable; needs a firmer base (plywood sled or 2040/4040 ali extrusion frame, sub-£30). Check what survived before buying anything.
- Overlap with **Tethered** (safety, consent, check-ins) and the Saline Pump (ESP32 motor control, same toolchain).

## Open questions

- ~~Rail spec~~ Answered 22 Sept (second photo): complete belt-driven stage, reused for the prototype. Still open: carriage slop under load (wiggle test), belt tooth pitch, motor mount bore vs NEMA23. MGN12H on Wishlist HOLD as fallback.
- Mounting detail: printed saddle vs key-clamp fittings to marry machine base to 33.7 tube.
- Backend: reuse Tethered's stack, or standalone? (Sneaky one: on Tethered it half-becomes a product feature.)

Settled 9 Sept: rail drive not crank (rail survived), machine mounts on the scaffold rig, motor to buy (old one poached), plug is DIY and headless on the machine's own ESP32, firmware is custom with StrokeEngine (which retired the FuckIO-vs-OSSM question).

## Plug cost estimate (28 Aug 2026, ballpark)

Edge-o-Matic DIY from scratch, UK prices:
- ESP32 dev board: £6-10
- Pressure sensor: MPXV5100GP £12-20, or a generic 5V 15psi analog car/exhaust pressure sensor £6-10 (EOM community confirms these work)
- Inflatable butt plug with squeeze bulb (the plug's own bulb is the pump, no motor needed): £15-35
- Silicone tubing + tee: £5
- Small OLED/TFT + rotary encoder or buttons: £8-12
- Perfboard/wiring/enclosure: £10
- **Total roughly £60-90.** Rob already owns ESP32s and perfboard, so realistically £40-60.

Buying instead: Maus-Tec sells the EOM3000 built (historically ~$250-300 USD, plus shipping/import), and a cheaper DIY kit (bare board + parts). Building is the obvious call here, same toolchain as the Saline Pump.

## Full machine cost estimate (28 Aug 2026, ballpark UK prices)

Assumes the NEMA 23 is reused. Stalling fix = proper driver + 24-36V supply, so those are costed as new.

| Part | Cost | Notes |
|---|---|---|
| NEMA 23 stepper | £0 (have) | 2.8-3A, ~1.9 Nm typical. Replacement if dead: £25-35 |
| Driver: TB6600 (4A) | £12-18 | Cheap fix. Better: DM542 digital driver £25-35, quieter and smoother |
| Alt: closed-loop upgrade (iHSV57 servo, the OSSM default) | £90-130 | Cannot stall, encoder feedback. Only if budget allows |
| PSU 36V 10A (or 24V 15A) | £20-30 | The stalling fix. 12V is not enough for a 23 at speed |
| ESP32 | in hand: HW-394 30-pin WROOM-32 (photo 13 Dec) | FuckIO / OSSM firmware both target it |
| Linear motion: 2040 extrusion rail + carriage + GT2 belt + pulleys + idler | £35-55 | OSSM-style belt drive. Alt: crank + con-rod off a flywheel, £15-25 in printed/laser parts, simpler but fixed stroke |
| Frame/base: 2040/4040 extrusion + corner brackets, or 18mm ply sled | £25-45 | Replaces the tripod. Weight matters more than stiffness; add a sandbag pocket |
| Vac-U-Lock adapter + double-ended rod | £10-15 | Standard toy mount |
| E-stop mushroom button, wired to driver enable | £5-8 | Non-negotiable |
| Wiring, connectors, ferrules, enclosure for driver+PSU | £15-20 | |
| Printed parts (carriage ends, motor mount) | £0-15 | Depends on printer access |
| **Machine total** | **£125-200** reusing motor | **£220-330** with closed-loop servo |

Plus the plug (£40-60 above), plus £0 for the remote/backend if it rides on Tethered infra.

**Whole fuck-io, realistic: £170-260.** Buying equivalents: OSSM kit ~$300-400, EOM3000 ~$250-300, a Hismith is £250-500 with none of the integration. Build wins comfortably.

**Stalling diagnosis for the old rig:** (1) driver current limit set below motor rating, (2) 12V supply, torque collapses above a few hundred RPM, (3) microstepping too fine with no acceleration ramp in firmware, (4) mechanical binding on the tripod flexing. New driver + 36V PSU + StrokeEngine's acceleration profiles fix 1-3; the base fixes 4.

## Cost rethink (18 Nov 2026)

Rob flagged cost (motor + sensor) as the main blocker. Findings:
- **Sensor is no longer a cost problem.** CFSensor **XGZP6847A040KPG** (0-40 kPa gauge, ported, 0.5-4.5V analog, calibrated + temp-compensated, DIP) is ~£5 from DigiKey UK. Same wiring as the MPX5050GP (5V supply, 2:1 divider into GPIO 34), a third of the price. HX710B module (~£3) remains the bargain-bin fallback.
- **Motor is the real spend.** Options in cost order: bench-only NEMA17 salvage (£0, proves firmware, not usable on a person), NEMA23 + DM542 + 36V PSU (~£60-80, StrokeEngine accel ramps fix most of the 2021 stall causes), 57AIM30 closed-loop (£90-130, OSSM standard, 1500 RPM RS485 variant). Second-hand eBay steppers/drivers worth a look.
- **Re-phased:** plug + sensor first (~£5 sensor + plug), since the detection algorithm is the interesting part and needs no motor. Motor purchase deferred until the plug pipeline works.

## Motor decision: servo, final (7 Dec 2026)

Rob asked for the pros/cons straight out; verdict is **servo**, confirmed. £88.12 + £20.74 UK shipping (in stock, 1-3 days dispatch, 4-8 days transit) + ~£25 36V PSU, ~£135 all in. Reasoning beyond stall-immunity: it's quiet, and on an edging machine most of the runtime is slow teasing strokes, exactly where a stepper's whine and resonance would be audible and break the atmosphere. Also matches the OSSM default so StrokeEngine settings are copy-paste. The StepperOnline closed-loop kit (£53.73) stays the bench/spare option if he wants to prove the rail cheaply first, not the final build.

## Motor decision revisited: stepper (9 Dec 2026)

Rob leaned stepper (StepperOnline 1-CLYS30-V20 kit, £53.73): not bothered by noise, which was the main reason for the servo call on 7 Dec, so the servo's lead mostly evaporates. His worry was top-end torque. Numbers on a 20T GT2 pulley (40mm per rev): 1000 RPM = ~0.67 m/s carriage speed, which is already a brisk stroke. A 3Nm NEMA23 at 36V typically still has ~1Nm around there, which is more than the servo's 0.6Nm continuous rating; the fall-off only bites near 1500 RPM (~1 m/s). If the top end ever feels weak, the CL57Y driver takes up to 50V, so a 48V PSU swap buys more headroom for ~£25. Physical-neatness caveat: the kit is three boxes (motor, separate driver, PSU), the servo is two (driver built into the motor + PSU). Verdict: stepper is a fine call. Sensor to be ordered 9 Dec.

**UK sourcing (9 Dec):** the 1-CLYS30-V20 kit has no UK stock (China/Germany dispatch only). Same motor + driver is on Amazon UK sold by UK.STEPPERONLINE, dispatched by Amazon: [B0G5GWZ1X9](https://www.amazon.co.uk/dp/B0G5GWZ1X9), £78.04 + £4.49 delivery (Tue 15 Dec when checked, 4 left). Contents: CL57Y-V20 driver + 23HS40-5004D-E1K-1M5 (3Nm, 1000PPR, 1.5m fixed leads) + RS232 cable. **No PSU and no separate extension cable**, so the connector-terminated 2m leads Rob liked may not be on this version (unverified). PSU pairing: 36V 10A 360W on Amazon UK [B075ZSY852](https://www.amazon.co.uk/dp/B075ZSY852), £23.99. Total ~£107. Alternative: CL57T-V41 kit [B0C7QG3PW3](https://www.amazon.co.uk/dp/B0C7QG3PW3) £127.17, includes a 1.7m motor+encoder extension cable, also no PSU.

**Customs (9 Dec):** China dispatch to the UK is tax-inclusive: StepperOnline lists the UK under its "Tax-Inclusive Service", estimated import tax shows as its own line at checkout and the prepay box is ticked by default (leave it ticked, unticking means paying duty/VAT + courier fee on arrival). Ships DHL Express, 3-6 working days. It's the Germany warehouse that can get hit with import VAT/duty to the UK, so avoid that one.

## Edge Lab simulator (18 Nov 2026)

Sensor NOT actually ordered (Rob checked 9 Dec 2026, nothing in his AliExpress orders; the 18 Nov note was wrong). While it ships: **Edge Lab**, a browser simulator of the plug + detector + machine controller. Private artifact: https://claude.ai/artifact/FLJ6D6bxz3GjakV4w4xt8N, source `Projects/Fuck-io Edge Lab.html`. Simulated body (arousal build, clenches, point of no return, 8-12 contractions ~0.8s apart, fidgets, thrust bleed into the plug), realistic sensor + ESP32 ADC path, nogasm-style detector (fast EMA, slow baseline frozen up to 3s during clenches, score accumulates excess over sensitivity, exponential decay), edge / release-after-N / manual modes. Headless check at defaults: ~80-90% true arousal at most edges, about 1 slip per 10 min once the body runs hot, so there's real tuning to do. The detector pseudocode in the page is the port target for firmware.

## Spin-off idea: flashable vibrator (29 Nov 2026)

Rob asked whether anyone does an open source, flashable vibe with your own patterns. Findings:
- **No mainstream open-firmware vibe exists.** The open ecosystem works on the *control* side instead: buttplug.io / Intiface, with Lovense's BLE protocol fully documented in STPIHKAL (plain-text commands like `Vibrate:N;`). Patterns live on the host, not the toy.
- **Flashing a commercial toy has been done once publicly:** smealum's `butthax` (Lovense Hush, nRF52, custom image pushed over BLE DFU). Dated (2018-19), assume Lovense has since locked/signed DFU; brick risk.
- **Recommended route: brain transplant.** Cheap rechargeable wand/bullet for the shell + motor + battery, swap the board for a XIAO ESP32-C3 / nRF52840 + MOSFET. Our firmware, patterns via web UI, and optionally emulate the Lovense BLE protocol so XToys/Intiface/Lovense-style apps drive it for free. Same ESP32 + web app stack as Fuck-io, could take the Edge-o-Matic arousal signal later.

**Real shipping (9 Dec, Rob at checkout):** StepperOnline prices exclude postage. Kit shipping is **£44.10 from China, £21.72 from Germany (DHL)**. My earlier "£9.42 more from Germany" and "~£65 all in from China" were wrong (I'd read a surcharge line, not the full postage). Revised: China ~£98 (VAT prepaid, possibly on top), Germany ~£75 plus a customs-risk tail (VAT + DHL fee, worst case ~£100), Amazon UK CL57Y kit + 36V PSU ~£107 with no customs risk and Tue 15 Dec delivery. Recommendation switched to **Amazon UK** (check the listing photos for the lead connectors).
**Connectors (9 Dec, Rob checked photos):** the Amazon CL57Y kit's motor ends in **bare wires** (confirmed by Rob). The "XLR-type" plug on the original kit is a **GX16 aviation plug** on StepperOnline's extension cables (CE2-M2-20 / CE5-M5-20 sets: GX16 motor lead + encoder lead). Plan: buy the Amazon kit and fit our own plug-apart joint at the box: **GX16-4 pair for motor (A+/A-/B+/B-) + GX16-6 or -8 pair for encoder (EA+/EA-/EB+/EB-/VCC/GND)**, few quid, panel sockets on the driver enclosure. Better result than the stock leads (one bulkhead, own lengths). CL57T-V41 kit (£127) probably has GX16 pigtail + cables but Amazon page 503'd, unverified.

**Alternative found by Rob (9 Dec): SONHANGIA HBS57 kit, [B0HGRDYRM4](https://www.amazon.co.uk/dp/B0HGRDYRM4).** £48 + £28 delivery (14 to 15 Dec, 13 left), third-party seller, new listing with no reviews. Contents: HBS57 hybrid servo driver (24 to 60V, 5A peak, DIP microstep 800 to 40000, RS232 port, alarm out) + 57HBS36 motor (Hangzhou Buke, 3.6Nm, 4A, 1.8°, 132mm body, NEMA23 flange) + **3m motor extension + 3m encoder extension**. Photos show the motor pigtail ends in a **4-pin plug (power) and a DB9 (encoder)**, so it's plug-apart out of the box: no GX16 soldering needed. No PSU (the 36V 10A one works). Total ~£100 vs ~£107 for the CL57Y. Trade: more torque + real connectors + cheaper, against a no-name seller and thinner docs than StepperOnline. My pick: the HBS57 kit.

**Same kit, other seller (9 Dec): cunnyend/DSHRUIHE HBS57 kit, [B0FJY5HMDD](https://www.amazon.co.uk/dp/B0FJY5HMDD).** £68.85 + £10 delivery = £78.85 (15 to 17 Dec), vs £76 for B0HGRDYRM4. Identical spec: HBS57 driver (24 to 60V, 5A) + 57HBS36 3.6Nm motor (132mm body) + 3m motor and 3m encoder lines, no PSU, no reviews of its own. Same factory kit under a different brand; buy whichever is cheaper/faster on the day. B0HGRDYRM4 still edges it (£3 cheaper, a day or two sooner, photos confirmed plugs).

**Rejected (9 Dec): CL57T-V41 1.2Nm kit, [B0C7QFWC4N](https://www.amazon.co.uk/dp/B0C7QFWC4N).** £73.25, free delivery Thu 17 Dec, genuine StepperOnline, 4.8 stars (12), includes the 1.7m CE2-M2-20 motor+encoder extension. But the motor is the 23HS22 (81mm body, **1.2Nm**), a third of the HBS57 (3.6Nm) and well under the 3Nm the plan was sized on. Not to be confused with B0C7QG3PW3, the 3Nm CL57T kit (£127). HBS57 stays the pick.

**HBS57 kit vs OSSM spec (9 Dec, Rob asked).** OSSM standard build: iHSV57 servo on a 20T GT2 pulley (40mm/rev, 6.37mm radius), 32lb/14kg @ 20V, up to 50lb/22kg @ 36V, 1 m/s top speed, 8" stroke on a 350mm rail. HBS57 + 57HBS36 (3.6Nm) on the same pulley: ~565N / ~58kg at standstill, so 2-4x OSSM force at slow strokes. Steppers lose torque with speed and the long 132mm stack has high inductance, so the estimate (no published torque curve for this no-name motor) is roughly 25-35kg around 0.5 m/s and ~10kg near 1 m/s at 36V: matches or beats OSSM up to ~0.6-0.7 m/s, falls behind at the very top. **Fix: buy a 48V PSU instead of the 36V one** (driver takes 24-60V, 48V leaves margin), which pushes the fall-off point up for the same money. Force cap is the driver current setting (DIP switches): start it low, the motor can shove far harder than a body wants. Stroke: the ~50cm salvaged rail gives roughly the same ~20cm+ stroke as OSSM's 350mm rail once carriage and end clearances come off.

**48V PSU pick (9 Dec): JoyNano DC48V 10A 480W, [B075ZTWZQJ](https://www.amazon.co.uk/dp/B075ZTWZQJ).** £29.99, free delivery Sat 12 Dec, 3 left when checked. Same brand and case as the 36V B075ZSY852 it replaces (215 x 110 x 50mm, screw terminals, built-in fan, short/overload/overvoltage protection). 3.7 stars from 46 ratings (the 36V is 4.1 from 44); review gripes: fan is loud ("like a steam train"), one unit died after a while. Check the 110/220V input selector is on 220V before first power-up. Genuine Mean Well LRS-350-48 (48V 7.3A, quieter smart fan, plenty for one stepper) was the preferred alternative but every Amazon UK listing was unavailable or dead on 9 Dec; worth grabbing if one reappears.

**Size/weight vs the OSSM Gold Motor (9 Dec, Rob asked).** R+D's "Gold Motor" is the generic **57AIM30** (JUGETEK, Shanghai): integrated servo (driver on the back of the motor), 15-bit absolute encoder, 1500 RPM RS485 variant for OSSM, **0.48Nm rated**, ~0.66kg *packed* per an Alibaba listing. Body length not published anywhere I could reach (R+D page 429'd, old gitbook page gone). OSSM docs say it keeps the same mount pattern and shaft as the legacy **iHSV57-30-18** (148mm long, ~1.66kg, sellers quote up to 1.8kg), which is what most OSSM mounts were designed around. The 57HBS36 (132mm, est. ~1.8kg, typical for a 3Nm+ NEMA23 stack, not confirmed) is therefore shorter than the motor OSSM was built for and roughly the same weight, but about 2.5x the Gold Motor's weight. The HBS57 driver is a separate box (lives in the enclosure, not on the arm). Same NEMA23 57mm flange, so OSSM-style mounts fit. Practical upshot: fine on a rail/arm mount, matters only if the head is hand-held or on a light suction/tripod mount.

### PSU: open-frame vs sealed brick (9 Dec)

**Decided 13 Dec (Rob): JoyNano 48V 10A open-frame, inside his own custom enclosure.** The enclosure removes the brick's only real advantage (covered mains), so the cheapest, simplest unit wins. No panel DC socket needed; fused IEC C14 inlet in the enclosure wall, earth bonded to the PSU case and any metal panel, trim to 48V before connecting the driver.
- JoyNano B075ZTWZQJ is a metal "enclosed" PSU but still has exposed mains screw terminals and a fan. Next to a saline rig and skin, that's the weak point.
- Better option: sealed 48V 5A 240W desktop brick (IEC C14 in, no exposed mains). 5A is plenty for one HBS57 (supply draw sits well under the 4A phase current). Fanless = quiet on slow strokes.
- Candidates (UK distributors, not Amazon): RS PRO 270-7386 (4-pin DIN out, mains lead separate; RS page 403'd, price unverified), XP Power APM240PS48, SL Power ME240A4851F01.
- Watch: hard decels push back-EMF into the supply, a brick may trip OVP. Fit a 63V+ 1000uF cap at the driver input, or a regen clamp if it trips.
- If keeping the JoyNano: box it with a fused IEC inlet and cover the terminals.

## Sensor listing checked (9 Dec 2026)

Rob's pick: AliExpress 1005006297405668 (EGBO Store), XGZP6847A 0-40 kPa on a small round breakout with barbed hose port, 0.5-4.5V analog output, ~£0.99 first unit (new-shopper price, max 1) then ~£2.60. Matches the planned XGZP6847A040KPG spec. Notes: power at 5V (0.5-4.5V output) and keep the 2:1 divider into GPIO 34; 0-40 kPa gauge is the planned range; port takes ~2-3mm ID silicone tube; buy 2 for a spare. Motor (HBS57 stepper kit) ordered 9 Dec.

## Wand add-on (10 Dec 2026)

Rob wants a wand vibe in the setup so edging works for vulvas too, positioned hands-free. Verdict: **drive it over BLE, don't rewire.**
- **Lovense Domi 2** (wand) speaks the documented Lovense BLE text protocol (`Vibrate:0-20;`, see the 29 Nov spin-off notes). The machine ESP32 can be the BLE central itself (NimBLE), so no phone or Intiface in the loop. Price not checked.
- Why not rewire: opening a wand kills the seal/waterproofing, and plug-in wands are mains universal motors (no). The 29 Nov "brain transplant" stays the fallback if he wants a cheap shell with our own board.
- **Failure mode to design for:** if BLE drops, the toy likely keeps running at its last level (unverified), which blows the edge. Firmware: watchdog on connection, re-send level often, show link state in the web UI. Not a safety issue in the same way the stroker is, but the operator needs to see it.
- **Mounting:** clamp to the [[Scaffold Rig]] via a key-clamp + Loc-Line/magic-arm with a printed wand cradle.
- **Cheaper options (10 Dec, prices checked):** Domi 2 ~£93 on PriceSpy (30-day low £84), £130 at Superdrug. Satisfyer Double Wand-er (Connect app) £64.50 at Notino; Satisfyer protocol is on buttplug.io but needs a verify before buying. Cheapest: Love Spouse / Mu Se generic AliExpress wands (~£15-30), BLE *advertisement* broadcast (no pairing), ESP32 already proven driving them (LoveSpouse-ESP32-Gateway). Catch: one-way, no link state, so a cheap test before relying on it. My pick: one cheap Love Spouse wand as a £20 experiment; if it misbehaves, used Domi 2 on eBay.
- **Love Spouse caveat (checked 15 Dec):** it's pure broadcast with no pairing, addressing or auth, so the ESP32 will drive ANY Love Spouse/MuSe toy in radio range, and anyone else's app/Flipper can drive this one. Fine for the home rig; don't use it at events/parties (consent issue as much as reliability). Sources: discuss.buttplug.io/t/massager-metal-buttplug-love-spouse/221, mandomat.github.io/2023-11-13-denial-of-pleasure. Lovense has a beta "turn off on accidental disconnect" setting (intiface.com docs), which covers the Domi fallback's drop failure mode.
- **Decided 10 Dec 2026 (Rob):** going with a cheap Love Spouse / Mu Se wand (~£15-30 AliExpress) as the test unit. Domi 2 used on eBay is the fallback if it's weak or flaky. On the Todoist Wishlist.
- Note: nogasm's original use case WAS a vibrator, so vibe + plug detection is the proven path; detection still needs the plug regardless.

**PCB (13 Dec): KiCad 9, not EasyEDA.** Rob wants a decent 3D model at the end; KiCad's board STEP export goes straight into Fusion alongside the ply enclosure, and the text file formats let Jarvis generate parts. Project + custom `fuckio` library in [[Fuck-io PCB/README|Fuck-io PCB/]]. First part done: HW-394 30-pin DevKit symbol, footprints at 25.40mm and 22.86mm row spacing, block 3D model. Rob still to measure the real row spacing. Same evening: KiCad installed on CT 110 and the full first-draft schematic generated, ERC clean (see the PCB README for the pin map and the ENA polarity caveat).

**Motor mount STL (14 Dec): not designed yet.** Rob wanted to start printing motor mounts the same day; blocked because the mount hasn't been modelled, pending Rob confirming which motor face it bolts to (NEMA23 iHSV57 vs the stepper kit's own face). Tell Jarvis the motor face and an STL can follow.
