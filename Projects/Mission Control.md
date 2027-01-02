# Mission Control

**Jarvis/system monitoring dashboard with terminal/sci-fi aesthetic**

## Overview
- **Repo:** `github-personal:NilSkilz/mission-control` (branch `master`; dev clone at `~/projects/mission-control` on the jarvis LXC)
- **Stack:** Vite + React + Tailwind + Express API
- **Status:** LIVE on Proxmox running the **Tide** family site — CT 112 at `192.168.1.16:3001`, `https://mc.cracky.co.uk` (no basic-auth; **real server-side login**, starter passwords in `Context/Infrastructure.md`). Runs `feature/tide-build`.

> **DEPLOY — read this before touching the app (2026-07-09).** The live site (`cracky.co.uk` / `mc.` / `tide.`) is served by **CT 112 (192.168.1.16)** from **`/opt/mission-control`** via systemd `mission-control.service`, serving the **built** `dist/`. The `~/projects/mission-control` checkout on the jarvis LXC is **only a dev preview (`:3002`)** — editing it does NOT change the live site. To ship: commit + push to `feature/tide-build`, then run **`Jarvis/bin/deploy-tide.sh`** (reaches CT 112 via the Proxmox host with the `proxmox-root` key + `pct exec`, runs `/root/deploy-tide.sh`: pull → `npm run build` → restart service → verify). ~10s. Rob's directive (2026-07-09): **no branches, no PRs — commit straight to `feature/tide-build` and deploy.** (Supersedes the "single Tide PR awaiting review" note below.)
> **Rename (2026-07-09):** the app is now just **"Tide"** everywhere user-facing — browser title, favicon 🌊, header/login/loading wordmark (was "stokeshq"). Server-side `mission_control` identifiers/health keys left as-is (functional, not user-facing).

> **Health tracking (2026-08-04):** parents-only calorie + exercise tracker for weight loss (Rob + Aimee; kids never see it — `parentsOnly` nav + `requireParent` route + API 403s children). Page at `/health`: budget ring (net = eaten minus exercise vs daily target), quick-add food/exercise, today's entries, 7-day net trend, editable target (defaults Rob 1900 / Aimee 1500). Backend: `foodLog` + `exerciseLog` tables, per-user `calorieTarget`, `/api/family/health/{day,food,exercise,target}`. `authGuard` honours an `X-Jarvis-Key` shared secret (in CT 112 `.env` + `~/.config/jarvis/health.env`) so Jarvis logs food/exercise from Telegram on Rob's behalf via `Jarvis/bin/jarvis-health.sh`. Meal nudges: `Jarvis/bin/food-nudge.sh` (cron 14:00 lunch / 20:30 dinner, Rob only, skips if already logged). See auto-memory `project_tide_health_tracking`.

> **Projects page (2026-12-02, Rob's ask):** `/projects` ("projects" in the parent nav, after journal). Rob's shelf of everything he could pick up: grouped by stage (building / planning / idea / paused / live / parked / done), each card has area tag, next step, optional blocker, summary on tap, edit/stage picker. **Per-person private (journal model)**: scoped to the acting parent, Aimee sees her own (empty) list, never Rob's; kids 403. Table `projects`, API `/api/family/projects` (GET/POST/PATCH/DELETE), Jarvis writes with `X-Jarvis-Key` + `X-Jarvis-User: rob` (key in `~/.config/jarvis/health.env`, base `$TIDE_API_BASE/api/family`). Seeded with 23 projects from the vault on 2 Dec. **Keep it current:** when Rob reports progress, a new idea, or parks something, PATCH the stage/nextStep.
>
> **Laser page (2026-12-22, Rob's ask), MOVED OUT same evening:** Rob didn't want it in Tide, so it's now its own site, **Locker** (`~/projects/locker`, https://locker.cracky.co.uk, see Infrastructure). Tide `/laser` just redirects there; nav item and code removed. Original notes: `/laser` (parents-only, nav "laser" after stock). Client-side drawer-cube generator for the Kallax (the Etsy 330mm cube files don't fit the M1 bed): outer W x H x D, rows x cols (optional ratios), finger-jointed carcass, cross-lap shelves/dividers, open back + glue-on back stops (a 330 square back won't fit the 300 bed), one finger-jointed drawer per cell (notch/hole/no pull), kerf + thickness compensation, shelf-pack nesting onto bed-size sheets, DXF (R12 POLYLINE) / SVG per sheet or zipped, plus a test-joint coupon. Geometry in `src/tide/laser/storageGen.js` (pure JS, node-testable); params persist in localStorage. Default depth 290: a 300 part on the 300 bed has zero margin.
> **Stock page (2026-12-22, Rob's ask):** `/stock` ("stock" in the parent nav, after projects). Rob's component inventory: every part in the drawers/bins/bags and where it lives. Search-first (multi-term, client-side), group by type or by place, -/+ qty nudges, `qty` NULL = "some, uncounted", optional `lowAt` warn threshold. **Per-person private** (same model as projects). Table `stockItems` (name, spec, package, category, qty, location, lowAt, source, url, note, projectItemId). API: `GET /stock[?q=]`, `POST /stock`, **`POST /stock/bulk {items:[...]}`** (for photo hauls, per-item failures), `PATCH /stock/:id` (fields, or `{delta:-2}`), `DELETE /stock/:id`. **Drawer codes (22 Dec):** Locker engraves codes (one letter per Kallax cube, Rob 22 Dec: drawers numbered left to right from the top, A1..A8 on a 1x8; next cube is B via the "cube letter" box) in the bottom-left corner of each front. Those codes ARE the stock `location` values, so when Rob fills a drawer, log its contents with location "A3" etc. **I am the data entry:** when Rob photos a bag/bin/drawer, identify the parts, bulk-POST them with the location he names, and flag anything I'm unsure of. When a BOM part is delivered, add it to stock too. **Photo-haul tips (2 Jan 2027, first resistor batch, drawer B10):** tell Rob to lay each bag flat with the tape/strip spread out (easy count), get the value label in shot (blue 1% band resistors are hard to read by colour alone), and fit 3-4 bags per photo to cut message volume. Count generously through overlaps/staggered rows and flag the uncertainty margin per bag rather than pretending to an exact number.
> **Project detail page (2026-12-13, Rob's ask):** `/projects/:id` ("parts & notes →" on an expanded card). Parts list grouped by section, each part `need → ordered → delivered` (tap the chip) or `have`, with guide price (`estCost`) vs what Rob actually `paid` (inline box, he fills it in). Tiles: spent (sum of paid), still to buy (guide prices of `need` parts), all in. Notes log, dated. Tables `projectItems` + `projectNotes` (userId-scoped, same privacy as projects). API: `GET /projects/:id`, `POST/PATCH/DELETE /projects/:id/items[/:itemId]` (accepts backdated `orderedAt`/`deliveredAt`), `POST/PATCH/DELETE /projects/:id/notes[/:noteId]`. Fuck-io seeded with the 33-part BOM on 13 Dec. **When Rob says he's ordered or received a part, or what he paid, PATCH the item.**

> **"us" page — shared agreements (2026-09-09):** `/us` ("us" in the parent nav, journal's neighbour) holds Rob and Aimee's written relationship agreements. **It belongs to BOTH of them equally**: either can add, reword, or remove any agreement, regardless of who added it (page, route and API are role-gated to `parent`, nothing is Rob-only, verified by live API round-trip as `aimee` on 9 Sep). Aimee's Jarvis sessions can and SHOULD act on it for her: since 9 Sep they get dedicated `us` MCP tools (list/add/edit/remove, acting as her) via `Jarvis/bridge/us_mcp.py`, attached by the bridge (her sessions have no Bash and can't read the key, so the raw-API route below is for Rob-side sessions only). Rob-side: `/api/family/enm` (GET/POST/PATCH/DELETE) with `X-Jarvis-Key` (same key as health, CT 112 `.env` + `~/.config/jarvis/health.env`) and `X-Jarvis-User`. **Standing instruction from Rob (9 Sep 2026): an agreement either of them adds is presumed jointly agreed** — they'll have talked first; don't treat an addition by one as unilateral, don't ask the other to confirm. Kids are fully gated out (no nav item, route + API 403). Deliberately labelled "us", not ENM, so the word never appears in nav or URL. Seeded with five rules Rob relayed from the 9 Sep talk: sexting fine when not together, safe sex always, no sleeping in the same bed overnight with someone else, nothing at home, kids and family come first.
>
> **Kinds — hard/soft limits + messy list (added 9 Sep 2026, Rob's ask):** every /us entry now has a `kind`: `agreement` (default), `soft` (soft limit: approach with care, talk first), `hard` (hard limit: absolute no, not negotiable in the moment) or `messy` (messy list: a PERSON neither of them plays with; `text` = the name, `note` = optional context). The page renders the sections in priority order (hard red, soft amber, messy violet), and the add/edit forms have a kind picker. API: `kind` accepted on POST/PATCH `/enm`, validated; pre-existing rows defaulted to `agreement`. The `us` MCP tools (Aimee's sessions) take/return `kind` too — new sessions pick it up automatically since the server is spawned per session. Same shared-ownership rule applies to all kinds, INCLUDING messy-list adds: on by either, presumed jointly agreed; coming OFF any list is a both-agree conversation first.
>
> **Interested list (added 10 Sep 2026, Rob's ask):** fifth kind `interested` (teal): a PERSON one of them has mentioned potential interest in (`text` = the name, `note` = optional context). Unlike the other kinds it also carries `who` = whose interest it is (`rob` or `aimee`, validated against the parent users; defaults to whoever adds it). The page renders it as ONE SECTION WITH TWO COLUMNS (Aimee left, Rob right, by `who`), between the messy list and agreements; the add/edit forms show a "whose interest?" picker when kind is interested. API: `who` accepted on POST/PATCH `/enm`; reclassifying an entry away from interested clears `who`, reclassifying to it defaults `who` sensibly. GET `/enm` now also returns `parents` (username + displayName) for the columns. The `us` MCP tools take `who` too, so "add X to my interested list" works from either side. It's a mentioned-not-actioned list: a name here means it's been said out loud, not that anything is agreed; talking still comes first.
>
> **Couples lane (added 10 Sep 2026, Rob's ask):** `who` on an interested entry also accepts **`both`** — a COUPLE Rob and Aimee might want to play with together (`text` = the couple, e.g. "Luke/Raven"). The page renders `who: both` entries in a full-width "both of us · people we might play with together" lane under the two personal columns (label reworded from "couples" to "people" 10 Sep, Rob's ask), and the "whose interest?" picker has a "both of us" pill. API validates `who` as a parent username or `both`; the `us` MCP tools' `who` enum includes `both` too, so "add X and Y to our couples list" works from either side. Same mentioned-not-actioned rule applies.

> **Tide build (2026-07-03 →):** MC is now the family's home surface (replaces [[Haven]]), Tide design signed off. **Cards 1-10 built** on branch `feature/tide-build` (stacks card 1's SQLite store; the single Tide PR, awaiting Rob's review/merge; not yet deployed to CT 112). Card 11 (hallway display) parked. Built: Tide shell (theme tokens + real-sun day/night crossfade for Crackington Haven, nav, login, sci-fi pages relocated to `/system`), home, chores/wallet/approvals, notes (targeting/pin/expiry/receipts), calendar (ICS backend `server/lib/icsCalendar.js` + `/api/family/calendar`), meals+shopping (16-meal catalogue carried over — the "~200" was aspirational), cinema (real Plex + local film-request approval + Seerr deep link), house (config-driven HA allow-list `src/tide/houseConfig.js`; HA is sparse — only living/snug lights exist), jarvis chat (grounded, no LLM). Design system in `src/tide/tide.css`. **Live preview:** http://192.168.1.11:3002 (LAN) / https://tide.cracky.co.uk (TLS). Still no `gh`/token on the LXC (PR via compare link).

> **Redeploy notes (2026-07-03):** runs the `feature/proxmox-redeploy` branch (PR open) — service health checks moved to per-LXC IPs (env-overridable), Express serves the built frontend on one port, Amplify made optional. The AWS Amplify backend (DynamoDB, family chores/meals data) is STUBBED — those pages fall back to mocks. The repo README/CLAUDE.md still describe the pre-pivot family-dashboard era; trust the code, not the docs. Old-NUC deployment details below are historical.

## Features
- **Environment cards** with sparkline graphs (temp/power/solar)
- **Tesla widget** with charge status for "Timmy"
- **Weather + calendar** integration
- **Service health monitoring** (Plex, Radarr, Sonarr, Overseerr, PM2 services)
- **Network stats** from Dream Machine (devices, uptime, cumulative traffic)
- **Agent control page** (`/agents`) showing sub-agent sessions
- **Animated concentric circles** for "AI thinking" visual

## Design Aesthetic
**Terminal/sci-fi style:**
- `// PREFIX` headers
- Mono fonts
- Blue SVG icons
- No emojis
- Animated thinking circles

## Technical Notes
- **Service health checks** use internal IP (192.168.1.2) not localhost
- **Docker orchestration** via `/home/rob/Projects/docker-compose.yml`
- **Health checks** on `/health` endpoints
- **Credentials** in `/home/rob/Projects/.env`

## Home Assistant Integration
- **Sensors:** `sensor.mission_control_api`, `binary_sensor.mission_control_online`
- **URL:** http://192.168.1.2:3003

## Evolution
### Feb 2026 - System Dashboard Overhaul
**Pivot:** Changed from family dashboard to Jarvis/system monitoring
- Family features moved to [[Haven]]
- Focus on system health and monitoring
- Terminal aesthetic implementation

### Sep 2026 - Jarvis ops page (/ops, parents only)
Rob asked (24 Sep) for a management page showing what Jarvis is running. Live at cracky.co.uk/ops, parents-only route like /health and /journal.

- **Data flow:** the jarvis LXC pushes a JSON snapshot every 10 min (`Jarvis/bin/tide-status.sh`, cron `3-53/10`) to `POST /api/jarvis/status` on CT 112, authenticated with a shared key (`TIDE_STATUS_KEY` in `~/.config/jarvis/tide-status.env` on jarvis, `JARVIS_STATUS_KEY` in `/opt/mission-control/.env` on CT 112). Parents read it via `GET /api/jarvis/status` (bearer token). Route mounts unguarded like /api/auth and does its own checks.
- **Shows:** Claude usage (session / weekly / Fable bars, extra usage, current chat model), all Jarvis cron jobs (name, note, human schedule, next run, disabled state), host vitals (load, memory, disk, uptime), bridge last-active. Page flags the snapshot as stale if it is older than 25 min.
- Snapshot stored at `db/jarvis-status.json` on CT 112 (gitignored, or the deploy script's clean-tree check would abort).

### Oct 2026 - House > car tab (parents only)
Rob asked (13 Oct) for a pretty car/charging/cost/electricity dashboard as a subtab of house. Live at cracky.co.uk/house?tab=car; pill tabs "home / car" on /house, car tab only shown to parents.

- **API:** `GET /api/ha/car` (server/routes/homeAssistant.js), parent-gated server-side (403 for kids), 45s cache. One payload: live MG4 + Pod Point + tariff states from HA, plus daily (35d) and hourly (24h) `change` statistics for `sensor.ev_charging_cost`, Shelly ch2 energy (car), ch1 energy (house import) and ch1 energy_returned (export), pulled over the HA websocket (`recorder/statistics_during_period`, REST has no stats endpoint), and 48h SoC history via REST.
- **Page:** `src/tide/TideCar.jsx`: battery ring with charge-limit tick (pulses while charging), status headline (charging home/away, plugged waiting for 00:30, parked, out), range in miles, home/lock/charge-speed chips + open doors warning; Go tariff strip with now marker and countdown to the next rate; charger now + last session vs night price; car health (top-down tyre pressures, odometer, 12V, temps); spend tiles today/yesterday/week/month; 30-day charging bars (£ / kWh toggle, £ only from 10 Oct tariff start); 24h electricity (car + house up, solar export down); 48h battery step line. Colours validated (#e0703f car, #4a7fd6 house, #3f9d78 export).

## Tags
#project #mission-control #dashboard #monitoring #react #typescript #docker

## Links
- [[Haven]] - Family app (split from Mission Control)
- [[Home Assistant]] - Integration and sensors
- [[Tethered]] - Sister project
- [[Docker]] - Container orchestration
### Dec 2026 - Droid page (/droid, parents only)
Rob asked (6 Dec, from rugby) for the R2 vocaliser on cracky with HCR's buttons. `src/tide/TideDroid.jsx`: Happy/Mad/Sad/Scared LEDs (tap to level 3, combinable), Improv / Canon (HCR's rebuilt film lines, sorted by lit moods), Muse, Electrocute, Again, pitch + speed, Phone/Dome. Server: `/api/family/droid/{tts,canon,dome}` in `server/routes/family.js`, `requireParent`, proxies to droidspeak at `DROIDSPEAK_URL` (default `http://192.168.1.11:3090`) with a param whitelist. The clips are commercial HCR app audio, so this must stay parents-only. Detail in [[R2-D2 Build]].
