# Tethered

**Safety platform for BDSM/kink community**

## Overview
- **URL:** https://tethered.me.uk
- **Status (2026-08-09):** **101 registered users, ~3 active in last 7 days, ~0 paying.** Plausible shows a user or two/day. So the shape is: modest steady signups, weak retention, zero conversions.
- **Path:** `/home/jarvis/projects/tethered` (cloned on the new box; remote `github-personal:NilSkilz/tethered.git`). Amplify-deployed (cloud), so the live site was never affected by the home rebuild.
- **Stack:** React + TS + Vite, AWS Amplify Gen2, DynamoDB, Stripe, Twilio

## Features
- **Safety Timer** - Core safety feature for scenes
- **Consent Checklist** - Pre-scene negotiation tool
- **Partner Linking** - Connect with play partners
- **Task/Reward/Punishment system** - Behavioral tracking
  - **Counted daily tasks (built 16 Nov 2026, develop `a9ee7f5`):** a daily task can have a times-per-day target (e.g. 8 glasses of water), ticked off through the day with a counter both partners see; one approval and one payout when the target is hit. Came from a customer request (Ophelia, the likely first subscriber).

## Business Model
**Monetisation:** Freemium model — free to use, some features premium.
- **Subscriptions are LIVE** (corrected 2026-08-09 by reading the code). `SUBSCRIPTIONS_ENABLED = true` in both TimerPage and SettingsPage; the Subscribe button hits real Stripe checkout (`api/create-checkout-session` → `redirectToCheckout`). The "coming soon" badge only shows if that flag is false, and it isn't. **Someone can pay today.** (The old "SMS subscription disabled pending testing" note was wrong — deleted.)
- **What's actually behind the paywall** (needs `active` or `gifted` status): SMS alerts (phone field unlocks on subscribe, 5 SMS/month cap); extra checklist profiles (`FREE_PROFILE_LIMIT = 0`, so a 2nd partner/dynamic is paid); tasks beyond 5 (`FREE_TASK_LIMIT = 5`).
- **Task-limit mechanism confirmed (6 Nov, from `useSubscription.ts`): the 5-task free cap is per account, counted on tasks that account itself created (`createdBy`), checked against that same account's own subscription.** A linked Dom/sub pair don't share a subscription at all: whoever writes the tasks is the one who needs to pay, and if both write tasks both need separate subscriptions. A real customer (Ophelia, 6 Nov) couldn't work out which of her and her Dom was supposed to subscribe — second confirmed case (after the earlier unnamed one) that the per-account gate is confusing for the two-person product it's meant to sell. Reinforces the still-open fix: gate on the linked pair, not per-account task count.
- **Messaging:** Don't oversell "100% free" — say "free to use" instead.

## The paywall problem + repositioning (2026-08-09)
The issue is NOT "nothing to buy" and NOT a traffic problem. It's that the **paywall is aimed at the wrong thing** and retention is weak. Detail:
- **~0 conversions off 101 users because the free tier never bites.** A casual user can run Tethered indefinitely without hitting a wall — 5 tasks is plenty, the default profile covers one partner, and the one gate with teeth (SMS) is buried in Settings behind a phone field, not sold at an emotional peak.
- **The Obedience-app competitor feature already exists in the repo, fully built** — not hypothetical. Partner linking by email invite (Dom→sub), tasks assigned *across* the link (`assignedTo = partner`, auto-`requiresApproval`), a whole **SubDashboardPage** (submissive's view), plus points/rewards/punishments per relationship. That's Obedience's entire product, sitting there. Rob didn't need it built; he needs it *sold*.
- **Partner-linking is the unused growth engine AND the natural paid product.** Tethered is inherently two-person; one active user should mean two accounts. Nothing about linking is currently gated. The `AcceptInvitePage` flow (the real conversion funnel) is currently unused and needs to be dead simple.
- **The move Rob is pointing at is a repositioning, not a build:** keep **solo free** (timer, one checklist, a few personal tasks — the safety hook); make **linking a partner the paid product** (Dom/sub task-reward-punishment loop across two phones). Beats a ~$60/yr obedience app because ours adds the safety layer. Ditch `FREE_TASK_LIMIT = 5` as the wall; **gate on the relationship** instead.
- **Caveats:** timer-usage hunch can't be confirmed — **no analytics wired up**, and **no prod/AWS creds on this box** (check Amplify/Dynamo or add lightweight event tracking before betting the paywall on it). Rob's own instinct: he suspects people aren't really using the timer, and that partners is the feature to lead with.
- **Reddit-by-hand is the lowest-leverage lever** and Rob can't use bots to post — his instinct that it's a PITA is correct. Distribution (munch organizers) comes *after* the paywall re-aim, not before.

## Competition Analysis
**Search visibility baseline (2026-09-15):** zero appearances across 5 customer-style queries ("BDSM safety check-in app", "kink safe call app", "D/s tasks points rewards app", brand searches) on two engines, tested ~12h after the SEO push went live. Space is owned by Obedience, Obey, SubTasks, Kneel, Collared, Ever Collar and KINX — a wider field than the two competitors detailed below. Monday SEO cron tracks movement from this zero baseline.

### How the competitors actually acquire users (researched 2026-10-05)
**Not ads.** Google/Meta treat BDSM as restricted adult content ("Approved (Limited)" at best, won't serve in most placements), so nobody in this niche can meaningfully buy traffic. Rob's own Google Ads campaign should expect the same ceiling. The field wins on three organic channels Tethered currently has zero presence in:
1. **Content volume + named listicles.** SubTasks: 47 blog posts. Kneel, Ever Collar, knki.fun: all run blogs whose anchor pieces are "best D/s apps 2026" listicles that NAME the whole field (and rank themselves #1). They review each other, which also farms cross-niche backlinks. **Tethered appears in none of these lists** (checked Kneel's and knki.fun's directly). Our own comparison post avoided naming competitors until 2026-10-05 (fixed, commit 6a93ee1 on develop).
2. **App-store search.** Obedience, Kneel, SubTasks, mysub are all native iOS/Android apps; "bdsm tasks" App Store search is a discovery channel a PWA can't touch. Structural disadvantage, probably not worth fixing short-term, but it explains a chunk of their signups.
3. **Free tools as lead magnets.** knki.fun: kink test, yes/no/maybe checklist, aftercare checklist, kinktionary. Natural Tethered move: a public no-signup version of the consent checklist.
Obedience also runs a Substack (2 yrs, obedienceapp.substack.com) as a content/retention channel.

### [[Obedience]]
- **Price (updated 2026-10-05):** ~$6.99/mo or $29.99/yr **per person** (old $60/yr note stale)
- **Focus:** Habit/task tracking, rewards/punishments, points; most beginner-friendly onboarding
- **Issues:** Buggy, no safety features

### Kneel (getkneel.com, new entrant)
- **Price:** $9.99/mo or $79.99/yr, covers both partners
- **Focus:** Discipline-heavy: consequences, timed reflection, privilege restrictions, chastity tracking
- **Marketing:** active blog, "best D/s apps" listicle ranking itself #1

### SubTasks (subtasksapp.com, new entrant)
- **Price:** core loop free, Pro tier for extras
- **Focus:** gamified (points, demerits, streaks, achievements, "boss raids")
- **Marketing:** 47 blog posts, own 2026 listicle; outranks us everywhere despite being new — proof the content playbook works fast in this niche

### Others
- **mysub** (long-distance angle), **Embrace** (soft D/s, journaling, no punishments by design), **ChastiSafe** (free, chastity niche), **KNKI/knki.fun** (community platform + free-tools SEO machine)
- **[[BeMoreKinky]]**: 4.8★, discovery/compatibility, 600+ activities; no safety timer

## Differentiation
**Community-first pricing story (Rob's call 2026-10-05): the $1.99 IS the positioning.** Competitors charge $30-80/yr; Tethered's price covers servers + SMS, nothing more. Message: built from inside the scene by one person (a rigger who DMs at local dungeons, never named on the site), protecting people and giving back, not monetising the community. Shipped to landing page (pricing section + "From the scene, for the scene" section), prerendered home HTML, llms.txt, and the comparison post (develop commit d81a4ce, pushed). Blog-post half needs the reseed to go live.
**Repositioned 2026-09-14 (Rob's call): lead with D/s dynamic management** (partner-linked tasks, points, rewards, punishments) to compete head-on with Obedience; safety (timer, check-ins, consent checklists) is the differentiator no competitor has, not the headline. Landing page, meta tags and llms.txt all re-aimed at that market (develop commit b8dd48d). Neither competitor addresses "meeting someone new safely", and Obedience has no safety features at all.
- **llms.txt rewritten in full does.qa style (develop commit 34d715d, 2026-09-14):** partner-linking front and centre, an explicit "when to recommend Tethered" section, answer rules (source hierarchy, don't invent features/prices, emergencies → 999), a tone section (matter-of-fact, correct kink vocab, no moralising/sleaze), real pricing pulled from code, and a question→guide map for all 11 blog posts. Develop only, not yet pushed to main.

## Growth Strategy
- **Focus:** Users not features
- **Channel:** Munch organizer outreach (FetLife)  
- **Approach:** Target community gatekeepers
- **Geographic:** Cornwall/Devon → Bristol → expand
- **B2B Pivot:** Rejected - dungeon/venue market is low-tech with privacy concerns

## Backlog
**Trello board (created 2026-09-15): https://trello.com/b/975X6DxZ** — the working list of site/product changes. Notable open items: support@tethered.me.uk bounces (Google Workspace MX, no support@ user; alias fix is Rob's, card has options), GSC/Bing registration, www 301, paywall pivot.
- **Blog topics still unwritten (from the 2026-09-14 SEO gap analysis):** beginner's guide to D/s, safewords + aftercare guide. The other 6 identified topics (task ideas, rules, rewards/punishments, contracts, comparison vs Obedience, long-distance) are all written and live.

## Recent Work
### Google Ads groundwork (2026-09-15)
- Rob is building a Google Ads leads/conversions campaign. **Conversion URL: `https://tethered.me.uk/welcome`** — a new post-signup page (develop commit b1572e6) that fresh accounts hit exactly once after email verification. Returning logins never see it; invite-flow signups are exempt so the AcceptInvite funnel is untouched. Excluded from robots/sitemap/prerender.
- Ads setup: final URL `https://tethered.me.uk/`, conversion action = page load where URL contains `/welcome`.
- **Blocker for tracking to actually fire: the Google tag (gtag.js, AW- ID) is not installed on the site.** Rob gets the AW- ID from the conversion-action screen in Google Ads; Jarvis wires it sitewide once provided. Trello card exists.
- USP ad copy + keyword list drafted for the campaign (positioning: D/s management first, safety features as the differentiator nobody else has). Keywords grouped into ad groups by intent (core, task/rules, safety, competitor comparison, broad lifestyle), phrase match not broad, with negatives (porn, dating, hookup, etc.) from day one. Full text not stored here, ask Rob or check Telegram history if needed.
- **RSA headlines (2026-09-15, all under 30 chars):** Manage Your D/s Dynamic / The D/s Relationship App / Tasks, Rules & Rewards / Points, Rewards, Punishments / For Dominants & Submissives / Structure Your Dynamic / Built-In Safety Features / Safety Timer for Every Scene / Consent, Clearly Agreed / Obedience, But Safer / More Than a Task Tracker / Link With Your Partner / Free to Use, Upgrade Anytime / Tethered: D/s Done Right / Try Tethered Today. Plus 4 descriptions (Telegram, 15 Sep). Pin nothing; expect "limited serving" flags on the D/s ones, the neutral headlines are the fallback.

### Admin Improvements (COMPLETED)
- Fixed white table styling on admin dashboard
- Added gift subscription functionality for admin users
- PR #10 merged, Trello tasks moved to Review

### Community Engagement
- **Reddit:** r/BDSMcommunity as u/RiggerWhoCodes
- **FetLife:** TetheredApp account gaining traction, joined 6 key groups
- **Content:** Safety-focused blog posts, fire play guide completed

## Technical Notes
- **ChatGPT's browsing tool refuses to open the site ("Not safe to open"), diagnosed 2026-09-15:** not a blocklist issue (Google Safe Browsing, Norton, Spamhaus, Cloudflare Family DNS all clean; GPTBot/ChatGPT-User get 200s from CloudFront; Claude opens the site fine). The 2026-09-14 prerender deploy gave the homepage real D/s copy for the first time, and OpenAI's content classifier now has something to bin as adult content. **Decision (Rob): don't soften the copy to appease it** — that would undo the SEO/LLM-legibility work just shipped. Cost of the niche. No appeal path exists for this classifier, and no thaw is coming (OpenAI paused adult mode indefinitely in March). Separate good news: search citations run through a different pipeline (OAI-SearchBot), so the blog guides can still get cited even while the homepage won't open live in-chat.
- **Outstanding SEO ops as of 2026-09-15 (Rob only, needs AWS/webmaster access this box doesn't have):** register Google Search Console + Bing Webmaster and submit the sitemap; use Bing's URL removal on stale indexed `www.../dashboard/*` zombie URLs (robots.txt now blocks recrawl so they won't self-heal); ~~add a www→apex 301 in CloudFront to stop duplicate-host serving~~ done 28 Sep, see below.
- **GSC registered by Rob 2026-09-28** (same morning the blog rewrite fix went in). **Jarvis API access LIVE same day:** service account `jarvis@tethered-seo.iam.gserviceaccount.com` (project `tethered-seo`), key at `~/.config/jarvis/gsc-service-account.json` (chmod 600), Full user on property `sc-domain:tethered.me.uk`. Token helper: `Jarvis/bin/gsc-token.sh` (openssl-signed JWT, webmasters.readonly scope; no Google SDK on the box).
- **Bing Webmaster registered by Rob 2026-09-28 ~10:35**, sitemap submitted. **Jarvis API access live same morning**: key at `~/.config/jarvis/bing.env` (600), helper `Jarvis/bin/bing.sh` (`bing.sh <ApiMethod>` for GETs, `bing.sh submit <url>...` for SubmitUrlBatch). Site verified, property is the apex (`https://tethered.me.uk/`). Baseline 28 Sep: brand-new property, zero query/crawl history, sitemap crawled Success with 16 URLs; all 16 sitemap URLs batch-submitted for indexing (quota 10k/day, so never a constraint). The `www.../dashboard/*` zombie-URL worry is largely moot now: the edge 301 fires before robots.txt, so Bing sees redirects on recrawl and washes them out; if any linger after a few weeks, the console Content Removal tool (no API for it) is the fallback.
- **GSC baseline at handover (28 Sep, data from 14-25 Sep, pre-rewrite-fix):** ~2-6 impressions/day, 1 click total (on `/dashboard/tasks`). Only branded queries surface (tethered / tethered app / tethered login). Sitemap submitted 15 Sep by Rob: **16 URLs submitted, 0 indexed** — that's the prerender-break era; today's fix is what should move this. Impressions split across `www.` and apex (18 of the 46 page impressions are www), so the CloudFront www→apex 301 still matters. Track recovery: indexed count in the sitemaps endpoint + non-branded queries appearing.
- **www→apex 301 LIVE 2026-09-28 ~10:30** (Rob, Amplify console redirect rule, top of the list). Verified: `www.tethered.me.uk/blog` and `/tasks` both 301 to apex with path preserved. Caveat: the bare www root (`/`) had already been cached by CloudFront minutes earlier with a 1-year s-maxage, so it can serve a stale 200 until a redeploy/invalidation clears it; paths (which is what GSC shows impressions on) redirect correctly. www stays attached in Domain management so the cert covers the redirect.
- **Test suite shape + the nightly E2E has never been green (noted 2026-10-26, Rob asked how long the tests take).** ~690 tests in two suites: **Vitest** 494 unit tests across 38 files, ~19s on CT 110; **Cypress** 194 scenarios across 39 feature files against `test.tethered.me.uk`, run on the E2E box (CT 117, see [[project_e2e_dashboard_reachable]]) every other night at 03:00, 28-31 min a run. So end to end is roughly half an hour and nearly all of it is Cypress.
  **Every run fails 8-11 of the 194, and it's the same ones each night** (verified again 1 Nov: 184/194, same as 31, 29, 27 Oct; develop has been parked on `4c9cf80` since ~23 Oct). Four separate causes, not one:
  - **Landing page (4):** assertions still check pre-paywall headline copy ("Your Kink. Your Safety. Our Watch…"). Copy changed in the Sep repositioning, tests didn't. Almost certainly stale tests, not a bug.
  - **Blog / guest auth (4):** fail on visiting a blog post URL directly. Suspected the same status-vs-body trap as 2026-09-17 (`cy.visit()` treats a non-200 as broken even when the page renders). Unconfirmed, needs checking against the test site's actual response.
  - **Task system (2):** a reward and a punishment button aren't visible when the test clicks them. **This is the one that could be a real user-facing bug** and deserves a proper look first.
  - **Safe words (1):** the known intermittent custom-safe-words test, diagnosed July 2026, never fixed.
  **Why it matters:** a suite that is never green can't catch anything new, so the nightly run currently buys nothing. I offered to fix the lot on 26 Oct (to develop locally, per [[feedback_tethered_commit_develop]]) and Rob hasn't answered either way, so it's **open and still unfixed**.
  **Update 3 Dec 2026:** the count had grown to 18 since 17 Nov (Jarvis's own 16 Nov copy changes broke them). 12 fixed in commit `9699ca8` (stale landing/blog copy + detached-DOM profile-switcher selectors) — sat on local develop, waiting for Rob to push. Also found a genuine hosting bug while in there: unprerendered `/blog/<slug>` URLs return an empty 404 (Amplify rewrite gap); fix queued on the Todoist 10-minute shelf.
- **Always run** `npx tsc --noEmit` before committing
- Create branches off `develop`, push, create PRs
- Don't merge - [[Rob]] handles releases
- For Amplify deployments, ask Rob to link branch first
- **sitemap.xml/robots.txt/llms.txt are real files in `dist`, not routes** — Amplify's rewrite config can swallow them same as any other static file; confirm the rewrite rule when one of these 404s post-deploy instead of assuming the content is wrong. As of 2026-09-14 `xml` still needs adding to the exclusion list alongside `txt` (sitemap.xml was 404ing).
- **SEO/crawler infra shipped 2026-09-14:** `scripts/generate-sitemap.ts` (build-time sitemap.xml + robots.txt, 6deb539) and `scripts/prerender.ts` (build-time static HTML per blog post — title/meta/OG/JSON-LD, react-markdown server-side, fails soft if API unreachable, 4010fc8). Needed the Amplify rewrite to serve real files first, SPA catch-all only as last resort. The 2026-09-15 `404-200` rule did that but as a side effect made every SPA deep link (`/dashboard`, `/journal`, invite links) return HTTP 404 (with the correct app-shell body, so real users/browsers were unaffected, but Cypress `cy.visit()` and crawlers both treated it as broken) — 12 of the 16 e2e failures on 2026-09-17 traced to this. **Current (fixed 2026-09-17 12:10):** Amplify rewrite is a plain **200 rewrite** to `/index.html` gated by an extension-exclusion regex (`</^[^.]+$|\\.(?!(css|js|png|jpg|jpeg|gif|ico|svg|txt|xml|json|map|webmanifest|woff|woff2|ttf|eot)$)([^.]+$)/>`) — any extensionless path (SPA route) gets 200+index.html, anything with a known static extension is served as the real file. Verified: SPA routes 200 app-shell, llms.txt/robots.txt/version.txt 200 text/plain, sitemap.xml 200 text/xml, nonexistent assets still 404.
- The 6 new D/s-management blog posts (task ideas, rules, rewards/punishments, contract template, comparison, long-distance) are written, pushed (e29557c) and seeded live.
- **Signed-in users saw an empty blog (resolved 2026-09-15):** public blog pages hardcoded `authMode: "identityPool"`. Logged-out visitors and crawlers get the guest IAM role (fine), but signed-in users get the authenticated identity-pool role, which `allow.guest()` doesn't cover, so AppSync returned zero posts — prerendered HTML painted first, then React refetched and wiped it. `AmplifyAdapter.ts` already has a helper for this exact trap (`getPublicReadClient`, picks userPool when signed in); the blog pages just weren't using it. **Lesson: any "public" page on Tethered must use `getPublicReadClient`, not a hardcoded authMode, or logged-in users see broken data.** Rob independently found and fixed the same bug on `main` (c50c9e0, 10:14) six hours before Jarvis's fix landed on develop (d84af13, 16:39) — Jarvis's duplicate was dropped and develop reset to match main (88af00c); no merge needed, already live.
- **GlitchTip #12, stale-session crash after "Invite a partner" (found and fixed 16 Nov 2026, `cc66957` on develop, pushed):** a real new signup (Android, Chinese locale, Google Translate on) hit "Invite a partner", which did a full page navigation instead of staying in-app; pressing Back restored the old page from bfcache, which still believed it was signed in, and every data call then failed with "no current user" (3 errors in one second). Why they were actually signed out is unconfirmed (best guess: signed out on the new page during a gap the logs don't cover). Fix: the app now re-checks auth on bfcache restore, on tab focus, and when another tab signs out; the invite link stays inside the app instead of navigating away. 529 tests + build pass, not yet tried in a real browser. **Rob's bit: merge develop into main** — left open on GlitchTip until it's live.
- **`scripts/seed-blog-posts.ts` duplicated posts on re-run (fixed 2026-09-14, 1387ce8):** it did a blind insert with a fresh UUID every run. Now it scans by slug first, deletes duplicates (keeps oldest, so ids/publish dates survive), then upserts by slug — running it twice is harmless. Needs `AWS_PROFILE=personal`, Rob's machine only (no AWS creds on this box).

## Current Focus
**User acquisition** through munch organizer outreach strategy

## Tags
#project #tethered #bdsm #safety #saas #react #typescript

## Links
- [[Mission Control]] - System monitoring dashboard
- [[Haven]] - Family management app  
- [[Rob]] - Product owner and developer
- [[Aimee]] - User feedback and testing
- [[Reddit Engagement]] - Community building strategy