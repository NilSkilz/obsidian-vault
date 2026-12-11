# Workshop Kit

What Rob actually owns to make things with, and the hard constraints each tool brings. Written 6 Dec 2026 because these facts kept being needed from three different project notes at once (R2, split-flap, sand table, laser projects) and I had to ask him for the printer twice.

Check here **before** recommending a build, a material, or a part size.

## 3D printing

- **Creality Ender 3 V2.** Build volume **220 x 220 x 250mm**. This is the live constraint on every print recommendation. Measured against it on 5 Dec 2026: **none** of the Mr Baddeley R2 MK4 body shells fit (227x228 up to 238x253), and the 308mm body bars don't either. A "250mm cut" in the maker world generally means a 256mm Bambu bed, not an Ender. See [[R2-D2 Build]] for the full measurements.
- **Resin printer.** Owned, barely used. Good for fine detail (greeblies, emitters, R2 detail parts) and for printing **masters for platinum-silicone casting**, which is the body-safe route since the resin itself is not. Too brittle for anything that takes a swing or a load.
- **If he upgrades:** the target is a 256mm bed with an enclosure. Bambu P2S (~£375-450 bare, ~£560-620 with AMS) was my pick on 5 Dec; P1S is the cheaper same-bed option. Mr Baddeley prints his R2 on an X1 in PETG-CF, which needs a hardened nozzle. Keep the Ender either way, it's fine for small parts and two printers can run at once.

## Laser / cutting

- **xTool M1 10W diode, enclosed.** Bought in the GM Crafts Black Friday deal, a Christmas 2026 present. It has **both** a laser and a **drag blade**, and the distinction matters constantly:
  - **Never laser PVC** (chlorine / hydrochloric acid gas: harms lungs, corrodes the machine's rails and electronics). Credit-card blanks and most key tags are PVC.
  - **Never laser ABS** (styrene and cyanide-family fumes). Same list.
  - **A 10W diode cannot cut clear or white acrylic.** The beam passes through or reflects. Black or dark opaque acrylic up to ~2-3mm is fine.
  - **The blade cuts cold, so it has no fume problem at all.** PVC, ABS, PET and styrene are all fine on the blade. Thin sheet (0.3-0.5mm) cuts cleanly; full 0.76mm credit-card stock probably doesn't, and would need scoring over several passes.
  - **Panel finishes that read as bought:** engraved black acrylic (marks frosted white, paint-fill for colour), anodised aluminium sheet (the laser strips the dye to bright metal, very pro for front panels), two-colour laser laminate (check it's acrylic not ABS). Bare steel/glass need a marking spray or masking trick.
  - **Blade jobs:** vinyl stickers and decals, heat-transfer vinyl, stencils, card. Covers everything the laser must never touch.
  - **Bed and thickness (checked 9 Dec 2026):** work area **385 x 300mm** laser, 365 x 300mm blade; interior roughly 427 x 300 x 120mm high. No passthrough, so nothing longer than the bed. Cuts roughly 6-10mm softwood/basswood at best (xTool's own figures disagree), 3mm ply and dark acrylic comfortably. **12mm pine is out of range:** multi-pass past the focal depth gives a charred, tapered, wandering kerf and resin flare-ups. The workaround is flip-and-cut-from-both-sides with a registration jig, but for thick timber use a saw/router and let the laser do the engraving and the templates.
  - **Good laser materials:** 0.8-1mm birch ply (engrave the glyphs in), 1mm greyboard/mount board for prototyping, veg-tan leather. **Never vinyl/PVC.**
- **Leather on the M1 (11 Dec 2026):** veg-tan only. Chrome-tan gives off chromium compounds when lasered, and faux leather is usually PVC, so both are laser-never. 1-2mm veg-tan cuts on the 10W in 2-4 passes with dark, sooty edges: wipe/sand and burnish before anything touches skin (flogger flails especially). No tension needed, just **flat**: pin or weight the edges to the honeycomb so curl doesn't throw the focus, and cut the flails last. Bed caps flail length at ~38cm straight / ~48cm diagonal, so full-length (50-70cm) falls are knife + steel rule; the laser earns its keep on shaped tips, engraved handle wraps and identical repeat sets.
- Project ideas already parked against it: personalised leather collars and cuffs, an engraved paddle, branded tags for the rope shop, card boxes for [[Deviance Game]] and [[Liaisons]], signage for [[Twisted Boudoir Website]], and ply flaps for [[Split-Flap Display]].
- **Material suppliers (non-Amazon, checked 11 Dec 2026):** ply from **Kitronik** (3mm poplar laserply, 400x300 sheets fit the bed, ~£9 for 800x600, also birch-faced) or **Hobarts** (LaserPlyLITE birch-faced poplar 3-9mm, cuts sheets to your bed size free, also an xTool reseller). Acrylic from **Cut My** (cast, cut to size, A4 3mm black 5-packs) or **Sheet Plastics**; buy cast not extruded, dark/opaque only for the diode. Vinyl (blade) from **Metamark** (UK maker, Siser stockist), **Signmaster**, **Crafty Cutter**, or **GM Crafts** (where the M1 came from). Hobbycraft for same-day panic buys.
- **M1 add-ons (checked 11 Dec 2026):** air assist set (needs the riser base or risers, cleaner cuts on 3mm ply, the first upgrade to buy), riser base with honeycomb panel (~120mm extra height, honeycomb for clean cut-throughs, holes match the air assist pipe), RA2 Pro rotary (tumblers/glasses/rings, needs risers or the riser base, up to 100mm diameter), smoke purifier (only if venting out a window isn't practical; check the listing names the M1, not the M1 Ultra/F1), 45 and 60 degree blades + drive housing, FabricGrip mat, screen printer kit. M1 Ultra accessories (pens, Ultra riser kit) do NOT fit the base M1.
- **Design file sources (laser's Thingiverse-equivalents):** Atomm (xTool's own project library, settings pre-done for the M1), boxes.py / festi.info and MakerCase for finger-jointed box generators (SVG, dimensions in), 3axis.co for free DXF/SVG, Creative Fabrica / Design Bundles / Etsy for paid SVG decal/stencil packs. Most files assume 3mm ply and CO2 kerf, so check thickness and test-fit a joint before cutting on the 10W diode.

## Electronics

- ESP32 / Arduino experience from the [[Projects/Saline Pump/overview|Saline Pump]] build. Arduino sketches are **C++**, and code on a microcontroller is **firmware** / embedded software, not "integrated".
- Known weak spot from the first R2 attempt: cheap SG90 plastic-gear servos powered off the Arduino's own 5V rail, with endpoints driven into the hard stop. That combination gives exactly "opens fine, won't close, never does the same thing twice". The fix is a separate 5-6V UBEC (5A for digital servos), a PCA9685, a 1000uF cap on the servo rail, endpoints set a few degrees short of the stop, and killing the pulse once in position. Details in [[R2-D2 Build]].
- Second known weak spot: **everything sharing one serial line**. A DFPlayer-type MP3 board chattering status replies back up the UART is what broke his last mini-droid. Give each job its own peripheral (I2S for audio, RMT for LEDs, stepper driver for motion).

## Other

- **Electric winch** in the play room for suspensions, with a big yellow pendant remote that Rob has extended. A printed wall holder for it is on the [[3D Print Queue]].
- Rope: **jute** (not hemp), plus cotton for floor work. See `Context/Kink Safety - UK Law.md` and the rope notes for conditioning, oiling and the ~12.5% shrinkage.
- **Lego** is the current evening project (Millennium Falcon rebuild). Loose resting plates get **museum putty**, not superglue; if something genuinely has to be glued, Tamiya Extra Thin from underneath, never cyanoacrylate (it frosts ABS and is permanent). LEGO Bricks & Pieces replaces cracked parts free.
