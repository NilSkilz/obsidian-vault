# Fuck-io BOM

Started 9 Dec 2026. The one list for the whole build: machine, controller, plug. Rob is holding the AliExpress order until this is complete, so everything lands in one parcel. Part of [[Fuck-io]]; plug detail in [[Fuck-io Edge-o-Matic Build]].

**Live tracker (13 Dec):** order status and what was actually paid now live on Tide, cracky.co.uk/projects → Fuck-io → parts & notes. This note stays the design reference.

**Status key:** ✅ ordered/have · 🛒 to buy · ❓ check first · 🖨️ print

Prices are what was checked on 9 Dec, or a rough guide marked "~". Check them before you buy.

**Ali links (added 9 Dec):** picked from live search results, favouring high sold counts and 4.8+ ratings. Most are multi-variant listings, so the link lands on the product and you pick the variant (noted in brackets). Prices shown on Ali are often the cheapest variant, and listings vanish, so if one's dead, search the part name.

## 1. Motion

| Status | Part | Source | Cost | Notes |
|---|---|---|---|---|
| ✅ | HBS57 driver + 57HBS36 3.6Nm closed-loop stepper, 3m motor and encoder leads | Amazon [B0HGRDYRM4](https://www.amazon.co.uk/dp/B0HGRDYRM4) | £76 | Ordered 9 Dec, due 14 to 15 Dec |
| ✅ | ~50cm belt-driven linear stage (rail, carriage, belt, idler, endstop) | Have (2021 salvage) | £0 | Still needs the wiggle test and a belt pitch check |
| ❓🛒 | Motor pulley, **20T GT2, bore to match the motor shaft** | [Ali: POWGE 20T GT2](https://www.aliexpress.com/item/32995102911.html) (pick 20T, bore, 6mm belt) | ~£1 | Measure the 57HBS36 shaft when it arrives (usually 8mm, sometimes 6.35mm). Only GT2 if the rail's belt is GT2 (2mm tooth-to-tooth) |
| 🖨️ | NEMA23 motor mount plate for the rail | Ender | £0 | Only if the rail's existing mount is NEMA17-sized |
| ❓ | MGN12H 500mm rail + carriage | Wishlist, ON HOLD | ~£20 | Only if the salvaged carriage fails the wiggle test |

## 2. Power

| Status | Part | Source | Cost | Notes |
|---|---|---|---|---|
| 🛒 | **48V PSU.** Pick: a sealed 48V 5A brick. Fallback: JoyNano 48V 10A | Brick: RS/Farnell. JoyNano: Amazon [B075ZTWZQJ](https://www.amazon.co.uk/dp/B075ZTWZQJ) | £50 to £80 / £29.99 | Decision still open (see the PSU section in [[Fuck-io]]). If you go JoyNano, add the three rows below it |
| 🛒 | (JoyNano only) Fused IEC C14 inlet with switch | [Ali: C14 inlet, fuse + rocker](https://www.aliexpress.com/item/1005008691643071.html) | ~£2 | Covers the bare mains terminals |
| 🛒 | (JoyNano only) Project box big enough for the PSU | [Ali search](https://www.aliexpress.com/w/wholesale-ABS-project-box-enclosure.html) (pick ≥230x130x60mm) | ~£5 | Or print one |
| 🛒 | Bulk cap, 1000µF **63V or higher**, across the driver's power input | [Ali: 1000µF 63V](https://www.aliexpress.com/item/1005009279088553.html) | ~£2 for a pack | Soaks up back-EMF when the motor brakes hard |
| 🛒 | **Buck converter 48V to 5V**, rated for **60V input or more** (XL7015 or LM2596**HV** module) | [Ali: XL7015 5-80V in](https://www.aliexpress.com/item/1005006459283191.html) | ~£2 | Powers the ESP32 and the sensor from the one PSU. A plain LM2596 tops out at 40V and will pop on 48V |
| 🛒 | Inline fuse holder + 5A fuse, DC side | [Ali: 5x20 holder, wired](https://www.aliexpress.com/item/1005007846817140.html) + [5A fuses](https://www.aliexpress.com/w/wholesale-5x20-fuse-5A.html) | ~£2 | |
| ❓🛒 | **Panel DC power socket** on the enclosure, so the brick unplugs | Match the brick's plug. [Ali: GX16-2](https://www.aliexpress.com/item/1005004891694780.html) or [Ali: XT60E-F panel](https://www.aliexpress.com/item/1005007231346365.html) | ~£3 | Decided 9 Dec. If the brick has a 4-pin DIN plug, buy the matching DIN panel socket (no cutting). Otherwise cut the plug and fit a GX16-2 or XT60 panel pair. **Not a 5.5mm barrel jack:** most are rated 3 to 5A, too marginal at 48V. Plug the DC in first, then switch on at the wall: hot-plugging 48V into the 1000µF cap sparks the contacts |
| ❓ | IEC kettle lead (C13) for the brick | Drawer | £0 | Industrial bricks often ship without one |

**How the power flows (decided 9 Dec):** one 48V supply, two branches. Nothing heavy goes through the ESP32 board.
- PSU 48V → fuse → **driver V+/V-** (bulk cap right at the driver terminals). Motor power never touches the ESP32.
- Same 48V → **buck → 5V** → ESP32 5V/VIN pin + pressure sensor + level shifter's 5V side.
- **Common ground:** PSU V-, buck GND and ESP32 GND tie together, or STEP/DIR have no reference.
- Don't power the ESP32 from USB and the buck at once. For flashing on the bench, unplug the 5V feed or use OTA.
- No second supply needed. A separate one only buys isolation, and an optocoupled driver input already gives that.
- **Sealed brick vs JoyNano makes no difference to this layout.** The brick just swaps in at "PSU". Brick-specific bits: its 48V comes out on a plug (often 4-pin DIN), so buy the matching panel socket or cut it off and land the wires on a terminal block where the 48V splits; keep the inline fuse anyway (the brick protects itself, the fuse protects your wiring); and the bulk cap matters more with a brick, since bricks are the ones that trip out on braking back-EMF.

## 3. Controller and safety

| Status | Part | Source | Cost | Notes |
|---|---|---|---|---|
| 🛒 | **ESP32 DevKitC (WROOM-32, 38-pin, USB-C, CH340C) x2** | [Ali: DevKitC-32 Type-C CH340C](https://www.aliexpress.com/item/1005008077502466.html) (8K+ sold, 4.9★; pick the bare board, Type-C, CH340C) | ~£5 for two | **Corrected 13 Dec: NOT in the drawer, Rob doesn't have one.** Plain WROOM-32, not 32U/S3/C3. Second board is the spare. Sensor must sit on an ADC1 pin (GPIO 34). Measure the row spacing before laying out the carrier PCB |
| 🛒 | **E-stop mushroom button, latching, NC** | [Ali: XB2-ES542 22mm (1NC)](https://www.aliexpress.com/item/1005002461045529.html) | ~£3 | Non-negotiable. Wire it to the driver's ENABLE input, not the ESP32 |
| ❓🛒 | Level shifter for STEP/DIR/ENA (74HCT245 or a 4-channel module) | [Ali: SN74HCT245N DIP-20 x10](https://www.aliexpress.com/item/1005007118898020.html) + [turned-pin socket](https://www.aliexpress.com/w/wholesale-DIP-20-turned-pin-IC-socket.html) | ~£1 | The HBS57's inputs are opto-isolated and usually want 5V signals. The ESP32 puts out 3.3V, which may or may not trigger them reliably. Cheap insurance, so buy it |
| ~~🛒~~ | ~~Second limit switch at the body end of the rail~~ | n/a | £0 | Dropped 9 Dec (Rob): the rail's mechanical end IS the depth hard stop. Setup positions the person so full rail extension is comfortable, so nothing (firmware bug, skipped tooth) can go deeper than that. The existing endstop at the motor end handles homing and stops the carriage hitting the motor. Rule that follows: max depth is always set at full extension, never a shallower saved stop, or the rail end stops protecting it |
| ~~🛒~~ | ~~2 x 10k pots + knobs (max speed, max depth)~~ | n/a | £0 | Dropped 9 Dec: limits are software. Setup = run the carriage to full extension, position the person so that's comfortable, save it as max depth (plus a max speed). Firmware clamps every remote command to the saved limits, and limits can only be changed in a setup mode that's locked out while a session is running, so the remote still can't raise them. The rail's own mechanical end is the hardware backstop (body-end switch also dropped) |
| ~~🛒~~ | ~~ESP32 DevKit screw-terminal breakout board~~ | n/a | £0 | Dropped 9 Dec: the socketed carrier PCB does this job. Only buy it if you want a v1 bench rig before the board lands |
| 🛒 | Cable glands (PG7/PG9) | [Ali: nylon IP68](https://www.aliexpress.com/item/1005003296249352.html) (pick PG7 black) | ~£2 for a pack | Strain relief where the 3m motor and encoder leads enter the box |
| 🔧 | Driver ALM (alarm) output → ESP32 input | Wire + a pull-up | £0 | So the firmware knows when the driver faults (position error) and stops cleanly instead of carrying on blind |
| 🖨️ | Enclosure body (printed) + 3mm black acrylic front/rear panels (M1 cut + engraved) | Print + acrylic sheet | ~£5 to £8 | See enclosure section below. Panel holes for power in, motor plug, encoder DB9, E-stop, LEDs |
| 🛒 | Status LEDs: **PL9823-F5** (5mm through-hole addressable RGB, WS2812-compatible, ~10 pack) + green 5mm LEDs + 5mm light pipes or panel bezels | [Ali: PL9823-F5](https://www.aliexpress.com/item/32790025738.html) (pick F5) · [green 5mm](https://www.aliexpress.com/item/1005003337390606.html) · [black 5mm bezels](https://www.aliexpress.com/item/1005001942272068.html) | ~£3 | 1 hardwired power LED + 3 PL9823 on one data pin. All through-hole |
| 🛒 | Pluggable terminal blocks, 2-part (3.81 or 5.08mm, assorted 2/3/4-pin) + JST-XH kit | [Ali: 5.08 2-pin R/A](https://www.aliexpress.com/item/32882538587.html) · [3-pin](https://www.aliexpress.com/item/32882486920.html) · [JST-XH kit, pre-crimped](https://www.aliexpress.com/item/1005010536101398.html) | ~£5 | All off-board connections unplug from the carrier PCB |
| ❓🛒 | Female headers 2.54mm (strip) | [Ali: female headers](https://www.aliexpress.com/item/1005005488898046.html) / drawer | ~£1 | Check the drawer first |
| ❓🛒 | Illuminated E-stop (ring LED) instead of the plain one | [Ali: 22mm lit E-stop](https://www.aliexpress.com/item/1005005433584606.html) (pick a 1NC variant) | +~£2 | Optional, shows "armed" |
| 🛒 | Carrier PCB from JLC (5 bare boards, no assembly, Rob hand-solders) | JLCPCB | ~£5 to £10 + post | After v1 is proven on modules. All through-hole, so no assembly service needed |
| 🛒 | Through-hole passives: 1/4W metal-film resistor kit, ceramic disc 0.1µF caps, 1N5819 Schottky (DO-41) | [Ali: resistor kit](https://www.aliexpress.com/item/1005006186890215.html) · [104 caps](https://www.aliexpress.com/item/1005007929336683.html) · [1N5819](https://www.aliexpress.com/item/1005007807556976.html) / drawer | ~£3 | Check the drawer first |
| 🛒 | Ferrules + crimper, hookup wire | [Ali: WOZOBUY ferrule kit](https://www.aliexpress.com/item/1005008558141546.html) · [silicone wire box](https://www.aliexpress.com/item/1005005888991575.html) | ~£8 | Skip whatever's already in the drawer |

## 4. Plug (sensing)

| Status | Part | Source | Cost | Notes |
|---|---|---|---|---|
| ✅ | **XGZP6847A 0 to 40kPa analog breakout, x2** | [Ali: XGZP6847A](https://www.aliexpress.com/item/1005006297405668.html) (pick 0 to 40kPa) | ~£3.60 | Ordered 13 Dec. Run it off 5V. One unit is 99p on the new-shopper deal, the spare is ~£2.60 |
| 🛒 | Resistors for the 2:1 divider (10k x2, 1/4W axial) + 0.1µF ceramic disc cap | Covered by the kits in section 3 | ~£1 | Brings the sensor's 4.5V max down to under 2.3V for GPIO 34 |
| 🛒 | Silicone tube, **2 to 3mm bore** (sensor barb) | [Ali: silicone hose](https://www.aliexpress.com/item/1005008172886086.html) (pick 2mm ID) | ~£2 | Get 1m |
| ❓🛒 | Barbed tee + reducer to match the plug's own hose | [Ali: barbed reducing tee](https://www.aliexpress.com/item/1005011650607418.html) (size after measuring) | ~£2 | Measure the plug's tube once you have it. It's often 4mm or more |
| 🛒 | **Inflatable plug with a squeeze bulb and release valve** | UK shop (not Ali, for body safety) | £15 to £35 | Must have the bulb: it's both the pump and the manual deflate |
| 🛒 | **Panel-mount female Luer lock bulkhead** (barbed rear) + male Luer-to-barb connectors x3 | [Ali: female Luer panel bulkhead](https://www.aliexpress.com/item/1005004790994882.html) · [male Luer-to-barb](https://www.aliexpress.com/item/1005011803333007.html) | ~£10 | **Price corrected 9 Dec:** real listings are ~£9 for the bulkhead, not £3. Added 9 Dec. The air line unplugs at the box like every other cable, and plug + tube come away whole for washing. Luer twists and locks, so a yank doesn't pop it mid-session |
| 🛒 | **PU (polyurethane) tube, 4mm OD / 2.5mm ID, 3m**, for the box-to-plug run | [Ali: PU tube](https://www.aliexpress.com/item/1005004687528154.html) (pick 4x2.5mm) | ~£2 | Added 9 Dec. Silicone is soft and balloons a little, which over 3m soaks up the clench spikes the algorithm is looking for. Stiff PU carries them. Keep silicone only for the short bits at the plug and the sensor barb |
| ❓🛒 | **ADS1115 16-bit ADC breakout** (I2C, on headers) | [Ali: ADS1115 module](https://www.aliexpress.com/item/1005005973975124.html) | ~£2 | Added 9 Dec, cheap insurance. The ESP32's own ADC is noisy and non-linear, and this one shares a box with a 48V stepper driver. Give it a header on the carrier PCB; firmware can read either. Power it from 3.3V and keep the 2:1 divider |

**Sensor notes (9 Dec):**
- Everything else is already in the list: sensor, divider, tube, tee, plug. The plug side needs no extra electronics, by design. Only air goes to the wearer.
- **Layout:** sensor and its analog trace on the far side of the PCB from the driver and the buck, with their own ground return to the star point. Sensor board mounts inside the box next to the bulkhead so its tube is a few cm.
- **Firmware, no parts:** tare (zero) the sensor at boot with the plug uninflated, since it's a gauge sensor and room pressure drifts. Treat a reading that falls to zero mid-session as "tube came off", and that's a stop, not "no arousal".
- **The firmware can't deflate.** Inflation and deflation are the bulb in the wearer's hand. The pressure ceiling only alarms and stops the motor. If you ever want the E-stop to dump the plug too, that's a normally-open solenoid valve on the tee (v2, not in the basket).

## 5. Mounting and toy end

| Status | Part | Source | Cost | Notes |
|---|---|---|---|---|
| ❓ | Key-clamp fittings to fix the machine to the [[Scaffold Rig]] | Spares, or buy | ~£5 to £10 each | Or a printed saddle for 33.7mm tube |
| 🛒 | Vac-U-Lock adapter + rod | UK shop | £10 to £15 | Standard toy mount |
| 🖨️ | Carriage-to-rod adapter | Ender | £0 | Design once the rail's carriage is measured |

## Running total

- **Spent:** £76 (motor kit)
- **Still to buy:** about £60 with the JoyNano route, about £90 to £120 with a sealed brick.
- **AliExpress basket so far:** ESP32 DevKitC x2 (~£5, added 13 Dec), pulley, buck, caps, fuse holder, E-stop, level shifter, sensors x2, tube, tee/reducer, Luer bulkhead, PU tube, ADS1115, ferrules, resistors, glands, LEDs + light pipes, pluggable terminals, headers. Roughly £55 with links checked (Luer bulkhead is £9 not £3; pots dropped 9 Dec, terminal breakout dropped, the carrier PCB replaces it). JLC bare boards ~£5 to £10 on top, later.
- **Main components are now complete** (checked 9 Dec): motor/driver, PSU, ESP32 (still to buy, corrected 13 Dec), sensor, plug, rail, mounting. Everything left is small Ali bits or prints.

## Before you hit buy

1. Measure the motor shaft (for the pulley bore) and the rail's belt pitch. Both can wait for the motor to arrive on 14 to 15 Dec, or order a pulley in both bores for an extra £2.
2. Make the PSU call: a sealed brick or a boxed JoyNano.
3. Check the drawer for ferrules, resistors, caps and wire so you don't buy them twice.

## Custom PCB (Rob, 9 Dec): socketed carrier board, decided

Rob's usual method: female headers on the board, modules plug in (or sit on wires to sockets). So this is a **carrier board**, not an all-on-board design. That's a better fit than the WROOM-direct idea I floated first:
- **ESP32 DevKit plugs into female headers.** USB-UART and auto-reset come free, and he pulls it to flash, which also kills the "USB and buck both feeding 5V" problem. Still put a Schottky diode on the board's 5V into the DevKit's 5V pin, so flashing in place can't backfeed. **Buy the DevKit before laying out**: DevKit row spacing varies (25.4mm vs 28mm, 30 vs 38 pin). Measure the real one.
- **Buck module and level shifter also on headers.** Swappable, and the 48V buck layout problem disappears. So the Ali basket keeps the buck module and level shifter after all.
- **NO surface mount (Rob, 9 Dec: "surface mount only" meant the opposite).** Everything through-hole, all hand-soldered: 1/4W axial resistors (divider, ALM pull-up, LED resistors), ceramic disc decoupling caps, a 1N5819 Schottky (DO-41), 5mm LEDs. Bare boards from JLC, no assembly service.
- **Level shifter can be a 74HCT245 DIP-20 in a turned-pin socket** instead of a module: through-hole, socketed, swappable, matches the rest of the board.
- **Off-board connections on pluggable terminal blocks** (Phoenix-style 3.81 or 5.08mm, the green two-part ones), not fixed screw terminals. Pro look, and the whole board unplugs in seconds. JST-XH is fine for the low-current signal stuff (limit switches, sensor).

### Status LEDs
- **Power: one green LED hardwired to the 5V rail**, not driven by the ESP32. If firmware hangs it still tells the truth.
- **Status: 3 PL9823-F5 (5mm through-hole, WS2812-compatible) on one ESP32 pin.** Note PL9823 is RGB order not GRB, set that in the LED library. Any colour, any pattern, one GPIO. Suggested states: armed/enabled, running (pulses with speed), fault (red, from driver ALM or pressure limit), Wi-Fi/remote connected.
- PL9823 wants 5V data: run its data line through a spare level shifter channel (the 74HCT245 has 8, we use 3).
- Mount them **on the PCB**, either under 5mm light pipes or legs left long and bent 90° so the domes poke through the front panel. No LED wiring to the lid.
- Nice touch: an **illuminated E-stop** (the mushroom with a built-in ring LED) wired to show "armed". ~£5 on Ali.

### Enclosure (needs to look professional)
- **My pick: printed body + laser-cut panels.** Body printed on the Ender (220x220 bed, so plan for that; driver is ~118x75x34mm, plenty of room) with bosses and heat-set inserts. Front and rear panels as **3mm black acrylic, cut and engraved on the M1**: labels for every socket and LED. Engraved panels are what make it look bought rather than built.
- Alternative: **aluminium extrusion box** (Hammond 1455-style, cheap Ali clones) with the M1 engraving black-anodised aluminium end panels. More premium feel, less freedom on size.
- **Design the PCB and enclosure together:** KiCad exports STEP, import into Fusion, so the light pipes, terminal blocks and the DevKit's USB port line up with panel cut-outs first time.
- **Driver heat:** the HBS57 runs warm. Vent slots above and below it; consider bolting it to the aluminium panel if going the extrusion route.
- Pro details: panel-mount sockets everywhere (no cables through holes), cable glands for the 3m leads, rubber feet, recessed screws, one consistent font.
- Still: wire v1 on modules in the box first, then lay out the board from the proven wiring.
