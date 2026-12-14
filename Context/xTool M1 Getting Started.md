# xTool M1 Getting Started

Rob's first-use crib sheet for the **base xTool M1 (10W diode + blade)**, written 14 Dec 2026 from xTool's own support pages. Material rules (what never goes in it, what cuts) live in [[Workshop Kit]]. Careful with search results: half of xTool's docs are for the **M1 Ultra**, which works differently (clamps, multi-carriage). Ignore anything that says Ultra.

## 1. Software

- **Use xTool Studio, not XCS.** xTool now calls XCS legacy and no longer maintained. Studio supports the M1. (Win 10 64-bit / macOS 11+, 8GB RAM min.)
- **Connect:** USB in, power on, Studio > **+ New Project** > **+ Select device** > pick the M1.
- **Wi-Fi (optional):** device icon > **Device settings** > **Basic info** > Wi-Fi **Setting**, pick network, password, Next, Complete. Same network as the computer. **USB is needed once to set Wi-Fi up** (and again to change networks); after that the cable can go. M1 is **2.4GHz only**. Any machine with a USB-A port works for the one-off setup (e.g. the old iMac). ([Wi-Fi](https://support.xtool.com/article/2434), [M1 can't find device](https://support.xtool.com/article/864))
- **Firmware:** Device settings > Basic info > **Check for updates**. Do this first.
- While in Device settings, switch on **Flame alarm** (pauses and beeps if it sees flame) and **Buzzer reminders**.

## 2. Laser or blade

- The mode is picked in software, per job: **Process on baseplate** (normal flat laser work), **Baseplate removed** (thick things, needs risers), **Blade cut**, **Print & blade cut**, rotary.
- **Blade:** the blade and its holder snap onto the head **magnetically** (base M1, no clamps), so don't force it. Stick the **adhesive cutting mat** on the baseplate first or the blade scores the plate. Max 1.5mm thick, 365 x 300mm area, no focusing needed.
- **Laser:** take the blade module off when lasering (community advice, not official, but cheap insurance).

## 3. Loading material

- Open the lid, lay it flat on the baseplate, anywhere in 385 x 300mm. Pin or weight anything that curls (leather, thin ply), because curl throws the focus.
- **Up to 16mm thick** sits on the baseplate and auto-measures.
- Thicker than that, or bigger objects: remove the baseplate (screws), stand the M1 on the riser base, choose **Baseplate removed**. Rob doesn't own the riser base yet (see add-ons in [[Workshop Kit]]).
- **Close the lid properly.** The machine won't measure or run with it open, and stops if you lift it mid-job.

## 4. Focus

The M1 sets focus by moving the head, not by you adjusting a lens. The focal length is 30mm.

- **Auto-measure (normal route):** in Studio's Material panel > Thickness > **Auto-measure**. It shines a red dot and the lid camera works out the height from where the dot lands. It's accurate to about ±1mm.
- **Auto-measure fails when:**
  - the lid isn't fully shut (opening it should beep; no beep means the lid switch isn't reading),
  - bright light is shining on the lid (draw the blind or kill the overhead light),
  - the material is **red, transparent or shiny**. The fix is to lay a sheet of white paper on it and measure again, or type the thickness in,
  - the material is out of range.
- **Manual fallback:** measure the thickness with calipers or a ruler and **type it into the Thickness box**. That's usually all you need. The fully manual route (**Manual-measure** unlocks the motors, you lower the head by hand and read a ruler you've lasered from xTool's M1-Ruler2 file) is only really needed for odd shapes and the riser setup.
- Curved or raised items: use **Height raised** options in the same panel.

## 5. Camera

- The lid camera shows the bed so you can place designs on the material.
- **Don't recalibrate it on a whim.** Manual calibration overwrites the factory data with no undo, and the tool is **Windows-only**.
- Check it first: put 3mm flat material in, **Score** a simple shape, hit **Refresh**, and compare the burn with the on-screen position. Within 1.5mm in the middle is normal. Only calibrate if it's worse than that (article 137). If you do calibrate, auto-measure needs recalibrating afterwards too.

## 6. Running a job

1. Place the design on the camera image, set material and thickness (auto-measure).
2. **Framing:** click Framing, press the **button on the machine**, and watch the red outline trace the job area. Adjust, then **Framing completed**.
3. **Process** > **Start**, then press the **machine button** again to actually fire. Nothing burns until you press the physical button.
4. Stay with it. No walking off mid-job. Keep a fire extinguisher (or at least a damp cloth) nearby.
5. Leave the lid shut until the exhaust fan has cleared the smoke. **Time the fan continues to work** in settings controls how long it runs on.

## 7. Material test array (do this for every new material)

1. Draw a small square, about 10 x 10mm.
2. Set its process type: **Engrave/Fill** for an engraving test, or **Cut** for a cut test. Do this *before* opening the array tool.
3. Open **Material Test Array** and set the grid: power across one axis, speed down the other. The default is 5 x 5 with 2mm gaps. A sensible engrave start is power 20-100%, speed 50-400 mm/s.
4. Click **Done**, place it on a scrap corner, frame, run.
5. **Reading it:** more power or less speed means more energy. Pick the cell that looks how you want and use those two numbers. For cuts, flip the piece and find the fastest cell that went cleanly through. Then add a pass or two of margin on real jobs, because material varies.
6. Write the winners down (oak, veg-tan, ply each get their own settings), or save them as a custom material in Studio.
- Ungroup the array if you want to give one column 2 passes for a cut test.
- The AI "Test Matrix Smart Analysis" photo reader doesn't list the M1, so read the grid by eye.

## 8. Maintenance

- Wipe the lens when burns get weak or fuzzy (xTool article "How to Clean the Laser Lens").
- Clear charred bits and debris off the baseplate after each session. That debris is what catches fire.
- Operating range 0-35 C. A freezing workshop in winter is out of spec, so warm it up first.
- Run the exhaust hose out of a window. [[Workshop Kit]] has the smoke purifier option if that's a pain.

## Sources

- Connect & set up with xTool Studio: https://support.xtool.com/article/3105
- XCS operating guide (framing/button flow): https://support.xtool.com/article/209
- Manual focusing, open plane: https://support.xtool.com/article/980
- Auto-measure failures: https://support.xtool.com/article/909
- Camera calibration: https://support.xtool.com/article/137
- Array test: https://support.xtool.com/article/2400 and reading results https://support.xtool.com/article/3389
- Safety: https://support.xtool.com/article/863
- Official M1 Quick Start PDF: https://storage-us.xtool.com/resource/xtool/support-attachment/M1%20多国语线上文档/English_xTool%20M1_Quick%20Start%20Guide.pdf
- M1 support hub (videos): https://support.xtool.com/product/14
