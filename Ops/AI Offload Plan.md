# AI offload plan (other models taking load off Claude)

Drafted 2026-12-06 at Rob's request. Status: **Tier 1 LIVE (2026-12-06 evening). Tier 2 parked: Rob has no ChatGPT Plus. Muse: no free tier, see Parked.**

## What actually shipped (Tier 1, 2026-12-06)

- **`Jarvis/bin/ai-ask.py`**: prompt on stdin, answer on stdout. OpenAI Responses API first (default `gpt-5-mini`, reasoning low), Claude Sonnet fallback on ANY OpenAI error. Own spend ledger `~/.local/state/jarvis-ai-ask-spend.tsv`; soft cap **$2.50/month** (`AI_ASK_SOFT_CAP`), above it everything goes to Claude. `ai-ask.py --spend` prints the month. Log `~/.local/state/jarvis-ai-ask.log`, in cron-health (signature `BOTH PROVIDERS FAILED`).
- **Budget context:** Rob set a HARD **$5/month** limit on the OpenAI account (2026-12-06). That limit is shared with TTS voice notes and image generation, hence the $2.50 soft cap for ai-ask.
- **Cap didn't hold, 10 Dec 2026:** OpenAI charged $12.00 to top up API credit, over double the stated $5 hard limit. Either an auto-recharge is configured on the account that ignores the "hard cap" setting, or the cap isn't actually enforced the way Rob set it up. Not yet checked on the OpenAI billing page — worth confirming before it becomes a pattern.
- **contract-hunt triage** now runs on `gpt-5.4-mini` via ai-ask. Shadow test on 5 roles: same apply/no-apply decisions as Sonnet on every one; scores a hybrid role 7 where Sonnet says 6 (threshold is 6, so no behaviour change). `gpt-5-mini` was rejected: it scored a 2-days-onsite role 9. Cost ~$0.001-0.003 per run, ~7 runs/day = well under $1/month. Prompt tweaks: every job must get a DIGEST line (the mini dropped rejects once); "full-time job he is not disclosing" reworded to "other commitments during the working day" before it left the box. Cover letters (`auto-apply.sh`) stay on Claude Opus, they go out under Rob's name.
- **heartbeat** did NOT move to OpenAI (it's agentic: ssh, Trello, vault edits). Instead it got a shell gate: deterministic checks first (Tasks Now/Recurring, Trello To Do, thin pool, onboot guests down, /data >=90% and moved a point), and Claude only wakes on the first run of the day or when something trips. `FORCE_HEARTBEAT=1` bypasses. Cuts ~8 of 9 daily agentic Sonnet runs on quiet days, costs nothing.
- **Left on Claude on purpose:** idea scout, movie picks, blog review, self-learn. Since 2026-12-06 they run in the quiet-hours dispatcher on use-it-or-lose-it overnight usage, so moving them saves nothing, and they need web/tool access a plain API call doesn't have. Email-check stays on Claude (Rob didn't opt it in; mail is personal).


## Where the Claude load actually goes

- **Chat with Rob (Opus, pinned):** the biggest share. Stays on Claude, it holds all the context and the personal stuff.
- **Builds and Night Shift cards:** the next biggest. Long agentic runs in repos.
- **Crons:** email-check (hourly 07-23, Sonnet), contract-hunt (every 2h, Sonnet), heartbeat (every 2h, Sonnet), briefing, food/mood nudges, plus the overnight self-learn, idea scout, blog review and movie picks. Each run is small, but they add up and they run every day.
- slack-check (Opus, every 15 min) has been paused since 2026-09-29. If it comes back it should drop to Sonnet. It needs the claude.ai Slack connector, so it can't leave Claude.

## The routing rule

**Personal stays on Claude.** That covers family, kink, money, health, mood, Aimee and anything from the vault's private areas. Other providers get only generic work, or work on repos where we're fine with the code leaving the box. The same principle as the Harbourmaster guard.

## Tier 1: OpenAI API for the narrow cron judges (no Rob action needed)

- The key is already in `~/.config/jarvis/openai.env`, and it already runs TTS and image generation. Pay-per-token, and a cheap mini model costs pennies a month for this volume.
- The API doesn't train on our data by default.
- **Move:** contract-hunt scoring, idea scout / inspiration, movie picks, the blog/SEO review and the heartbeat triage. All of these are generic, rule-shaped jobs.
- **Ask first:** email-check. Mail is personal, so sending it to OpenAI is Rob's call.
- **Keep on Claude:** briefing, self-learn, mood/food/health and anything that needs MCP connectors.
- **Build:** one `ai-ask` wrapper (provider, model, privacy class) so each cron picks a backend with a single flag and falls back to Claude if OpenAI errors. Add it to cron-health.

## Tier 2: Codex CLI as a second build worker (needs Rob)

- Codex CLI comes with ChatGPT Plus ($20/mo) and logs in by device code. Plus now has a 5-hour window plus a weekly cap, and since December it shares that allowance with ChatGPT chat.
- **Use:** Night Shift cards that are self-contained code tasks in a repo (tests, refactors, small features). The quiet-jobs dispatcher sends a card to Codex when Claude's window is tight. Claude then does a short review of the diff before anything is committed.
- **Not for:** anything that needs vault context, HA or the private repos' secrets. Tethered and Tide finance code are fine to work on; just don't hand it env files.
- **Rob gate:** confirm whether he has ChatGPT Plus, then do the device-code login once.

## Parked

- **Codex (Tier 2):** Rob has no ChatGPT Plus (2026-12-06). Revisit only if builds keep hitting the Pro wall; Max 5x is the other route.

- **Meta Muse Code (checked again 2026-12-06):** no free tier. Left beta 31 Aug 2026 with $5/$15/$50 monthly plans (the $5 one is ~10-50 requests per 5h). The only near-free route is the Contributor token rate, which trains on your code. Was: beta, behind Claude Code and Codex on benchmarks. The cheap "contributor" tier only exists because Meta trains on your code. Not for private repos. The only place worth a trial is the public AGPL Huer repo, and only if Tier 2 isn't enough.
- **Gemini CLI:** the free personal-account access reportedly shut in June 2026 (moved to Antigravity CLI). The AI Studio Flash free tier still exists, which is an option for bulk summarising of public material. Not needed yet.
- **Local models (Ollama):** no. The only GPU is the 1080 Ti, which is flaky (two Xid lockups) and busy with Plex/Tdarr, and this CT has 4 cores and 8 GB.

## Order of play

1. Tier 1 now. Measure the Pro window for a week: the week resets 2026-12-06 23:59, which is the first full week on Pro.
2. Tier 2 only if builds keep hitting the 5-hour wall.
3. Upgrade to Max 5x stays the fallback if both fall short (already agreed).
