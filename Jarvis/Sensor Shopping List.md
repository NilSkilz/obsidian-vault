# Sensor shopping list (Lookout's eyes)

Researched 31 Dec 2026 00:40, Rob asked ("I quite like Ikea"). Feeds the sensor-gap section of [[Proactive Jarvis - Vision]]. Everything below is IKEA Matter over Thread, pairs straight into HA via the ZBT-2 (`ha-thread-8fe5`), no DIRIGERA needed. Prices are UK launch prices from late 2025 reports; check the IKEA page on the day.

## What he already has
- 2x GRILLPLATS: dryer (working), ex-washer now "Spare Plug" (fell over under heater load, retired 10 Nov).
- 1x MYGGSPRAY motion (Play Room). 6x KAJPLATS spots.
- 1 humidity sensor, no CO2/PM2.5/leak sensors.

## The list, in priority order

| # | What | Where | Qty | Each | Why |
|---|---|---|---|---|---|
| 1 | ALPSTUGA air quality (CO2, PM2.5, temp, humidity, has a clock display) | Snug (xTool lives there) | 1 | £25 | Laser fumes = safety. PM2.5 catches smoke. No VOC reading, so it won't smell resin/leather fumes specifically, but smoke shows up as PM2.5 fast. |
| 2 | KLIPPBOK water leak | Under kitchen sink, behind washer, shower room, by the oil boiler/heat-pump kit later | 3-4 | £7 | Cheap, silent-until-it-matters. Exactly the kind of thing Lookout should catch. |
| 3 | TIMMERFLOTTE temp + humidity | Lounge, downstairs bedroom/study, shower room, kitchen, each kid's room, garage | 6-7 | £5 | Damp/mould early warning; the Cosy 9 heat pump wants per-room data to tune. Cheapest data per pound on the list. |
| 4 | GRILLPLATS power plug | 3D printer, kids' console | 2 more | ~£10 (check) | Plus move "Spare Plug" to the fridge-freezer (silent-failure alert). |
| 5 | MYGGBETT door/window | Back door, French doors, garage door | 2-3 | £7 | Gives "nobody home and the door's open" context, plus heat-loss detection when heating's on. |
| 6 (optional) | MYGGSPRAY motion | Hall, kitchen | 1-2 | £7 | Occupancy per room makes "normal" much sharper. |

**Core buy (1-4):** roughly £25 + £28 + £35 + £20 = **~£108**. With door sensors and motion: ~£140.

## Gotchas
- **GRILLPLATS is only rated 300 W for motor loads** (13 A resistive). That's why the washer plug died. Don't put one back on the washer. If he wants a wash-done ping, that needs a non-IKEA plug rated for inductive loads (or a CT clamp); IKEA can't do it.
- **Fridge on the Spare Plug:** compressor is a motor too; fine if running draw stays well under 300 W (typical fridge-freezer ~80-150 W running), but watch the start surge for a week.
- **ALPSTUGA reviews are mixed on CO2 drift** (one US review: climbed past 1000 ppm in outside air after a few days). Sanity-check it against an open window in week one; return it if it drifts.
- Stock has been patchy on ALPSTUGA online; Exeter/Bristol stores or click-and-collect.
- Battery sensors are AAA; Thread mesh is strengthened by mains devices (the plugs, the spots), so buy the plugs too, not just sensors.
- Lookout picks up anything new automatically once paired, no code per sensor.

## Status
- 31 Dec 2026: researched. One-shot reminder set for 31 Dec 12:30 so it's mentioned in the day rather than dumped at midnight (Rob's ask).
