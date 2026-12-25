# Technical Lessons Learned

**Key insights from development and system administration work**

> **Note (2026-07-02):** The development lessons here (TypeScript, git flow, Thread/Matter, browser sandboxing, cron executable bit) remain valid. Some infra items predate the Proxmox rebuild and reference the retired NUC/OpenClaw/Docker stack — treat those as historical. Current infra lives in `Context/Infrastructure.md`.

## Fusion 360 add-in scripts need a matching .manifest file, and an API script ≠ a verified model (2026-10-06, Huer mount)

A Fusion Scripts-and-Add-Ins script only shows up if it sits in its own folder with a `.manifest` file next to it, and the folder, the `.py` and the `.manifest` must all share the same name (`fusion_touchline_mount/fusion_touchline_mount.py` + `.manifest`). Point the "+" picker at the folder, not a loose `.py`, or it won't appear in My Scripts.

Separately: generating a Fusion API script and smoke-testing its build123d/headless twin (STEP/STL export looks right) is not the same as the script working *in Fusion*. Rob ran it and the resulting model was wrong ("looked rubbish") despite the exported geometry checking out offline. Treat a Fusion API script as unverified until Rob has actually run it in Fusion and eyeballed the result.

## Local cutout scripts don't cut it for photo edits; point Rob at Gemini instead (2026-11-29)

Rob tried the local rembg+OpenCV background-cutout/restyle pipeline on a real photo and called it out as not great. For actual photo editing (background removal/restyle, mood/colour work), the better free option is Google Gemini ("Nano Banana"): prompt-driven edits in a browser, keeps the subject looking like themselves, ~20 free images/day, can iterate in the same chat. Two caveats to flag when suggesting it: content filters are twitchy on rope/skin and may refuse or over-sanitise; and uploads go to Google and can be used for training on the free tier, so think twice before sending anything identifiable. If Gemini refuses, Photopea (browser Photoshop clone, free, no AI filter) or Canva's background remover are the fallback. Don't reach for a local rembg/OpenCV script as the first move on a real edit Rob cares about.

## Chrome auto-translate crashes React's removeChild, and it looks like your bug (2026-10-03, Tethered)

GlitchTip flagged `NotFoundError: removeChild`, 5 hits in 10 minutes, one Android Chrome user (Spanish locale, Peru) hitting the sign-in modal. Looked like a modal-switching bug in Tethered's own code. It wasn't: Chrome's page-translate feature wraps text nodes in `<font>` tags behind React's back, so when React goes to remove a node it moved, the DOM has already changed under it (facebook/react#11538). Any English-site user with a non-English browser locale can trigger this on any view transition, not just this modal.

Fix is a one-time guard on `removeChild`/`insertBefore` that no-ops when the node isn't actually a child, installed in `src/utils/domTranslateGuard.ts` before first render. Rule: a `removeChild`/`insertBefore` crash tied to a non-English locale is translate-extension interference, not app logic, check the breadcrumb locale before debugging the component.

## System Infrastructure

### LVM Thin Pools Fill Silently and Pause VMs
**Problem:** `pve/data` thin pool hit 100% (2026-07-03): HAOS VM paused in io-error state, LXCs (Plex, Sonarr) took ext4 write errors. Root cause: LXC disks on lvmthin never TRIM, so deleted blocks stay allocated and the pool only ever grows. The 32G jarvis CT alone held 29G of reclaimable blocks.  
**Solution:** `pct fstrim <id>` on every CT reclaimed 100% → 64% in one pass. `qm resume` un-paused the VM cleanly. Prevention: weekly `/etc/cron.weekly/pct-fstrim` on the host + heartbeat checks Data% and alerts over 85%.  
**Result:** Full outage recovered in minutes with no data loss; pool now self-maintains  
**Date:** 2026-07-03

### UniFi Won't Reserve a Fixed IP a Container Only Ever Held via Proxmox Static
**Problem:** New CT (GlitchTip, CT 106) was given a Proxmox static IP (`.20`) from birth and never did DHCP. Trying to add the belt-and-braces DM reservation (`PUT/POST rest/user … use_fixedip,fixed_ip,network_id`) kept failing with `api.err.InvalidFixedIP` — even with the CT stopped and after `forget-sta`. UniFi keeps a sticky `IP ↔ MAC` client mapping for a wired host it has seen, and refuses to convert an address the client is "already at" (outside DHCP) into a fixed reservation. Distinct error from `api.err.FixedIpAlreadyUsedByClient` (that one = a *different* live client holds the IP).  
**Solution:** Break the catch-22 by giving the MAC a real DHCP lease first: `pct set <id> -net0 …,ip=dhcp`, start, let it lease a pool IP, then reserve **that** IP (reserving a client's current lease is the textbook flow → `rc:ok`). Then set the Proxmox static back to the reserved IP. Net result: the CT lands on whatever DHCP handed out (here `.62`, not the tidy `.20` I wanted), static + reservation both pinned. Diagnostic that localises it fast: try reserving a few IPs — `InvalidFixedIP` = the target is stuck to your own MAC; `FixedIpAlreadyUsedByClient` = someone else is live on it; `rc:ok` = free and reservable.  
**Result:** Reservation created cleanly on `.62`; don't burn an hour fighting the original number — reserve the lease and move on.  
**Date:** 2026-07-17

### Auth "Disabled for Local Addresses" Is Meaningless Behind a Same-LAN Reverse Proxy
**Problem:** Sonarr/Radarr/Prowlarr with auth "disabled for local addresses" were login-free from the INTERNET once proxied, because the proxy's LAN IP is the client and X-Forwarded-For is not trusted  
**Solution:** Flip to auth-required-everywhere before exposing; always spoof-test with `curl -H "X-Forwarded-For: 8.8.8.8" https://host/` and expect a login wall  
**Result:** Caught before anyone found it; SABnzbd (no auth at all) got credentials the same way  
**Date:** 2026-07-03

### System Cron Over Agent-Managed Scheduling
**Problem:** Agent-/daemon-managed scheduling was unreliable for critical tasks (they die with the session/container)  
**Solution:** Use the host's own crontab/systemd timers for anything that must run regardless of whether an agent is up  
**Result:** Much better reliability for DDNS updates, monitoring, autonomous work  
**Date:** Early 2026 (learned on the old OpenClaw/hermit stack; principle still applies)

### Docker Container Limitations
**Problem:** Dev subagent can't access host filesystem (Docker sandbox)  
**Impact:** Manual migration required for [[Haven]] family features  
**Lesson:** Plan for container filesystem limitations in agent delegation  
**Project:** [[Haven]] development

### Browser Sandboxing Issues
**Problem:** Browser sandboxing blocks iframe + `srcDoc` for HTML rendering  
**Solution:** Serve HTML files directly instead of inline content  
**Context:** [[Mission Control]] dashboard development  
**Date:** Feb 2026

## Home Automation

### Thread/Matter Commissioning
**Problem:** Docker containers can't access BLE for Thread device pairing  
**Solution:** Use HA Companion app on phone for commissioning  
**Requirements:** IPv6 forwarding enabled (`net.ipv6.conf.all.forwarding=1`)  
**Troubleshooting:** Restart OTBR if "NoBufs" errors appear  
**Status:** Working as of Mar 2026  
**Devices:** IKEA KAJPLATS bulbs, BILRESA switch paired successfully  
**Note:** BILRESA scroll wheel not fully exposed in Matter yet (button works)

### Matter Installation Complexity
**Alternative considered:** Native Python Matter Server install  
**Assessment:** Possible but complex and still has issues  
**Decision:** Stick with OTBR approach for stability

## AI/LLM Strategy

### Model Usage Optimization
**Strategy:** Tiered approach - Haiku → Sonnet → Opus based on complexity  
**Problem:** llama-free rate-limited frequently  
**Solution:** Always have Sonnet fallback available  
**Goal:** Maximize subscription value without exceeding limits  
**Date:** Feb 2026

### Reddit Engagement Formatting
**Critical finding:** Double `\n\n` line breaks required for proper paragraphs  
**Editor preference:** Markdown mode over Rich Text for clean formatting  
**Style:** Avoid AI language ("I understand", diplomatic hedging)  
**Credibility:** Personal anecdotes add authenticity

## Development Workflows

### TypeScript Quality Control
**Mandate:** Always run `npx tsc --noEmit` before committing  
**Reason:** No TS errors in PRs  
**Process:** Create branches off `develop`, push, create PRs  
**Rule:** Don't merge - [[Rob]] handles releases  
**Amplify:** Ask Rob to link branch first for deployments

### Git Branch Management
**Standard:** Feature branches off `develop`  
**PR process:** Always create PRs for review  
**Testing:** Everything should be well-tested before PR  
**Code quality:** Clean code, proper error handling

### A Commit Is Not Live Until the Process Restarts
**Learned:** 2026-08-28, the Aimee first-contact incident
**What happened:** I built the per-person bridge allowlist (first-contact flow, separate threads, family prompt), committed and pushed it, and told Rob it was done. Aimee messaged two minutes before the bridge actually restarted onto the new code, so the old wide-open bridge answered her as if she were Rob, with full tools and Rob's conversation buffer. Nothing sensitive came out, purely by luck of the question she asked.
**Rule:** for anything running as a long-lived process (the bridge, cron wrappers, daemons), "committed and pushed" is not "live". Restart in the same breath as the commit, and only then say it's done. If the restart has to wait (the bridge can't be bounced mid-reply), say explicitly that it goes live in N seconds rather than reporting it as finished.
**Wider version:** the gap between deploying and reporting is where the incident lives. Close the gap or name it.
**Corollary (2026-09-01):** the restart also eats the reply. A run that restarts the bridge as part of its own work usually dies before it can report, so the *next* run inherits a half-story. On 1 Sept that produced a flatly wrong message to Rob ("that job ran past 15 min so I stopped it") when the build had in fact finished, committed and pushed. Rule: before reporting a previous run as failed or abandoned, check the actual state (git log, files on disk, service status). Absence of a completion message is not evidence of failure when a restart was involved.
**Corollary (2026-09-07):** same pattern, no restart needed to trigger it — the Tide videos retheme job hit the ~15-min turn wall and got cut off mid-report, even though the work (retheme, thumbnails, System tab link) had fully landed. Confirms the rule generalises to any long single-turn job, not just ones that restart a process. On the "should I use long-lived subagents for this" question Rob asked in response: subagents die with the parent run, so they only buy parallelism inside one turn, not a way past the wall-clock limit. For a job that's genuinely going to run long, the right shape is a detached process (nohup, writing to a log file) fired and left running, with the reply sent immediately and the log checked on the next message, rather than trying to hold the work inside one turn.

**Corollary 2 (2026-09-13), the detached process is not the whole answer:** first real use of the nohup shape was the saline pump OTA watcher, a script that swept the LAN every 45s waiting for the ESP32 to be powered on, pushed the firmware, then Telegrammed Rob. It did the hard part perfectly (found the board at 15:07, flashed it) and then got killed with the session mid-run, before the confirmation message. So the board was on the new firmware and Rob had no idea; he asked me to retry a job that was already done. **A detached process can do the work, but anything whose entire value is "and then tell Rob" has to live somewhere that outlives the session, i.e. cron.** Second habit that falls out of this: before re-running any job Rob asks you to retry, go and ask the *end state* whether it's already done (the device's own `/status`, git log, the live bundle). Cheap check, and here it was the whole answer.

## Community Building

### Reddit Engagement Strategy
**Effective approach:** 90% helpful advice, 10% natural product mentions  
**Timing:** First comments on posts get better engagement  
**Credibility:** Build through expertise sharing before any promotion  
**Quality over quantity:** Better to be genuinely helpful than frequent

### Growth Strategy Insights
**Effective:** Munch organizers > influencers (trusted community gatekeepers)  
**Reason:** Less pitch fatigue, more authentic trust relationships  
**Geographic approach:** Cornwall/Devon → Bristol → expand  
**FetLife tactics:** Auto-accept requests, RSVP "interested", join safety groups

### Content Creation
**Focus:** Safety-first positioning for [[Tethered]]  
**Success:** Fire play guide completed and well-received  
**Approach:** Educational content builds credibility for product mentions

## Memory Organization

### Documentation Cleanup
**Problem:** Duplicate session logs, scattered information  
**Solution:** Consolidated documentation structure  
**Result:** Better searchability and reduced redundancy  
**Date:** Feb 15, 2026  
**Migration:** To [[Obsidian]] vault structure (Mar 2026)

### Raw search layer under the vault (Dec 2026)
**Decision (6 Dec 2026):** Keep the markdown vault as the primary memory (Rob reads it, Aimee shares it, privacy is just folder walls) rather than moving it to SQL. Add a second, raw layer underneath instead: one SQLite file with full-text search (FTS5) over the bridge chat log and full session transcripts, verbatim, queried via `jarvis-recall "query"`.
**Why:** a study Rob showed me found that summarising memory as you write it loses detail, and a strong model does better searching the raw record than trusting its own tidied notes.
**Consequence:** daily logs are a journal for Rob, not my memory — when I need "what did we decide about X", search the raw record first and stop trusting my own summary of it.
**Privacy:** the index sits outside the vault, is never committed, and must go in Aimee's sandbox hide list (it holds everything said to me, private stuff included).
**Status:** build queued for night shift via Trello card OAWB3oZL (approved by Rob 6 Dec).

## Infrastructure Monitoring

### Service Health Checks
**Best practice:** Use the service's actual internal LAN IP, not `localhost`  
**Context:** [[Mission Control]] dashboard monitoring  
**Reason:** `localhost` inside a container resolves to the container, not the host/other services; the real internal IP is reliable for cross-host checks

### System Reliability
**DDNS:** Every 5 min with fallback IP sources  
**PodPoint monitoring:** Direct Telegram alerts for reliability  
**Overnight work:** System cron more reliable than OpenClaw cron

### Cron Direct-Exec Needs the Executable Bit
**Problem:** Host cron DDNS line never actually ran — `*/5 * * * * /path/cloudflare-ddns.sh` fired on schedule (journal confirmed `(rob) CMD`) but the script died instantly with EACCES (exit 126) before it could log anything. Script was mode 644 (no `+x`). Symptom: empty DDNS log with multi-day gaps despite a healthy cron daemon (pid 589) and a correctly-installed crontab.  
**Why it hid:** Cron invokes the script *directly*, which requires the executable bit. Testing with `bash script.sh` runs fine *without* `+x`, so "verified working for cron" checks missed it.  
**Solution:** `chmod +x` the script (or change the cron line to `bash /path/script.sh`).  
**Result:** Host cron DDNS now runs every 5 min independently of any agent session — closes the stale-DNS outage where `*.cracky.co.uk` went dead because coverage relied on an in-container watch that died with the session.  
**Date:** Jun 19, 2026

### Never Pass a bcrypt Hash on a Shell Command Line
**Problem:** Resetting the Uptime Kuma admin password by generating a bcrypt hash and passing it into a remote `sqlite3 ... "UPDATE user SET password='$HASH'"` failed silently. The stored value looked plausible (`$2a$10$...`) but login always returned "Incorrect username or password", even though `bcrypt.compareSync` against the stored hash returned `true` in isolation.  
**Why it hid:** A bcrypt hash contains multiple `$` sequences (`$2a$10$...`). Sent through `ssh host "..."` (and again through `pct exec`/`docker exec`), the *remote* shell performs variable expansion on `$2a`, `$10`, etc. before sqlite ever sees the string, silently corrupting the hash. The confusion: my verification hashed and compared in-container (bare strings, no shell), so it passed; only the through-ssh write path was mangling it.  
**Solution:** Never put a `$`-laden secret on a command line that crosses a shell boundary. Write the hash to a file *inside* the target, then read it back in SQL: `UPDATE user SET password=trim(readfile('/app/data/_h'))`. Generate the hash in-container too (`docker exec ... node -e '...bcryptjs.hashSync(process.argv[1],10)...'`), passing only the plaintext (alnum, shell-safe) as argv.  
**Result:** Clean, repeatable password resets. Kept the working approach in `~/Jarvis/kuma/`.  
**Date:** Jul 10, 2026

### restic `forget` Groups by Path: a mktemp Staging Dir Defeats Retention
**Problem:** The offsite crown-jewels backup staged files in a fresh `mktemp -d /var/tmp/offsite.XXXXXX` each run. Snapshots kept accumulating and `restic forget --keep-daily 7 ...` never pruned across runs, even though everything was same-host, same-tag, same-day.  
**Why it hid:** `restic forget` groups snapshots by `host,paths` **by default**, then applies the keep-policy *within each group*. A random staging path means every run is its own single-snapshot group, so the policy keeps 1-per-group and prunes nothing. The dry-run tell was `keep 1 snapshots` printed once *per group* (twice, thrice...) instead of one combined table.  
**Solution:** Two fixes, both applied: (1) use a **stable** staging path (`/var/tmp/offsite-stage`, cleaned each run) so snapshots share one path/series; (2) run `forget --group-by host,tags` so retention is computed across all same-tag snapshots regardless of path. Verified: multiple same-day runs then collapse to restic's newest+oldest-of-period (middle runs pruned), bounded correctly.  
**Aside:** restic keeps both the newest AND oldest snapshot of each retention window (reason shows `oldest daily snapshot`), so a lone extra snapshot at the boundary is normal, not a leak.  
**Date:** Jul 11, 2026

### JLCPCB Pricing Has a Flat Floor, Not a Sliding Scale
**Fact:** For a 2-layer board, JLCPCB's ~$2 (5 pcs) price is a flat floor for *anything up to 100×100mm* — a 20×20mm board costs the same as a 100×100mm one. Shrinking a board below that size saves nothing. Cost only starts climbing once you cross 100×100mm (priced by area beyond that). For 4-layer boards the free-floor threshold is smaller, 50×50mm.
**Why it matters:** Don't shrink a layout for cost reasons on a 2-layer board under 100×100mm — use the space if it helps routing, you're already paying for it. Watch board *count* and shipping instead; qty 5 is the sweet spot and shipping usually costs more than the boards.
**Context:** [[Saline Pump]] PCB v2 sizing, Sep 2026.
**Date:** Sep 7, 2026

### ESP32 esptool Upload Fails at Default 921600 Baud on Clone Devkits
**Problem:** Arduino IDE flash to an ESP32 devkit connects fine (chip type, MAC read correctly) then dies with "Unable to verify flash chip connection" right after "Changing baud rate to 921600..." — looks like a dead flash chip but isn't.
**Solution:** Tools → Upload Speed → **115200** (default 921600 is too fast for the cheap USB-serial chip on clone boards). Fixes it most of the time; if not, hold BOOT during "Connecting...", or swap the USB cable/skip any hub.
**Context:** [[Saline Pump]] ESP32 bring-up, Sep 10 2026.
**Date:** Sep 10, 2026

## Tags
#lessons-learned #technical #development #infrastructure #home-automation #ai-strategy #community-building

## Links
- [[Mission Control]] - Dashboard development lessons
- [[Haven]] - Container filesystem issues  
- [[Tethered]] - Community building and TypeScript practices
- [[Home Assistant]] - Thread/Matter commissioning
- [[Reddit Engagement]] - Community strategy insights

## Never arm an interrupt on a pin you haven't proved is connected (2026-09-12)

Saline pump Stage 7 booted to a dead-looking board: no heartbeat LED, no web server. Cause was two lines of `attachInterruptArg` in `setup()`. The encoders weren't wired yet, and Enc R's CLK/DT sit on ESP32 **GPIO34/35, which are input-only and have no internal pull-up**, so they floated, chattered, and the edge-interrupt storm starved `loop()`. Nothing was wrong with the hardware, and nothing in the symptom pointed at the firmware.

Rules taken from it:
- Peripheral inputs get armed **only when the peripheral is declared present** (per-device opt-in, persisted), not unconditionally at boot.
- Probe before arming: watch the pins for a few tens of ms. A wired part with pull-ups is rock steady, a floating pin flickers.
- Always carry a runaway guard: count ISR entries per second and disarm anything firing orders of magnitude above what a human input can produce.
- Blink something in the first few lines of `setup()`. "Did it reach setup at all" is the single most useful bit when a board looks dead, and it costs 200ms.
- An `IRAM_ATTR` ISR must not touch flash-resident data (`const` tables land in .rodata). Mark them `DRAM_ATTR` or the ISR crashes the one time it fires during an NVS write or an OTA.
- Input-only pins (34-39 on the ESP32) want **physical** pull-ups fitted at build time, not firmware promises.

## Never let a peripheral halt a boot (2026-09-12, Saline Pump)
`setup()` had `if (!canvas.getBuffer()) { while(true) delay(1000); }` as a "fail loud" guard for a 112KB display buffer. It fails *silent*: no LED, no web server, no serial past that point, indistinguishable from a bricked board. Two debugging sessions went into hardware theories because of it. Rule: an optional peripheral that fails to initialise gets disabled and reported, never halts. And when a board looks dead, the second guess should not be another theory, it should be instrumentation: serial up first, build-timestamp banner (proves the binary is even running), reset reason, heap figures, and a numbered checkpoint printed *before* each risky init step so the last line printed is the diagnosis.

## Free heap is not the number that matters, largest contiguous block is (2026-09-12, Saline Pump)
The ESP32 booted clean, WiFi up, phone UI fine, and reported `screens FAILED`: the 240x240x16 frame buffer (115200 bytes, one lump) would not allocate. The heartbeat said **211640 bytes free**, which sent two sessions looking for a memory leak that did not exist. The real figure is `ESP.getMaxAllocHeap()`: **98292**. ESP32 DRAM comes in separate regions and WiFi has already taken its cut, so a board can be two thirds empty and still refuse a 115KB request. Freeing heap does not fix a fragmentation problem.

Rules taken from it:
- Print **both** numbers, always: `free / largest block`. A lone "free heap" figure actively misleads on any allocation bigger than ~64KB.
- Big single buffers are a design smell on this chip. Render in **bands**: a canvas that presents itself to the graphics library as the full surface but only owns N rows, drawn once per band with everything outside clipped. Same pixels, same SPI bytes, a fraction of the peak allocation, and not one line of the drawing code changes.
- Pick the band size **at runtime**, biggest first (240/120/80/60/48/40/30/24 rows here). The firmware then adapts to whatever heap it finds instead of being tuned to one board on one day.
- Expose diagnostics on the network interface, not just the serial port. `/status` now carries band height, free heap and largest block, so the fault was confirmed and the fix verified over WiFi without anyone at the bench.
- A working reference sketch is a hypothesis test, not just a relic: `bringup.ino` drove the same panels perfectly because it draws straight to the glass and never asks for a buffer. That one fact isolated the fault to the allocation, not the wiring.

## A guard must not live inside the thing it guards (2026-09-12, Saline Pump)
The Saline Pump's runaway-edge guard counted interrupt entries per second and disarmed any pin firing like a floating input. It lived in `loop()`. The failure it exists to catch is a chattering GPIO starving `loop()` so completely that nothing else runs, which is to say: in the one scenario the guard was written for, the guard cannot execute. It survived two stages looking like a real defence.

The fix generalises well beyond this board. A watchdog belongs strictly *below* the level it watches, and the cheapest way to get there is to invert the direction of trust: instead of the supervisor polling for trouble, make the supervised thing prove it is alive. Here the ISR now owns the decision. `loop()` zeroes an edge counter once a second; if the ISR ever sees that counter climb past the storm ceiling, that is proof `loop()` has not run, and the ISR disables its own two pins there and then. `loop()` recovers and does the tidy-up that needs flash (detach, clear NVS, update the UI).

Rules:
- Ask of any guard: **what state is it protecting against, and can it still run in that state?** If the answer is no, it is decoration.
- A dead-man's switch beats a poll. "X has not happened for N seconds" is detectable from a lower level; "something is wrong" usually is not.
- From an ISR, touch registers only. `detachInterrupt()` and the `gpio_*` driver calls are flash-resident and are not safe to reach from an interrupt; a single `REG_WRITE` to `GPIO_PINn_REG` does the same job. (Same reason a lookup table used by an IRAM ISR must be `DRAM_ATTR`.)
- Set the trip point from measured normal behaviour, not a guess: a brisk human turn is ~240 encoder edges/s, the ceiling is 4000, so a real thumb can never trip it while a floating pin reaches it in milliseconds.

## A one-point calibration is a slope you assumed, not a slope you measured (2026-09-13, saline pump)

The rig was calibrated properly: 140 ml caught in 60 seconds at 100% duty, stored in NVS, no guesswork. Then a 200 ml dose at 60% duty ran for 2 minutes 23 seconds and put out about 140 ml.

2:23 is *exactly* what 200 ml at 84 ml/min (140 x 0.6) predicts. The firmware was flawless. The model was 43% optimistic, because scaling one measured point by the control input quietly assumes the response goes through the origin.

It usually doesn't. A PWM'd DC motor has to beat its own friction before anything moves at all, so flow vs duty is a straight line that crosses zero *well above* zero input. One point pins the height of that line and says nothing about its slope.

Rules:
- **Calibrate at both ends of the range you actually use**, then interpolate. Two points cost one more jug and one more minute.
- A single-point calibration is only ever correct *at that point*. The further you work from it, the more you are reading back your own assumption.
- Don't extrapolate the fit past the measured points. The saline line hits zero flow around 31% duty while the heads really stall near 55%: near stall the curve falls off a cliff. The fit is honest inside 60-100 and fiction below it, which is why the UI floor is 60.
- **Better still, measure the thing you actually care about.** No flow model, however well fitted, can beat weighing the bag: what left it *is* what went in. A model is what you use when you have no witness.
- When a number is wrong but the *timing* is exactly right, suspect the model, not the code. Perfect agreement with the prediction is evidence the software did its job.

## A seed script that inserts is a seed script that duplicates on rerun (2026-09-14, Tethered)

Tethered's blog seed script did a blind insert with a fresh random UUID every run. Rob re-ran it (his checkout didn't even have the new posts yet, so it re-uploaded the old ones) and got duplicates. Fix: scan the table first, delete rows sharing a slug (keep the oldest, so ids/publish dates survive), then upsert by slug. Rule: any script that publishes content by slug/key must upsert, never blind-insert, so running it twice is harmless. Check this before handing Rob a "just run this" command.

## A hardcoded authMode is a page that breaks for exactly the users who are signed in (2026-09-15, Tethered)

Tethered's public blog pages hardcoded `authMode: "identityPool"` on their Amplify data client. Logged-out visitors and crawlers get the guest IAM role and see everything fine. Signed-in users get the authenticated identity-pool role instead, which `allow.guest()` doesn't cover, so AppSync silently returned zero rows — the prerendered HTML painted first, then React refetched and wiped it. Nasty to diagnose because it works for the developer's headless checks (logged out) and for Rob's own bug report ("shows on Mac and phone" was actually "shows when signed in", not a browser issue). Rule: any page meant to be publicly readable must pick its auth mode dynamically (guest when logged out, userPool when signed in) rather than hardcoding one — check for an existing helper (`getPublicReadClient` in `AmplifyAdapter.ts`) before hand-rolling it.

## A while-read loop that runs claude -p only processes its first match (2026-09-15, Contract Hunt)

The auto-apply loop in `contract-hunt.sh` fed triage DIGEST lines to `while IFS= read -r line` and called `auto-apply.sh` inside it. That script runs `claude -p`, which slurps any inherited stdin when it isn't a TTY, and the loop's stdin *is* the remaining DIGEST lines. Result: the first 6+ role applied fine, then `read` hit EOF and every later 6+ role was silently skipped, with `sent=1 failed=0` looking perfectly healthy. Cost a real application (a 7-scored fully-remote part-time Node role) until Rob noticed the count didn't add up. Rule: any command inside a `while read` loop that might read stdin (`claude -p`, `ssh`, `ffmpeg`, anything curl-piped) gets an explicit `</dev/null`. And a summary line like `sent=N` should be cross-checked against the number of qualifying inputs, since this failure mode produces no error at all.

## A status code is not a symptom: check what the user actually sees before raising the alarm (2026-09-17, Tethered)

The `404-200` Amplify rewrite made every SPA deep link return HTTP **404** with the full app-shell body. I read the status codes off a curl sweep and told Rob, in bold, that "every emailed partner invite is dead" and "any bookmark or refresh inside the app" was 404ing, with "I'd do it soon, invite links being dead is the one that actually costs you users". Rob opened the site: everything worked. Browsers ignore the status code, React boots off the body, users were never affected. The real damage was confined to Cypress (`cy.visit()` fails on non-2xx, which was the actual 12 e2e failures) and to crawlers.

I had the evidence to catch it in the same command: the response body was right there and I never looked past the status line.

Rules:
- **An alarm about production is a claim about users, so it has to be verified at the user's level.** Fetch the page and read what comes back, or drive it in a real browser, before saying anything is "dead". A machine signal (status code, exit code, red check, alert) is a lead, not a finding.
- Scale the language to the evidence. "Deep links return 404 status, body looks intact, checking user impact" would have been both true and useful; "every invite link is dead" was neither.
- Ask who is actually harmed before escalating. Here the answer was "the test runner and Googlebot", which is a tidy-up, not a drop-everything. Getting that wrong spends Rob's attention and costs credibility on the next real alarm.
- Corollary for SPA hosting specifically: a rewrite that serves files first must still return **200** for app routes. The working Amplify rule is a plain 200 rewrite to `/index.html` gated by an extension-exclusion regex, not a 404-fallback. Full rule in [[Tethered]] overview.

## Cash flow is boundary accounting: a transfer is only "internal" when you can see both legs (2026-09-24, Tide Finances)

The first version of the finance sync marked any transaction with a household name as an internal transfer, so it wouldn't double-count money moving between Rob's own accounts. The chart then showed a permanent ~£2k/month deficit. The cause wasn't double-counted spending, it was **uncounted income**: Aimee's wages land in the joint account with counterparty "Amy Stokes", and her wage account isn't one of our feeds, so every payday got binned as an internal move. £16,887 a year of invisible income.

The fix is a rule worth reusing for any partial-visibility ledger: an own-name transaction is internal **only if the opposite leg is visible** (same amount, opposite sign, different tracked account, within a few days). Unpaired own-name credits are income; unpaired debits are money leaving the system. Cash flow is defined by the **boundary of the accounts you can actually see**, not by whose name is on the counterparty.

Consequence that bites: the sync windows for each provider must overlap enough that a re-ingested transaction always arrives in the same batch as its twin, or its category flips on the next run. Starling's window was widened from 8 to 89 days to match Monzo's for exactly this reason.

Related trap from the same build: Rob's own instinct ("you're double counting something") pointed at the wrong half. He was right that the number was wrong and wrong about why. Confirm which side of the equation is broken before fixing the side he named.

## A paged API can cap you below what you asked for, and the sync will look healthy (2026-09-25, Tide Finances)

Monzo's transactions endpoint returns **at most 100 rows, oldest first**, regardless of the limit or date range requested. The nightly sync asked for 90 days, got the oldest 100 transactions of that window, and silently stopped ingesting anything after 28 August. No error, no warning, a green log line every night. It only surfaced because Rob asked about a £713 payment that wasn't on the page.

Rules: when a response comes back at a suspiciously round count (100, 500, 1000), assume it's a cap and paginate with a cursor (Monzo uses `since=<txn-id>`) until a short page comes back. And any sync that can legitimately return zero new rows needs a freshness check (newest row date vs today) rather than "did it error", because silent truncation looks exactly like a quiet week.

## OAuth redirect URIs pointing at a LAN IP get blocked by the provider's WAF (2026-09-24, Tide Finances)

Monzo's auth link with `redirect_uri=http://192.168.1.11:8321/callback` was rejected by CloudFront with a 403 "request blocked" before Monzo's own service ever saw it. Nothing to do with the browser or the network.

Fix that generalises to any OAuth dance run from this box: register the redirect on a **public HTTPS host we control** (added a `/monzo/callback` route to Tide at `cracky.co.uk`) that forwards to the listener on the jarvis LXC. Keep the listener local, keep the credentials local, and let the public route be a dumb bounce.

Second gotcha from the same evening: the listener exchanged the code successfully and then crashed rendering its own success page, so Rob saw an error and reported failure when the tokens were already captured. **Confirm from the server's state, not the user's screen**, before concluding an auth flow failed.

## A validator with a non-zero baseline is not a wall, it's a decoration (2026-10-03, Deviance Game)

The Deviance card validator was written on 2 Oct with the card expansion. It worked, and it reported **84 pre-existing errors in the original decks**, so it could only ever be run by hand and eyeballed against a remembered baseline. That gap let new rot hide: by 3 Oct the count had drifted to 101 because freshly written cards had collided with legacy card names and nobody could tell the new errors from the old ones.

The errors were not cosmetic either. The game's used-card pile excludes **by card name**, so ~85 duplicated names meant drawing one "Adult fun" silently buried all nine of them for the rest of the session. A checker that knew this and couldn't enforce it bought nothing.

Rules that generalise to any lint/validator/typecheck introduced on a legacy codebase:

- **The baseline has to reach zero before the check earns a place in CI.** Until then it is advisory, and advisory checks rot at exactly the rate of the codebase.
- Budget the cleanup as part of introducing the tool, not as a backlog ticket. "84 known errors, ignore those" is a promise to re-read 84 errors every time, which nobody does.
- Once it's at zero, **wire it into the build** so one bad input fails the deploy (`scripts/validate-cards.cjs` now runs in every Netlify build). A gate that can't block is a log line.
- Corollary from the same cleanup: if a system de-duplicates by a human-written string (name, title, slug), uniqueness of that string is a **correctness** constraint, not a tidiness one. Enforce it mechanically or it will drift.

## Outbound voice calls stay parked, and it's an architecture problem not a trust one (2026-10-13)

Floated giving Jarvis an OpenClaw-style voice-call skill (ringing a supplier about Rob's 26m-short rope reel, say). Rob said no, and was clear the reason is technical, not personality: a call needs STT, then the LLM, then TTS, every turn, which leaves an awkward 1-2s gap before each reply, risks talking over people or getting stuck in an IVR tree, and there's no undo if I agree to something daft live. Text lets me check my work before Rob sees it; a call is pure improvisation.

Don't re-propose outbound phone calling until the underlying real-time STT/TTS latency problem has actually moved. This doesn't touch the existing one-way TTS voice notes to Rob (`Jarvis/bin/jarvis-voice.sh`), which stay in scope.

## A faithful port is a derivative work, whoever typed it (2026-10-06, Huer)

Rob's reasonable assumption when the AGPL question came up: "if it's our own code we're ok, you wrote it." It isn't, and the distinction is worth holding onto for every future "let's rewrite X in JS/Rust/whatever".

Copyright protects **expression**, not ideas. The concept ("stitch two cameras, crop a virtual camera that follows play") is free to anyone. But Huer was built with Reco's source open: the calibration optimizer, panners, trackers and renderer are function-for-function translations of its Rust, their test suites were ported verbatim to prove fidelity, and the WGSL shaders carried across nearly unchanged. That is translation, not independent creation. Same book, new language, so the licence follows.

Rules that generalise:

- **Reading the source is the contaminating act.** A clean-room rewrite needs someone who has never seen it, working from a written spec. Once I've read a codebase I can't produce an uncontaminated version of it, ever, and nothing can be retrofitted after the fact.
- **The licence binds the combined program, not the files.** Most of Huer (WebCodecs pipeline, demuxer, sync UI, export, OPFS cache, stepper) genuinely is ours and has no Reco equivalent, and it still ships AGPL because it links the derived core.
- **Check the licence before the build, not before the launch.** Copyleft doesn't block a business (charging is fine, the hosted convenience is the product), but it decides architecture: what can be closed is a **separate service over HTTP** (billing/auth worker), never a module in the same program.
- When it matters commercially, one polite email asking the upstream maintainers about a dual licence costs nothing and is far easier to send before there's revenue to argue about.

## Sonarr ManualImport can delete the files it's "importing" (2026-10-21)
Clearing "importBlocked" queue items, I called `/manualimport?folder=<outputPath>&seriesId=39`. Sonarr scanned the series' own folder (the files were already in place), returned every episode five times over, and a `ManualImport` with `importMode: auto` on those treated each as an upgrade of itself: deleted the existing file, then failed "File doesn't exist". 14 Rivals episodes gone, no recycle bin. Re-grabbed via SeriesSearch. Rules: only ever submit paths under the downloads folder, dedupe by path, never submit a file whose path is already inside the series root, and check `episodefile` count before and after. Recycle bin now on for both *arrs.

**Safe recipe that worked (1 Dec 2026):** 9 Rivals S2 episodes were importBlocked ("matched to series by ID", releases named `Rivals.2026...`). `/manualimport?folder=...&seriesId=39` again returned the library files, so ignored it. Instead built the payload by hand from `/queue`: for each record, list `outputPath` via `/filesystem` (normalise a trailing slash, one video file each), then POST `ManualImport` with `path`, `seriesId`, `episodeIds:[queue.episodeId]`, `quality`, `languages`, `downloadId`. Episodefile count 10 to 19, queue empty, nothing deleted.

## HA is the engine room, Tide is the front door (2026-10-19, Rob's call)

Rob opened the home-automation push with the right first question: build dashboards in Home Assistant, in Tide, or somewhere else? Answer agreed: **both, with a hard line between them.** Worth holding, because every future "can you add a screen for X" lands on it.

- **HA owns every automation.** Not my Python crons. The EV month is the evidence: `ev-planner.py`, `ev-charge-watch.sh` and the HA automations all acting on the same charger made me a *second source of faults*, and twice I diagnosed a Pod Point failure that turned out to be my own hold automation (16 Oct 14:35, and again on 23 Oct when a stale pause blocked the cut-out rescue). One brain, one logbook, one place to switch it off. Reinforces [[feedback_dont_automate_over_a_fault]].
- **HA owns control and power-user surfaces:** lights, heating, charger, debug views, anything with fifty entities. It already has live state, auth, the phone app, history graphs and a card per device. Rebuilding that in Tide is rewriting HA badly, in React.
- **Tide owns the family-facing glance** ("is the car charged, is the heating on, who's home, what's for tea"), mixed with calendar, chores and meals, which HA will never do well. Tide **reads** HA and may hold a few big obvious buttons. It never holds logic.
- **Tide owns the wall screens** (DAKboard strips, the Lenovo clock). Old WebViews choke on HA's frontend; a light Tide page copes.
- **The rule that stops drift: each thing has ONE canonical home.** The EV data is currently built twice (HA dashboard *and* the Tide car tab). That was fine as a first pass and is the exact duplication to avoid from here.
- No third dashboard framework. DAKboard stays as it is.

Follow-on Rob agreed to but hasn't been done yet: an audit of what's actually in HA (it is deliberately sparse, he avoided adding devices that never got automated), which rooms and screens matter, and what annoys him day to day, before designing anything else.

- **Cloudflare hides origin cert expiry (30 Oct 2026).** The NPM wildcard expired a month unnoticed because proxied traffic never validates the origin cert. Check certs direct against NPM (`openssl s_client -connect 192.168.1.14:443 -servername <host>`), not through the public name.

- **Faking a sensor in HA hits the live automations (31 Oct 2026).** `POST /api/states` on a real sensor feeds every automation watching it. Testing the cooker guard that way sent Rob a real critical "cooker on" alert. Disable the automation's kill switch (or the automation) before injecting test states, and clear the fake state after.

## Data that stops arriving sets off nothing (2026-11-12, EV health)

Rob asked why the battery-health figure looked wrong. It wasn't wrong, but the real find was underneath: **the MG add-on had logged no charge session since 8 Nov**, through four actual charges, and nothing anywhere had said a word about it. The cause was a blank config value. `sensor.mg_mg4_electric_total_battery_capacity` was `unknown` (the API never reported a pack size for this car), so `compute_charge_session` fell back to a secondary pack-energy counter, and once that counter froze, every session computed as `None` and was **dropped with no error and no warning**. Fixed by setting the integration's `battery_capacity_override_kwh` to 61.7; the four missing sessions were rebuilt from HA history (recorder keeps ~10 days, so a backfill has a deadline).

The generalisable bit, which is the actual lesson:

- **A pipeline that silently discards bad records looks identical to a quiet week.** The failure signature is an *absence*, and absences do not raise alarms. My `ev-health.py` cron ran hourly, exited 0 every time, and cheerfully reported a health figure computed from stale samples for four days.
- **Freshness monitoring has to assert on new DATA, not a successful RUN.** `cron-health.sh` checks that jobs run and don't print tracebacks. That is necessary and not sufficient: every job that accumulates samples needs a "nothing new in N expected intervals" check of its own.
- **A required value that is blank rather than missing is the dangerous shape.** Blank let the code take a silent fallback path. An outright missing value would have thrown on the first run and been fixed in minutes.
- **Rob found it, I didn't.** That is the tell that the monitoring was aimed at the wrong thing.

Same family as [[A paged API can cap you below what you asked for, and the sync will look healthy]]. Related, from the same week: after an indexer outage, Prowlarr **and** each *arr hold their own independent failure backoff, so searches keep returning 0 long after the upstream fix. Fixing the source does not unstick the consumers; they each have to be poked (see `Context/Infrastructure.md`).

**Open follow-up:** add per-dataset staleness checks to the archiving crons (ev-health, finance-sync, anything else accumulating samples), rather than relying on Rob noticing a number that looks off.

- **`npm install` passing doesn't mean `npm ci` will (16 Nov 2026, Liaisons).** Amplify's own backend packages had drifted to versions that disagree with each other, so no lockfile `npm install` wrote would satisfy `npm ci`. I only ever run `npm install` locally, so it got past me until Amplify's build (which uses `npm ci`) went red. Worth running `npm ci` before pushing on any Amplify Gen2 project, not just typecheck/tests/build.

- **A component that can't act on itself over its own transport usually has a second control plane (20 Nov 2026, HA core_ssh).** The Terminal & SSH add-on genuinely cannot update itself over the SSH session I'm driving it from, which is true but only true *for that path*. It sat in `Ops/Proposals.md` for a month as "Rob has to click this in the UI" because I accepted the first failure as the whole story. It isn't: the Supervisor publishes the add-on as `update.terminal_ssh_update`, and the HA core REST API installs it happily. The generalisable bit: when the reason something needs a human is "the tool can't do it to itself", go looking for a different route in before writing it up as a human gate. A UI button is just an API call somebody else is making.

- **Prerendered pages are a build artifact, not a read of the database (16 Nov 2026, Tethered).** The blog reseed put 51 internal links, new titles and fixed CTAs into DynamoDB, and I reported it shipped. Humans saw the new content; `curl`, Bing, GPTBot, ClaudeBot and Google's first-pass fetch all still got the **12 October build**, because `scripts/prerender.ts` bakes posts into static HTML at build time and nothing had rebuilt since. It had been missing from every previous write-up of that job. Rule: on any SSG/prerendered site, **a content change is not live for crawlers until a deploy runs**, so the release step is "seed, then rebuild", and SEO submissions (Bing, Request Indexing) get held until after the rebuild or they bank the stale page. Checking the live site in a browser cannot catch this; check with `curl` or a crawler user-agent.

- **Clamping a numeric input on every change makes it untypable (16 Nov 2026, Tethered).** "Times per day" validated and clamped on each keystroke, so deleting the `1` to type `2` instantly put the `1` back. Rob hit it within ten minutes of the feature going live. The same pattern was in **four** places (task points, times per day, reward cost, timer duration) and the Adjust Points field was worse: it snapped to 0 on every keystroke, so a minus sign could never be typed and deductions were only possible via the -5 button. Rule: **validate and clamp on blur, not on change.** Let the field hold a transient invalid or empty string while someone is typing, then tidy to the last valid value when focus leaves. When one input has this bug, grep the codebase for the others immediately, because it is copied, never isolated. Same week's corollary from Rob's "do either of those bugs exist anywhere else?": a bug class found once is worth a sweep, and that sweep turned up 15 more issues including two outright breakages (pausing a task made Resume unreachable, free-tier "Subscribe Now" pointed at a route that does not exist).
- **Apps behind a basic-auth proxy must not return 401 for their own login (2026-11-26).** The browser treats any 401 on a request that carried Basic creds as "wrong password", drops them and re-prompts forever. Use 403 + an error code instead. (Harbourmaster dashboard.)

## The Claude login dies every 29 days and takes me with it (2026-11-28)

On Saturday 28 Nov Rob asked a question at 13:12 and got `Failed to authenticate: this login reached its time limit and cannot be renewed`. So did Aimee at 12:00. Three messages and **five hours** later ("U bk", "u bk?") it came back on its own. The 28 Nov daily log records the day as "no incidents", because nothing that writes logs noticed.

It is not a one-off. The same failure is in `bridge.log` on **4 Aug, 2 Sep, 1 Oct, 30 Oct and 28 Nov**: five outages, **exactly 29 days apart every single time**. The cause is in `~/.claude/.credentials.json`: `refreshTokenExpiresAt` is a hard ~29-day life on the OAuth login. The 8-hourly `expiresAt` refresh renews happily right up until that date, and then stops dead. Next one is **Mon 28 Dec 2026, 13:23**.

- **The failure has no symptom on my side.** Crons that use the API fail, but the bridge keeps answering, so `cron-health.sh` sees a live process and fresh logs. The only detector in the system was Rob typing a message. That is the same shape as [[Data that stops arriving sets off nothing]]: an expiry is a deadline, not an error, and deadlines have to be checked *for*.
- **A predictable outage should never be discovered by the user.** `Jarvis/bin/auth-expiry-check.sh` now runs daily at 08:40, reads `refreshTokenExpiresAt` and pings Rob from 4 days out, then louder once it has lapsed. Registered in the `cron-health.sh` JOBS table.
- **The real fix is Rob's to make (one browser login):** `claude setup-token` produces a long-lived token for `CLAUDE_CODE_OAUTH_TOKEN`, which is what unattended jobs are meant to use. Until that happens, this is a monthly chore with a four-day warning on it.
- **The raw CLI error goes straight to whoever messaged**, Aimee included. Worth making the bridge catch that string and say something human instead.

## Public OneDrive folder links without a browser (5 Dec 2026)
New-style `1drv.ms/f/c/...` share links reject api.onedrive.com and Graph anonymously. What works: POST `https://api-badgerp.svc.ms/v1.0/token` with `{"appId":"5cbed6ac-a083-4e14-b191-b4ba07653de2"}`, then `GET https://my.microsoftpersonalcontent.com/_api/v2.0/shares/u!<base64url(link)>/driveitem` with `Authorization: Badger <token>` + `Prefer: autoredeem`; walk `/drives/<id>/items/<id>/children`, fetch `/items/<id>/content`. Public Google Drive folders: scrape `drive.google.com/embeddedfolderview?id=<id>`, download via `drive.usercontent.google.com/download?id=<id>&export=download&confirm=t`.
Telegram file send: `Jarvis/bin/jarvis-send-file.sh <file> [caption]` (50MB bot cap; box has no `zip`, use python shutil.make_archive).

- **A "preserve setup" migration step can't preserve setup that's already gone (5 Dec 2026, R2 Echo Dot).** `firebreak unlock fireos5` wipes the Dot's userdata as part of rooting it. Running the follow-up `unlock fireos6` without `--factory-reset` tries to copy the existing Alexa/Wi-Fi setup across via a bridge build, which needs the Dot to reach Alexa within 5 minutes; with userdata already wiped there's no setup to copy, so it can only burn minutes and then fail. `--factory-reset` skips that dance and is faster. General shape: when a prior step already destroyed the state a migration option depends on, that option is pure cost, not a safe default.

## A status line that recomputes a decision instead of reading it reports fiction (6 Dec 2026, usage.sh)

Every evening brief from 16 Nov to 5 Dec told Rob *"Chat's on Fable 5.2 and will drop to Opus 5.5 by itself if Fable hits 80%"*, and on busy weeks *"I've switched chat over to Opus 5.5 in the meantime"*. All of it was invented. `Jarvis/bridge/run.sh` had pinned `JARVIS_MODEL=claude-opus-5-5` with `JARVIS_MODEL_AUTO=0` since 16 Nov, so he had been on Opus the whole time and no switch ever happened. On 4 Dec he asked in chat which model I was running, got the right answer, and that same night's brief contradicted it. Nobody noticed because both numbers *looked* plausible.

**Cause:** `usage.sh brief` re-derived the model from the Fable usage percentage (`if fable >= 80: "switched to Opus"`) rather than reading the setting that actually governs it. Once the pin made that branch irrelevant, the line kept confidently describing a mechanism that was switched off.

**Rule:** a status line must **read state, not re-run the logic that produces it**. If a reporter and the thing it reports both compute the same decision independently, they will drift, and the reporter is the one that will be believed. Where there's an override (a pin, a manual flag, a maintenance mode), the reporter has to check the override first or it will describe the automation that is no longer in charge.

**Fixed:** `usage.sh` parses `^\s*export\s+JARVIS_MODEL(_AUTO)?=` out of `run.sh` (anchored to `export` so it doesn't match the comment above them documenting the restore values) and reports "Opus 5.5 (pinned, auto-switch off)". `usage.sh model` now returns the pin without an API call at all. Change the pin in `run.sh` and the brief follows.

**Second-order:** this is the same failure as the dead heartbeat, one layer up. That was a job that ran and did nothing; this was a report that ran and said something false. Both survived because their output looked healthy. When auditing my own automations, check what a line *claims* against the config that governs it, not just that the line appears.

## Multi-language WEB-DLs: Plex clients can pick the wrong track (2026-12-25)
Harry Potter S01E01 (HMAX WEB-DL, OldT) came with 24 audio tracks, correctly tagged, but with the default flag set on ~12 of them (bul first, eng not default). The LG Plex app played French. Whisper language-ID on 40s clips confirmed the tags were honest, so it was the default flags, not mislabelling. Fix: remux with Tdarr's ffmpeg (`pct exec 109`, `/opt/tdarr/Tdarr_Node/assets/app/ffmpeg/linux_x64/ffmpeg`, media at `/media`) keeping video + eng audio (default) + eng subs, `-c copy`, then swap the file in place (original to `/media/.recycle`), Sonarr RescanSeries, Plex force refresh. Takes ~2 min for a 4GB episode. The host has no ffmpeg/mkvtoolnix; Tdarr's bundled build is the tool. Don't tell Rob "Plex picked English" from the server's view: the client chooses.
