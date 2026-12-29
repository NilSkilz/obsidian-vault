# Sand Table (kinetic sand art)

Aimee asked Rob to build one on 05 Dec 2026: a steel ball rolling through fine sand, pulled by a magnet underneath on an XY or polar arm, drawing slow patterns and erasing them. Household piece, not a surprise.

## Recommended route: Dune Weaver (open source, polar)
- Repo: github.com/tuanchris/dune-weaver, docs/BOM/wiring at duneweaver.com/docs. Print files on MakerWorld (model 841332).
- **Polar (theta-rho) mechanism**: one motor spins the arm, one moves the magnet along it. Simpler and quieter than CoreXY, suits a round table, and uses Sisyphus-style `.thr` pattern files, so there's a huge back catalogue of patterns plus Sandify (web tool) to generate new ones.
- **Electronics**: ESP32 running FluidNC drives two steppers; a Raspberry Pi runs the web UI and pattern playlists, talking to the ESP32 over USB. Rob's ESP32 experience (Saline Pump, R2) covers this.
- **Sizes**: original ~420mm diameter (coffee/side table scale), a Mini (desk toy, author quotes ~$27 incl. filament), and a "Pro" (~$100-150). Community enclosed variant exists ("Ombonad").
- Support via the project Discord.

Alternatives noted: Ravi Dudhagra's CoreXY sand table (rdudhagra/Sand-Table, also reads .thr), DIY Machines coffee-table build (Instructables). CoreXY suits square/rectangular tables but is louder and fiddlier.

## Where Rob's kit helps
- 3D printer for the mechanism (Dune Weaver is designed print-first).
- xTool M1 laser for a proper wooden rim/top and side panels, so it looks like furniture, not a print.
- HA hook-up: LED ring on a scene, run patterns on a schedule, quiet hours. Check what the Dune Weaver API exposes before planning this.

## Things that make or break it
- **Noise**: the thing lives in a living room. Quiet stepper drivers (TMC2209 class), a felt/PTFE glide under the magnet, and a decoupled base matter more than anything else.
- **Sand**: very fine, uniform, dry (baking-soda-fine silica or crushed-marble "sand art" sand). Coarse play sand gives fuzzy lines.
- **Ball/magnet pairing**: chrome steel ball (10-15mm) and a strong neodymium magnet; gap through the bed sets line depth.
- **Glass top** if it's a real table (cats, kids, cups).

## Open questions for Aimee
1. Size: desk/shelf toy (Mini), side table, or full coffee table?
2. Where it lives (sets size, finish, noise tolerance).
3. Look: wood rim to match the room, LED edge glow yes/no.

## Status
Idea, 05 Dec 2026. Next step: Aimee picks size + location, then pull the matching BOM from the Dune Weaver docs and price it (check live prices, don't quote from memory).

## Side idea: cymatics plate (29 Dec 2026)
Rob spotted the Rings of Power title sequence (Plains of Yonder, with Nexus Studios + Makmac): real sand on vibrating Chladni plates filmed in slow motion, then blended with CG particle sims for the mountains/trees. No magnets involved. Write-up: motionographer.com/2023/05/25/technical-breakdown-rings-of-power-and-building-a-world-from-sound/
Home version is a weekend build: metal plate centre-bolted to a speaker driver or tactile transducer, amp, signal generator (ESP32 or phone), fine sand, phone slow-mo. Gold/black sand mix for the look. Could share a base or LED ring with the sand table.
