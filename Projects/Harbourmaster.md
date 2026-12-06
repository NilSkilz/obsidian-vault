# Harbourmaster (work PR bot)

Rob's "work version of Jarvis", started 22 Oct 2026. A small zero-dependency Node daemon that runs **on Rob's old iMac** (his personal machine, used only for work right now; 12 Nov) (his call, 22 Oct: keeps Superdry code off the home Proxmox and inside his work Claude Code login). Walled off from me: no vault, no personal context, its own Telegram bot.

- **Code:** `~/projects/harbourmaster` on CT 110 (authoring copy only, never pointed at Superdry repos from here). GitHub: `NilSkilz/harbourmaster` (private since 12 Nov; must STAY private, the memory seed has colleague names and Jira details).
- **Runs:** launchd agent `uk.co.cracky.harbourmaster` on the Mac, state/config/logs in `~/.harbourmaster/`.
- **UI:** Telegram (own bot, Approve / Diff / Skip buttons, reply-to-revise) + local dashboard at `http://localhost:4848`.

## What it does
1. Comments on Rob's PRs: waits 3 min for comments to settle, Claude fixes in a throwaway worktree, runs typecheck/tests, drafts a reply per comment. Push + post only on approve.
2. Review requested: drafts overview + verdict + body + inline comments. Re-requests review only the delta since the last reviewed sha.
3. Discussion on PRs Rob reviewed: drafts replies only when something needs him, otherwise silent.
4. Slack (off by default): ported from `Jarvis/bin/slack-check.sh`, read-only, uses the claude.ai Slack connector on his work Claude account.

## Memory (v0.2, PR #1, 12 Nov)
- Rob asked for it to remember things "the same way you do", but in its own files. `~/.harbourmaster/memory/` on the Mac: `rob.md`, `team.md`, `lessons.md`, `repos/<repo>.md`, its own git repo. Fed into every fix/review/reply/Slack prompt as private context.
- Free text to the bot = chat: answers from notes, saves what's worth keeping. `/remember`, `/memory`. Approving a revised/hand-edited draft runs a learn step (saves lasting preferences only, pings what it noted).
- Seeded from `seed/memory/` with WORK-ONLY facts from `Context/Work Context.md`: role/stack, Rob's writing voice, review style, "don't be the team's reading comprehension" reply style, Jira (supergroupbt, DGF, board 305, Digital team, zombie-sprint gotcha), Slack id, Ryan/Charlotte/Isaac/Tim phrased as working patterns, Secure Properties URL, DGF-2757 spike. Deliberately left out: RTO exemption, pension/pay, contract hunt, anything personal or partner-related, all credentials (incl. the Cherwell cert password).
- Memory Claude runs (learn step): no Bash/web/MCP, refuses personal details (tested).

## Conversational chat (PR #2, 12 Nov)
- Rob, once installed: "chat doesn't act like a chat the way you do". Cause: free text was a one-shot, no-history, no-tools run told to answer only from notes.
- Now: `claude --resume` session per conversation (state in `~/.harbourmaster/chat-session.json`, resets after 3 idle hours or `/new`), persona prompt (warm/dry/direct/opinionated), notes injected into the system prompt each turn, read-only lookups (gh, PR checkouts via `--add-dir workDir`, Jira/Confluence/Slack MCP, web). Writes blocked via `--disallowedTools` (git commit/push, gh api/pr writes/issue/repo, Slack send/react/canvas, Atlassian create/edit/comment/transition). Replying to a non-draft message continues the chat.
- Both tests pass (memory test now checks it remembers the previous turn).

## Full work agent (PR #2 second commit, 12 Nov)
- Rob: "I want it to be just like you, a mini-Jarvis that only deals with work". So chat is now `mode: 'agent'` (`runAgent` in claude.js): no-prompt shell as his user, clones any repo gh sees into `~/.harbourmaster/work/chat/`, branch, code, test, commit (trailer), push branch, `gh pr create` with `agentFooter` ("Opened by Harbourmaster (AI) at Rob's request"). Research via web/Confluence/Jira/Slack. Jira create/edit/transition allowed.
- My call, kept blocked at CLI (`agentBlocked(cfg)`): merge, `gh pr review`, force-push, push to protected branches, repo delete/edit/archive, releases, `gh api -X/--method`, Slack send/schedule/react/canvas, Jira comments, Confluence writes. Slack `send_message_draft` allowed. Prefix-matching, so a seatbelt not a vault. Sudo: prompt says ask first (needs NOPASSWD anyway).
- Streams via `--output-format stream-json`: ack line, work, summary, each text block sent to Telegram in order. 2h turn cap (`claude.agentTimeoutMinutes`), `/stop` aborts running + queued turns and keeps the session for "carry on". `test/agent.js` added; all 3 suites pass.

## Guardrails
- Claude can't commit/push/gh (`--disallowedTools`), code jobs get `--strict-mcp-config` (no MCP).
- Non-force pushes only, refuses if the branch moved; forks + main/master/develop/release are reply-only.
- Big diffs (>400 lines) or sensitive paths need a second confirm.
- Repo allowlist; "Drafted with AI, reviewed and approved by Rob" footer on everything posted; `Co-Authored-By: Claude` on commits.
- Dashboard loopback-only, Host check + custom header (no CSRF/DNS rebinding).

## Status
- 22 Oct: v0.1 built and smoke-tested here (local bare repo as origin, real Claude run: fix, commit, push, replies with footer, review draft, dashboard screenshots). Dry-run poll against NilSkilz repos worked.
- 12 Nov: Rob created the repo, v0.1 pushed to `main` (04be3d7). Scanned first: no secrets, only Superdry mentions are the example config allowlist + Jira URL. Repo is public; Rob to flip it private (Settings > Danger Zone).
- 12 Nov: memory PR #1 merged to `main`, both tests pass. Installed and running on the iMac ~13:00. PR #2 (conversational chat, then full work agent) merged 13:08, pulled + reinstalled on the iMac by 13:10.
- Next, on the Mac: install `gh` first (`brew install gh && gh auth login`, HTTPS + browser login, account that can see Superdry repos) or `./install.sh` fails with "Missing gh on PATH". Then BotFather bot, `git pull`, `./install.sh`, fill `~/.harbourmaster/config.json` (token, chat id, `repos` allowlist), `./install.sh` again.
- Gotcha hit during setup: Harbourmaster reads `~/.harbourmaster/config.json`, not the repo's `config.json`. Editing the repo copy leaves the real config on placeholder values and Telegram rejects the bot as Unauthorized. Check with `grep telegram ~/.harbourmaster/config.json` first if auth fails.
- 12 Nov 13:10: still needed Claude Code login on the iMac (`claude` → `/login`, work Claude account, since that's the one Harbourmaster runs under). iMac wasn't accepting SSH on the home network at the time (Remote Login off), so it needed a trip to the machine itself. If a background/launchd run keeps asking to log in again (Mac keychain not reachable from a background process), use `claude setup-token` instead, a year-long token Harbourmaster's config can be pointed at.
- 13 Nov 00:55: v0.4 pushed straight to `main` (f2475fb, Rob asked for no PR). **Self-update:** `src/updater.js` fetches origin/main every 10 min, ff-only, `node --check` on src (rolls back if broken), npm install if package files changed, waits until no job/chat is running, then exits so launchd restarts it, and announces the commits on Telegram. If `install.sh` changed it re-runs `install.sh --from-update` detached (skips doctor). Refuses + tells Rob if the checkout has local edits. `/update` forces a check, `/status` shows the version, doctor reports fetch health as a warning. **Caffeinate:** plist runs `/usr/bin/caffeinate -i node ...` so the iMac doesn't idle-sleep. How I ship changes now: push to `main`, it lands within 10 min, no SSH needed (iMac is a work machine and Remote Login was off anyway). Rob needs ONE manual `git pull && ./install.sh` to get onto v0.4; after that it's hands-off. Unknown: whether git's SSH key works from the launchd context (passphrase/keychain); doctor/3-failure alert will say if not.
- 13 Nov 09:13: Rob merged PR #3 himself (Telegram documents + photos, `src/inbox.js`). Not mine; rebased onto it.
- 13 Nov 09:40: v0.5 straight to `main` (909207f). Rob said it "stalls" on work and wants it **more verbose than me, even very chatty**. Agent prompt now narrates a line per step (was "stay quiet between tool calls"). Plus progress updates: `runAgent` logs each tool call (`onTool`, `toolDetail`), `scheduleProgress` in index.js checks every 2 min and, if nothing was said for 90s, `progressLine` (no-tools Sonnet, `claude.progressModel`, 75s timeout, canned fallback) sends one `⏱` line from the tool log. Dropped if the turn finishes mid-summary. Ported from my bridge's heartbeat, deliberately chattier. Agent test: 5 lines streamed for 5 tool calls. Lands on the iMac via self-update, only if Rob has done the one-off v0.4 `git pull && ./install.sh`.
- 13 Nov 09:30: v0.5.1 (2a8f603). Rob: "mostly i just need the typing indicator". Chat already re-sent typing every 4.5s, but PR jobs (`Jobs.work`, which also covers revise/retry/redo) and the push after Approve (`act` approve/ship) had none. Now a shared `tg.keepTyping()` (ref-counted, one timer) wraps chat, `work()` and `ship`. Smoke test asserts a job starts and stops typing.
- Open question for Rob: does Superdry have an AI-tools / code policy? Worth a look before it posts at volume.
- 13 Nov 09:50: Rob hit `Failed to authenticate. API Error: 403 Attention Required! | Cloudflare` on a job, again ~10:20. **Cause: Anthropic outage**, not the iMac or Harbourmaster: status.claude.com incident from 09:58 UTC, "issue with users authenticating to Claude.ai and Claude Code". My bridge on CT 110 got the same 403 at 09:50 (same home IP, so can't rule out an IP-level block, but the incident timing fits). Harbourmaster now replies with a plain "Anthropic's outage, check status.claude.com" line for Cloudflare/403/5xx errors instead of the raw dump.

## Ideas, not built
- Auto-post reviews once Rob has approved ~20 unedited.
- Pull Jira ticket context into reviews (Atlassian connector, read-only).
- 27 Oct: Rob floated moving this to an always-on EC2 box instead of his work Mac, for PR review + Slack + repo/Confluence knowledge. My take: a t3.micro (1GB) won't hold a Claude Code session plus a repo checkout and tsc/test run; floor is t3.medium/t4g.medium (4GB, ~$25-30/mo) with 30-50GB disk. It's a port of this bot (always-on version), not a rebuild. Open question before spinning anything up: needs to sit on Superdry's own AWS account with security sign-off, not a personal shadow box with prod code on it. Nothing built yet, pending Rob's decision.
- 25 Nov 22:40: Rob put the dashboard on the network (`http://robs-imac.local:4848`) and asked for a cracky subdomain. **`https://harbourmaster.cracky.co.uk`** = NPM host 26 → iMac `.41:4848` (DM reservation added), access list 3 (LAN bypass, else basic auth) plus the app's token. Returned 502 at setup: from CT 110 and NPM the iMac times out on :4848 (macOS firewall blocking node incoming, suspected), and the Host check will 403 the domain until `"allowedHosts": ["harbourmaster.cracky.co.uk"]` is in the iMac's config.json `web` block + restart. Both on Rob.
- 26 Nov 08:15: dashboard live on harbourmaster.cracky.co.uk, but Rob was stuck in a basic-auth prompt loop. The proxy password was right (NPM log showed his requests reaching the iMac). The app's own "sign in first" **401** made Chrome drop the cached proxy credentials and prompt again. Fixed in 6a34618 (straight to `main`, self-update lands it in ~10 min): sign-in refusals are now **403 + `{error:'login'}`**, and ui.html checks for that. Rule: an app behind a basic-auth proxy must never answer 401 for its own login.
- 26 Nov 08:18: still looping (the iMac hadn't self-updated, live app still answered 401), so at Rob's request I **removed access list 3 from NPM host 26**. Public URL now = token sign-in only. Verified externally: page 200, `/api/state` refuses without the token. If basic auth ever goes back on, confirm the iMac is running 6a34618+ first.

## Ask API (Jarvis → Harbourmaster), 6 Dec 2026
- Shipped in harbourmaster PR #15 (`src/api.js`). Read-only "ask" mode: Harbourmaster looks things up (Superdry GitHub, Jira, Confluence, Slack history, its notes, web) and answers; never posts/comments/opens tickets or PRs. Rob gets a Telegram ping per question.
- Endpoint `http://192.168.1.41:4849`, `GET /v1/ping` (free) and `POST /v1/ask` `{question, session?}` → `{answer, session, seconds}`. Answers take up to 10 min. HMAC-SHA256 signed (timestamp/nonce/method/path/body-hash), proxied requests refused.
- **My client:** `Jarvis/bin/ask-harbourmaster.py` (`ping`, `"question"`, `-f` follow-up on last session, `-s SESSION`, `-` for stdin). Secret at `~/.config/jarvis/harbourmaster-api.secret` (600, never print it).
- iMac side needs `"api": { "enabled": true, "allowIps": ["192.168.1.11"] }` in config.json + restart. Live and verified 16:41: ping passed, first real question answered in 23s.
- Use it for: work questions Rob asks me (repo/Jira/Confluence lookups), now that the Superdry connectors stayed with the work seat after the Pro switch. Tell Rob I'm waiting on Harbourmaster while it runs.
- **Atlassian connector due for a fix by 1 Mar 2027:** Harbourmaster flagged its Jira/Confluence connector uses an endpoint Atlassian is switching off on 1 March. Fix is removing and re-adding the connector on the work seat's claude.ai (~5 min). Todoist task set for 1 Feb 2027 to do it ahead of the cutoff.

### Generic knowledge offload (2026-12-06)
Jarvis sends context-free explain/research questions to Harbourmaster with `ask-harbourmaster.py -g` to save personal-plan tokens. Guarded by a personal-marker blocklist (refuses, never reworded) and a 12/day cap; prefixed so HM answers from general knowledge rather than trawling Superdry systems. Verified live: R-vs-Python stats question answered in 9s.
