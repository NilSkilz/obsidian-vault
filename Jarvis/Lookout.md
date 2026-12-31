# Lookout (phase 1, silent): how it works and how to read it

Built overnight 31 Dec 2026 on Night Shift. Vision and build plan: [[Proactive Jarvis - Vision]]. Rob-private.

## What runs

| Piece | What | Where |
|---|---|---|
| Collector | `Jarvis/bin/lookout-ha.py`: HA websocket, every state_changed. Numeric to 5-min means (hourly carry-forward for quiet sensors), non-numeric stored as transitions. Reconnects with backoff | log `~/.local/state/jarvis-lookout-ha.log` |
| Supervisor | `lookout-supervise.sh`, cron `@reboot` + every 5 min, flock so only one runs. **No systemd user service**: this CT has no user bus/linger and sudo needs a password. To convert, root runs `loginctl enable-linger jarvis` | |
| Backfill | `lookout-backfill.py [days]`, one-off from the HA recorder (ran for 10 days, so baselines were ready on day one). Idempotent | |
| Baselines | `lookout-baseline.py`, nightly 04:10 (`lookout-run.sh baseline`). Median + MAD spread per entity per bucket; tiers hour-of-week (needs 4 weeks), hour-of-day (5 days), all (48 hours), and `away` (only while nobody is home, 6+ hours). Plus state shares and normal run lengths | `lookout.db` |
| Detector | `lookout-detect.py`, every 15 min. Writes generic rows to `observations` (source, key, what, how_unusual 4-10, since, goal, raw JSON). Dedupe: same key not re-recorded for 24h unless 50% more unusual | |
| Digest | `lookout-digest.py` (called by `lookout-run.sh`). Silent: files only | `~/.local/state/lookout/digest/week.md` (ranked last 7 days) and `YYYY-MM-DD.md` |
| Test | `lookout-test.py`: copies the DB, injects a spike, a never-seen state, a long run, an away scenario; checks no phone/family narration | |

DB: `~/.local/state/lookout/lookout.db` (sqlite, WAL). Raw retention 90 days. /home was at 96% disk on 31 Dec, DB was ~9MB for 10 days.

## What it flags (no hand-set thresholds)

1. Numeric: robust z >= 4 vs the finest baseline tier, sustained 30 min, in the same direction.
2. A state this entity has never been in (entities with >30 states are skipped as free text).
3. A state that is rare for this hour (under 2% of that hour, under 0.5% overall).
4. A minority state (open/on/unavailable, under 25% of time) held longer than 2x its p95 and 1.2x its longest past run.
5. Away: while nobody is home, anything outside the away baseline. Never reported alone, only through a combo row: "nobody home since X AND N things look off".

## Privacy

`lookout_lib.PRIVATE_PATTERNS` drops anything phone/watch/location shaped or named for Aimee, Dexter or Logan before it is stored. `person.*` is stored only to compute the aggregate "nobody home" flag and is never narrated.

## Plugging in another signal source

Write rows with `lookout_lib.add_observation(db, source, key, what, how_unusual, since, goal, raw)`. The digest (and later triage + investigator) do not care where it came from.

## Known limits (phase 1)

- Car entities (MG4) dominate the early digest: charging varies by day, hour-of-day baselines cannot tell. Hour-of-week kicks in after 4 weeks.
- Counters (`total_increasing` energy) are skipped, so "washer drew power for 6h" shows only via power sensors.
- Away baseline is thin (about 28 hours at build time), so combos are rare until more away time accumulates.
- Triage model, investigator, taste loop, Telegram: not built. Phase 2 (~7 Jan, after Rob reads a week of digest).
