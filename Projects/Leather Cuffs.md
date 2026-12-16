# Leather Cuffs (started 15 Dec 2026)

Copying a Riverqueer-style leather cage cuff design for personal use, cut on the xTool M1.

## Build

- Measurements taken off a reference photo (1" grid mat): whole piece ~24cm long (excl. rings), top ~70-75mm wide with two ring tabs, cage section ~108mm long with 8 eyelets each side (split rings link the rows and act as the bars), 50mm taper down to a 25mm strap, tag ~35x120mm pointed. All ±5mm (phone-perspective limited).
- Parametric generator: `~/generated/leather-cage/make_pattern.py`, outputs a preview PNG (dimensions marked) and a 1:1 SVG for xTool Studio.
- It's a FEMALE chastity cage (clarified 15 Dec). Re-measured: bars ~47mm c-to-c, 12mm pitch, 8 bars in ~84mm, bars are flattened double-wire oval links ~52mm long.
- **The reference photo gives someone else's size.** Fit numbers needed: crotch width + front-to-back length (not girth).
- Worn photo (15 Dec, Reddit post crediting Riverqueer Leatherwork): harness is paracord, not leather: one cord up the front from the top-centre ring to the waist, one from each top-corner ring round the hips. Bars are bowed OUTWARD in an arch (stand proud of the body, give clearance), not flat. Top is a solid leather shield with 2 rivets. Fit is snug at the sides; bar gaps pass a tongue, not a finger (~9-10mm, consistent with the mat read).
- Kit: 16 eyelets (~5mm), 8 split rings (~30mm), 3 O-rings (25mm), 4 double-cap rivets.
- **Prototype in card before cutting leather**, wrap it on, check fit, only then cut the good stuff.
- Confirm veg-tan vs chrome-tan before lasering (see `Context/Workshop Kit.md`); chrome-tan goes to the blade, not the laser.

## Status

Waiting on crotch width + front-to-back length to regenerate the fitted SVG.

- Rob is now hand-writing his own parametric OpenSCAD file for the panel (not the Python generator), overall **72 x 270mm**. Main tunables he actually adjusts: `fillet` (inside curve swoop), `shield_w`, `taper_h`, `strap_len`. See `Context/Workshop Kit.md` for the `offset()`-based fillet trick and the `tab_fillet` gotcha learned on this build.
- Engraving Aimee's name on the shield (Lobster font). See `Context/Workshop Kit.md` for the two-colour cut/engrave SVG workflow this forced.
- **Tab fold allowance is a guess** (the leather uses up a few mm wrapping round the O-ring): cut in card first and check the rivet holes still line up folded round a real O-ring; if not, add 2-3mm to `tab_len`.
