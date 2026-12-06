# AI offload plan (other models taking load off Claude)

Drafted 2026-12-06 at Rob's request. Status: **proposal, nothing built yet.**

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

- **Meta Muse Code:** beta, behind Claude Code and Codex on benchmarks. The cheap "contributor" tier only exists because Meta trains on your code. Not for private repos. The only place worth a trial is the public AGPL Huer repo, and only if Tier 2 isn't enough.
- **Gemini CLI:** the free personal-account access reportedly shut in June 2026 (moved to Antigravity CLI). The AI Studio Flash free tier still exists, which is an option for bulk summarising of public material. Not needed yet.
- **Local models (Ollama):** no. The only GPU is the 1080 Ti, which is flaky (two Xid lockups) and busy with Plex/Tdarr, and this CT has 4 cores and 8 GB.

## Order of play

1. Tier 1 now. Measure the Pro window for a week: the week resets 2026-12-06 23:59, which is the first full week on Pro.
2. Tier 2 only if builds keep hitting the 5-hour wall.
3. Upgrade to Max 5x stays the fallback if both fall short (already agreed).
