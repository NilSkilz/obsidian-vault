# Proactive Jarvis: Vision

Started 31 Dec 2026, 00:01, Rob watching *Dependant*. Rob-private (lives under `Jarvis/`).

Rob: "how do we get you to react to stuff we've not thought of yet? To be proper intelligent." Then: "there's more to it than reading house data. Acting semi-autonomously to solve problems... I dunno quite what I want, but if we could put our finger on it, it would be awesome."

## The finger on it

Today I'm reactive: a message or a cron wakes me, and each cron only looks at what it was told to. The thing Rob wants is **standing goals plus open eyes**: I hold a short list of things I'm trying to keep good for him (house, health, money, projects, mood) and I notice anything that moves one of them, including things nobody wrote a rule for.

Three layers, same engine:

| Layer | Notices | Does |
|---|---|---|
| **House** | sensor readings off their learned normal | fix it if it's mine, tell Rob if he'd want to know |
| **Life** | patterns across mood/sleep/food/calendar/chat | suggests a real thing (a group, a course, a walk, a build), once, gently |
| **Wants** | things Rob said he wants or is building | watches prices, finds parts, proposes the next project |

## Engine (all three layers)

1. **Signals in:** HA websocket (every state change), Tide mood/health/finances, calendar, chat recall index, Todoist Wishlist, Tide projects + stock, email.
2. **Learn normal** per signal (hour-of-week baselines for the house, rolling 14-day baselines for mood/sleep/spend).
3. **Cheap triage** every 15 min: script computes deviations, only spends a model call if something moved.
4. **Wake the real me** with an open brief: what's going on, is it mine to fix, would Rob want to know.
5. **Taste loop:** every proactive message gets a useful / shut up reaction, which tunes the bar.

Guardrails: one dial (opener.conf style), no repeats of unchanged state, never on a bad night, silent-mode week before anything pings.

## Sensor gaps (what the house can't see yet, 31 Dec 2026)

HA today: 235 sensors but only 6 temperature, **1 humidity**, 1 motion (Play Room), 6 doors, 4 windows, 9 power, **zero air quality, zero leak, zero CO2**. Most appliances unmetered. Ranked by value:

1. **4x IKEA GRILLPLATS power plugs** (agreed 2 Nov, never bought): fridge-freezer (silent-failure alert), washer (done ping, check 13A rating), 3D printer, kids' console. Cheapest, most new signal.
2. **CO2 + PM2.5 in the snug/workshop** (Aqara/IKEA VINDSTYRKA-class, or an Apollo AIR-1 ESPHome): the xTool M1 lives in the snug and diode-lasering ply/acrylic/leather makes fumes. This one is a safety sensor, not a gadget.
3. **Temp + humidity in every room** (IKEA TIMMERFLOTTE, Matter/Thread, cheap): damp/mould early warning, and the heat pump (Cosy 9) needs per-room data to tune.
4. **Leak sensors** under the sinks, washer, boiler/oil tank: a cheap alert that saves an expensive floor.
5. **Bedroom CO2:** sleep quality, ties into the CPAP/apnoea thread.
6. **Motion in the hallway + kitchen:** occupancy for "nobody's home but X is happening" logic.
7. **Oil tank level** (until the heat pump replaces it): no more surprise empty tank.

## Life layer examples (Rob's own)

- He's been low: suggest a talking group or a mindfulness course. Real option found 31 Dec: **Andy's Man Club Launceston**, Mondays 7-9pm, The Orchard Centre, free, peer-led, no booking (not on bank holidays). Okehampton runs Mondays too.
- **xTool M1 air assist on sale:** price watch on the Wishlist items, ping only at a genuine low.
- **Suggest projects off the bat:** mine Tide stock + projects + Inspiration Log for "you have 80% of the parts for X".

## Status

- Phase 1 (house anomaly, silent mode) queued on Night Shift: https://trello.com/c/KcbHj1Zo
- Phases 2+ (life layer, wants layer) not started. Price watch is the easiest next win.
