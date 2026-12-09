# Fuck-io BOM

Started 9 Dec 2026. The one list for the whole build: machine, controller, plug. Rob is holding the AliExpress order until this is complete, so everything lands in one parcel. Part of [[Fuck-io]]; plug detail in [[Fuck-io Edge-o-Matic Build]].

**Status key:** ✅ ordered/have · 🛒 to buy · ❓ check first · 🖨️ print

Prices are what was checked on 9 Dec, or a rough guide marked "~". Check them before you buy.

## 1. Motion

| Status | Part | Source | Cost | Notes |
|---|---|---|---|---|
| ✅ | HBS57 driver + 57HBS36 3.6Nm closed-loop stepper, 3m motor and encoder leads | Amazon [B0HGRDYRM4](https://www.amazon.co.uk/dp/B0HGRDYRM4) | £76 | Ordered 9 Dec, due 14 to 15 Dec |
| ✅ | ~50cm belt-driven linear stage (rail, carriage, belt, idler, endstop) | Have (2021 salvage) | £0 | Still needs the wiggle test and a belt pitch check |
| ❓🛒 | Motor pulley, **20T GT2, bore to match the motor shaft** | AliExpress | ~£2 | Measure the 57HBS36 shaft when it arrives (usually 8mm, sometimes 6.35mm). Only GT2 if the rail's belt is GT2 (2mm tooth-to-tooth) |
| 🖨️ | NEMA23 motor mount plate for the rail | Ender | £0 | Only if the rail's existing mount is NEMA17-sized |
| ❓ | MGN12H 500mm rail + carriage | Wishlist, ON HOLD | ~£20 | Only if the salvaged carriage fails the wiggle test |

## 2. Power

| Status | Part | Source | Cost | Notes |
|---|---|---|---|---|
| 🛒 | **48V PSU.** Pick: a sealed 48V 5A brick. Fallback: JoyNano 48V 10A | Brick: RS/Farnell. JoyNano: Amazon [B075ZTWZQJ](https://www.amazon.co.uk/dp/B075ZTWZQJ) | £50 to £80 / £29.99 | Decision still open (see the PSU section in [[Fuck-io]]). If you go JoyNano, add the three rows below it |
| 🛒 | (JoyNano only) Fused IEC C14 inlet with switch | AliExpress | ~£2 | Covers the bare mains terminals |
| 🛒 | (JoyNano only) Project box big enough for the PSU | AliExpress | ~£5 | Or print one |
| 🛒 | Bulk cap, 1000µF **63V or higher**, across the driver's power input | AliExpress | ~£2 for a pack | Soaks up back-EMF when the motor brakes hard |
| 🛒 | **Buck converter 48V to 5V**, rated for **60V input or more** (XL7015 or LM2596**HV** module) | AliExpress | ~£2 | Powers the ESP32 and the sensor from the one PSU. A plain LM2596 tops out at 40V and will pop on 48V |
| 🛒 | Inline fuse holder + 5A fuse, DC side | AliExpress | ~£2 | |
| ❓🛒 | **Panel DC power socket** on the enclosure, so the brick unplugs | Match the brick's plug | ~£3 | Decided 9 Dec. If the brick has a 4-pin DIN plug, buy the matching DIN panel socket (no cutting). Otherwise cut the plug and fit a GX16-2 or XT60 panel pair. **Not a 5.5mm barrel jack:** most are rated 3 to 5A, too marginal at 48V. Plug the DC in first, then switch on at the wall: hot-plugging 48V into the 1000µF cap sparks the contacts |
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
| ✅ | ESP32 DevKit (WROOM-32) | Have | £0 | Sensor must sit on an ADC1 pin (GPIO 34) |
| 🛒 | **E-stop mushroom button, latching, NC** | AliExpress | ~£3 | Non-negotiable. Wire it to the driver's ENABLE input, not the ESP32 |
| ❓🛒 | Level shifter for STEP/DIR/ENA (74HCT245 or a 4-channel module) | AliExpress | ~£1 | The HBS57's inputs are opto-isolated and usually want 5V signals. The ESP32 puts out 3.3V, which may or may not trigger them reliably. Cheap insurance, so buy it |
| 🛒 | **Second limit switch** (microswitch) at the body end of the rail | AliExpress | ~£1 for a pack | The salvage rail has one endstop, for homing. This one is the hard stop if the firmware ever gets the depth wrong. Goes to an ESP32 input |
| 🛒 | **2 x 10k pots + knobs** on the enclosure: max speed, max depth | AliExpress | ~£2 | The safety rule says the person on the machine sets the limits and the remote can't raise them. Physical knobs make that literally true: firmware clamps every remote command to these |
| 🛒 | ESP32 DevKit screw-terminal breakout board | AliExpress | ~£3 | Wires screw in instead of Dupont leads shaking loose mid-session. Check it matches the DevKit's pin width (30 vs 38 pin) |
| 🛒 | Cable glands (PG7/PG9) | AliExpress | ~£2 for a pack | Strain relief where the 3m motor and encoder leads enter the box |
| — | Driver ALM (alarm) output → ESP32 input | Wire + a pull-up | £0 | So the firmware knows when the driver faults (position error) and stops cleanly instead of carrying on blind |
| 🛒 | Enclosure for driver + ESP32 + buck | AliExpress or print | ~£5 to £10 | Panel holes for the motor plug, encoder DB9, E-stop and power in |
| 🛒 | Ferrules + crimper, hookup wire | AliExpress | ~£8 | Skip whatever's already in the drawer |

## 4. Plug (sensing)

| Status | Part | Source | Cost | Notes |
|---|---|---|---|---|
| 🛒 | **XGZP6847A 0 to 40kPa analog breakout, x2** | AliExpress 1005006297405668 | ~£3.60 | Checked 9 Dec. Run it off 5V. One unit is 99p on the new-shopper deal, the spare is ~£2.60 |
| 🛒 | Resistors for the 2:1 divider (10k x2) + 0.1µF cap | AliExpress, or the drawer | ~£1 | Brings the sensor's 4.5V max down to under 2.3V for GPIO 34 |
| 🛒 | Silicone tube, **2 to 3mm bore** (sensor barb) | AliExpress | ~£2 | Get 1m |
| ❓🛒 | Barbed tee + reducer to match the plug's own hose | AliExpress | ~£2 | Measure the plug's tube once you have it. It's often 4mm or more |
| 🛒 | **Inflatable plug with a squeeze bulb and release valve** | UK shop (not Ali, for body safety) | £15 to £35 | Must have the bulb: it's both the pump and the manual deflate |

## 5. Mounting and toy end

| Status | Part | Source | Cost | Notes |
|---|---|---|---|---|
| ❓ | Key-clamp fittings to fix the machine to the [[Scaffold Rig]] | Spares, or buy | ~£5 to £10 each | Or a printed saddle for 33.7mm tube |
| 🛒 | Vac-U-Lock adapter + rod | UK shop | £10 to £15 | Standard toy mount |
| 🖨️ | Carriage-to-rod adapter | Ender | £0 | Design once the rail's carriage is measured |

## Running total

- **Spent:** £76 (motor kit)
- **Still to buy:** about £60 with the JoyNano route, about £90 to £120 with a sealed brick.
- **AliExpress basket so far:** pulley, buck, caps, fuse holder, E-stop, level shifter, sensors x2, tube, tee/reducer, ferrules, resistors, limit switches, pots, terminal breakout, glands. Roughly £33.
- **Main components are now complete** (checked 9 Dec): motor/driver, PSU, ESP32, sensor, plug, rail, mounting. Everything left is small Ali bits or prints.

## Before you hit buy

1. Measure the motor shaft (for the pulley bore) and the rail's belt pitch. Both can wait for the motor to arrive on 14 to 15 Dec, or order a pulley in both bores for an extra £2.
2. Make the PSU call: a sealed brick or a boxed JoyNano.
3. Check the drawer for ferrules, resistors, caps and wire so you don't buy them twice.

## Custom PCB (Rob, 9 Dec): SMD-only controller board, in consideration

If it goes ahead, these rows come OFF the Ali basket because they move onto the board: buck module (becomes an on-board 60V+ buck IC), level shifter module (74HCT245 or similar SMD), divider resistors + cap, ESP32 screw-terminal breakout. Decide before placing the Ali order.
- ESP32: solder a WROOM-32E module directly (SMD castellated) rather than socketing the DevKit; keeps the known StrokeEngine target. Needs a USB-UART + auto-reset circuit or a header for flashing, plus the "USB and buck don't both feed 5V" rule designed in (diode or jumper).
- Not everything can be SMD: power/motor/encoder connectors, E-stop, pots and the limit switches live off-board on cables. Either accept a few through-hole connectors (JLC assembles THT too) or use SMD-footprint terminal blocks.
- Sensor: check whether the XGZP6847A comes in a board-mount package with a port that suits a tube; if not, keep the breakout on a 3-pin header.
- My steer: wire v1 on modules in the box to prove the circuit, then spin the PCB from a known-good schematic. Saves a respin.
