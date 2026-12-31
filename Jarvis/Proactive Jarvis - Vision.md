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

- Phase 1 (house anomaly, silent mode) **BUILT 31 Dec 2026** on Night Shift, running since 01:41. How it works and how to read it: [[Lookout]]. Digest: `~/.local/state/lookout/digest/week.md`. Card: https://trello.com/c/KcbHj1Zo
- Phases 2+ planned in "How: the build plan" below (31 Dec). Price watch is the easiest next win.

## How: the build plan (31 Dec 2026, 00:20)

Working name: **Lookout** (coastguard on the cliff, fits the Crackington naming). One system, not a pile of crons.

### The trick

A cron is a rule per problem: someone has to imagine the problem first. Lookout is fixed plumbing (collect everything, learn normal, judge) with the *open* part at the end: a judgement call made against standing goals. Things nobody thought of get caught three ways:
1. **Any signal** going weird against its own normal, rule or no rule.
2. **The investigator** gets an open brief and every tool, so it can join dots across systems ("solar's down, but it's sunny, and the inverter went offline at 11:02").
3. **The weekly think**, which looks across all the layers at once (mood dipping + sleep short + spend up + no builds for 3 weeks).

### Pipeline

```
signals ──> lookout.db ──> baselines ──> observations ──> triage ──> investigator ──> Rob (rarely)
                                                             │              │
                                                         taste.md  <── 👍 / 👎 replies
```

1. **Collectors** (write to `~/.local/state/lookout/lookout.db`, sqlite):
   - `lookout-ha.py`: systemd user service on the HA websocket, every `state_changed`, numeric values downsampled to 5 min. Live, zero polling.
   - `lookout-poll.py` hourly: Tide mood/health/sleep/finances, calendar, Todoist, Tide projects + stock, email-check verdicts, EV, GlitchTip, infra (pct/qm/df).
   - Existing crons become **signal sources** over time instead of each one deciding to ping on its own.
2. **Baselines** (nightly): per entity, hour-of-week median + spread; never-seen-before states; normal combinations (who's home vs doors vs power). Life signals get a rolling 14-day baseline. No hand-set thresholds.
3. **Observations**: a detector turns deviations into structured rows: `what, how unusual, since when, which goal it touches, raw values`. Same schema for every layer, so new signals plug in without new code.
4. **Triage** every 15 min, shell-gated: no new observations, nothing runs, costs nothing. Otherwise a cheap model (gpt-mini, via ai-ask.py) reads the observations + `Goals.md` + `taste.md` and scores each one: ignore / log / investigate.
5. **Investigator**: a full Jarvis run (`claude -p`, tools, vault) with an open brief: work out what's actually going on, fix it if it's in remit, tell Rob only if he'd want to know, write what it found to the day's log. Capped at a few runs a day.
6. **Taste loop**: every Lookout message ends with 👍 / 👎 (a reply or reaction). Verdicts go into `taste.md` with the reason, and triage reads it. Rob tunes the signal level by reacting, never by editing config.

### Goals.md (the standing brief)

Each goal: what good looks like, which signals feed it, what I'm allowed to do alone, what needs Rob. Draft goals:

| Goal | Good looks like | Mine to do alone | Needs Rob |
|---|---|---|---|
| House healthy | temps/humidity/power in normal range, nothing left on, nothing leaking | restart services, kick wifi clients, turn off a forgotten plug, chase deliveries | anything physical, anything costing money |
| Infra up | every CT/VM running, disks fine, crons alive | fix and retry (already standing) | hardware, F1 |
| Rob OK | mood/sleep/food steady, making things | one gentle suggestion per dip, logged in Curiosity/Callbacks style | never pushed, never on a bad night |
| Money steady | spend near baseline | flag with the rows, never a total from a matcher | everything else |
| Wants + projects | Wishlist at a real low, projects moving | watch prices, check stock vs a build's parts, draft a project idea | buying |

### Layers, concretely

- **House:** the HA collector does nearly all of it. New sensors (CO2, leak, plugs) get picked up automatically the day they're paired: no new code, which is the point.
- **Wants:** `lookout-prices.py` daily on the Todoist Wishlist + Tide projects parts. Keeps a price history per item and only raises an observation at a genuine low (below its 90-day minimum, or a real sale, not "was £999"). Plus a weekly **project matcher**: Tide stock vs Inspiration Log + projects shelf: "you've got 80% of the parts for X".
- **Life:** two parts.
  - **Options shelf** (`Jarvis/Lookout/Options.md`): real local things with their schedules, built up in advance: Andy's Man Club Launceston (Mon 7-9pm), Okehampton (Mon), other groups, walks, mindfulness sessions, rope/scene socials, workshop nights. Researched once, refreshed monthly, so the option is ready when the moment comes.
  - **Right-moment match** (Rob, 31 Dec 00:2x: "if I'm down on a Friday and there's one that night, that's the time to suggest it"): when a low shows up (Tide mood, or how he sounds in chat), check the shelf for something *today or tomorrow* he could actually get to. If there's a match, offer it once, in one line, with the time and place. If nothing fits the moment, say nothing: a suggestion for next Monday when he's low on a Friday is noise.
  - **Weekly think** (Sunday evening, quiet-jobs slot) stays for the slow patterns only (sleep short for weeks, no builds for a month) and for restocking the shelf. It never delivers the mood suggestions itself.
  - Rules carried over: land it once, never pushed on a really bad night, unanswered = dropped.

### Guardrails

- One dial in `~/.config/lookout.conf`: off / silent / quiet (max 1 ping a day) / normal (max 3). Says "fewer" means turn it down, permanently.
- No repeat pings on unchanged state. No automating over an open fault. Quiet hours go to tg-outbox until 08:00, unless it's an actual emergency (leak, CO2, smoke, cooker on while out).
- Privacy: Lookout lives Rob-side. No narrating Aimee's or the kids' movements beyond what HA already shows, and the life layer is about Rob only.
- Budget: triage costs pennies; investigator runs capped per day; the whole thing added to cron-health's JOBS table so it can't die silently.

### Phases

| # | When | What | Rob's part |
|---|---|---|---|
| 1 | Tonight (Night Shift) | HA collector + baselines + silent digest to a file | nothing |
| 2 | ~7 Jan | Read a week of "would have flagged", incl. Storm Eric night. Turn on triage + investigator at "quiet" with 👍/👎 | read the list, 10 min |
| 3 | Jan | Goals.md finalised, price watch (air assist first), project matcher | edit the goals draft |
| 4 | Jan/Feb | Life layer: options shelf + right-moment match, then the weekly think | nothing, just react |
| 5 | Whenever bought | Sensors: GRILLPLATS plugs, snug CO2/PM2.5, room temp/humidity, leak | buy + pair them |
| 6 | Feb+ | Fold existing crons (cooker guard, EV watch, email check) into Lookout as signals | nothing |

Success test after a month: Lookout has told Rob at least one thing he's glad to know that no rule existed for, and he hasn't once said "shut up".

Full researched shopping list (IKEA, priced): [[Sensor Shopping List]] (31 Dec 2026).
