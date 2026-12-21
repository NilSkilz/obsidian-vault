# Cut-out posture collar (started 21 Dec 2026)

Laser-cut copy of the Fleet Ilya "Cut Out Posture Collar" (fleetilya.com, ready-made fits 30-35.5cm necks): one shaped veg-tan piece, three bands with two curved slots per side, solid front spine with a D-ring, closes at the back on two small buckles riveted to the middle and bottom bands.

Filed in Private/Rob because who it's for (and whether it's a surprise) wasn't said. Move it to Projects/ if it isn't.

## Pattern

- Generator: `~/generated/posture-collar/make_collar.py` (cad venv: `~/.venvs/cad/bin/python`). Outputs 1:1 SVG (red = cut) + dimensioned PNG.
- Cone development: body is a smile-shaped arc because the neck is narrower under the jaw than at the base. Inputs: `--top` (neck circ under jaw), `--base` (circ at collarbones), `--front` (height at front centre, the chin dip), `--back` (height at back ends), `--gap` (back opening the straps bridge).
- Default run (top 330, base 370, front 55, back 68, gap 30): body 333 x 95mm, whole sheet 343 x 172mm. Fits the M1 bed; does NOT fit A4 card (needs A3).
- Parts: body, 2 buckle chapes (fold round a 16mm buckle, tongue slot on the fold), 2 straps (5 holes at 10mm pitch around nominal fit), 2 keeper loops, D-ring keeper (folds round the D, riveted on the spine).
- Bigger necks push the body past 385mm wide: the script warns.

## Status

- 21 Dec: default-size pattern sent to Rob. Waiting on real neck measurements (under jaw, base of neck, chin-to-collarbone at front) to regenerate.
- Card mock-up first (A3 ~300gsm, drag blade), tape the back closed, check the front doesn't dig under the jaw when the head drops.
