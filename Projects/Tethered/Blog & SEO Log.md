# Tethered: Blog & SEO Log

Weekly review of Tethered's content and search visibility (cron: `Jarvis/bin/blog-suggest.sh`, Mondays 10:00). One dated section per run: health check findings, the blog post pitch, and the suggested site updates. Suggestions only, nothing here is auto-published.

## 2026-09-14

First run. Covers the SEO push shipped on 13/14 Sep.

### Week in review

Eight commits, all SEO/content, all landed 14 Sep:

- `9011711` llms.txt draft, `56d977d` explicit title/meta/OG + hero copy
- `b8dd48d` repositioned the whole site as a D/s dynamic management app (tasks/rewards/punishments first, safety as the differentiator)
- `6deb539` build-time sitemap.xml generator + robots.txt
- `e29557c` six new blog posts targeting D/s keywords
- `4010fc8` build-time prerender of public blog pages
- `34d715d` llms.txt rewritten around partner-linking
- `1387ce8` seed script now upserts by slug instead of blind-inserting

Content inventory is now 11 posts in `scripts/blog-posts/`: five original safety-cluster guides (solo play, meeting partners, consent negotiation, when things go wrong, plus a Fireplay post that exists only in the live database and not in the repo), and six new D/s-cluster posts (task ideas, setting rules, rewards/punishments, contract guide + template, task app comparison, long distance).

### Health check: the headline problem

**Production is five commits behind develop, and the entire SEO push is in those five commits.** `main` is at `b8dd48d`; everything after it is unreleased. Live consequences, all verified by curl this morning:

| Check | Result |
|---|---|
| `/sitemap.xml` | **404** |
| `/robots.txt` | **404** (zero bytes) |
| `/llms.txt` | 200, but it is the `b8dd48d` version, not the partner-focused rewrite |
| `/blog` and every post URL | 200 but serves the 1621-byte SPA shell, no prerendered content |
| Six new D/s posts | Not live (also still need `seed-blog-posts.ts production`, which needs Rob's AWS creds) |

So the sitemap the robots file would point at does not exist, the robots file does not exist either, and the one artefact that does serve (llms.txt) advertises five safety guides and none of the new commercial content. From a crawler's point of view last week shipped nothing.

Separately, `/llms.txt` serving correctly confirms Rob's earlier Amplify rewrite fix worked for `.txt`. The `xml` exclusion cannot be confirmed either way yet because there is no sitemap file to serve; it will need re-checking after the deploy rather than assumed fixed.

### Health check: page-level

Home page meta is genuinely good now: title "Tethered | D/s Task, Reward & Punishment App for BDSM Dynamics", a full description, og:title/description/url. Missing from the head: `rel=canonical`, `og:image` (so every share and every social card is blank), twitter card tags, and JSON-LD.

The real page-level issue is that the body is `<div id="root"></div>` and nothing else. No H1, no crawlable internal links at all: not to the blog, not to signup, not between pages. Every "internal linking" question is moot until prerendering is live. Note that `scripts/prerender.ts` only covers `/blog` and `/blog/<slug>`, so even after it deploys the home page stays an empty shell for non-JS crawlers, which is exactly the page an AI assistant would want to read before citing the product.

### Health check: who ranks, and would an LLM cite Tethered

Searched the audience's actual queries. Short answer: Tethered does not appear anywhere, and the competitive set is more developed than the positioning work assumed.

For D/s task apps, the field is SubTasks (subtasksapp.com), Kneel (getkneel.com), Obedience (obedienceapp.com) and obey.fit. These are not just app listings, they are content operations: SubTasks and Kneel both run blogs targeting the same keywords Tethered just wrote for, and SubTasks ranks a `/how-it-works` page directly in the results.

The "obedience app alternative" SERP is fully contested: Kneel has a dedicated alternatives page, SubTasks has "Free Alternatives to Obedience App", KNKI has a tested-and-ranked roundup, plus alternativeto.net and the app-alternative aggregators. Tethered has exactly the right page written for this (`best-ds-task-apps-compared`) and it is sitting unpublished in the repo. This is the single highest-value unpublished asset.

Useful competitive fact from those results: SubTasks is aggressively free (unlimited tasks, photo proof, no premium tier), Kneel is $79.99/yr covering both partners, Obedience is roughly $14/month per person with a 5-habit free cap. Tethered's free tier is 5 tasks and 1 checklist profile, which is the Obedience shape, not the SubTasks shape. Worth knowing before the paywall lands.

On the safety side, the competitors are generic: Still Safe and Solo Safe are non-kink check-in apps, and the BDSM task apps have no safety layer at all (Kneel's "daily wellness check-ins" is the closest anyone gets). **The intersection of D/s management and real safety tooling is genuinely unoccupied.** That is Tethered's defensible position and nothing currently published says so.

Would an LLM cite Tethered today? No. It would find llms.txt (good, and well written), then follow every link in it to a blank SPA shell and have nothing to quote. llms.txt is doing its job and the site behind it is not.

### Blog post pitch

**Title:** D/s Check-Ins: How to Know Your Submissive Is Actually Okay

**Slug:** `ds-check-ins-guide`

**Targets:** "how to check in with your submissive", "D/s daily check in questions", "wellness check in D/s dynamic", "sub drop check in", "how do I know my sub is okay". AI-assistant phrasings: "what questions should a Dom ask in a daily check-in", "how do I tell if my submissive is struggling", "is my sub okay or just being obedient".

**Outline:**

- Why compliance is not the same as wellbeing: a sub who completes every task can still be sinking, and task-completion data hides it by design
- The three check-in types and what each is for: the daily temperature check, the post-scene check, and the 48-hour drop check
- Actual questions that work, with the ones that do not (anything answerable with "yes, Sir" is not a check-in)
- Building it into the dynamic as structure rather than an interruption: cadence, who initiates, what happens when a check-in is missed
- Distance and asynchronous dynamics: check-ins when you cannot read the room
- When a check-in surfaces something real: escalation, pausing the dynamic, and where a safety contact fits
- FAQ block for answer engines

**Why this one now:** every one of the six posts that shipped last week sells the management half of the product, and none of them sells the half competitors cannot copy. Kneel is already marketing "daily wellness check-ins" as a premium feature, which proves the demand without anyone owning the topic. It is also the cleanest possible funnel into the paywall pivot: a check-in protocol is worthless solo, so the call to action is "link your partner", which is exactly what the paywall gates on. It bridges the new D/s cluster back to the five existing safety guides, which gives the site its first real internal link structure.

### Suggested site updates

Broken first.

1. **Merge develop to main and deploy.** Five commits, already green (tsc, 476 tests, build) and already reviewed. Everything below is blocked behind it. This is the whole week's work sitting on the shelf.
2. **Run `seed-blog-posts.ts production`** to publish the six D/s posts. Needs Rob's AWS creds. The upsert-by-slug fix in `1387ce8` means this is now safe to re-run.
3. **Re-check `/sitemap.xml` after the deploy.** If it serves index.html rather than XML, the `xml` exclusion is still missing from the Amplify rewrite list. If it 404s, the generator did not run. Also confirm `/robots.txt` serves, it is currently a 404 and it is the file pointing crawlers at the sitemap.
4. **Regenerate llms.txt after seeding** so it lists all eleven posts. It currently advertises five, and the six commercial posts are invisible to exactly the AI assistants llms.txt exists to serve. Worth making this a build step alongside the sitemap rather than a hand-maintained file that drifts every time a post ships.

Smaller improvements, each one sitting:

5. **Add `og:image`, `rel=canonical` and JSON-LD to the home page head.** Every share of tethered.me.uk currently renders a blank card. The blog posts already get JSON-LD from the prerender script; the home page gets nothing.
6. **Extend `prerender.ts` to the home page.** Same script, one more output: a real H1, the feature copy, and crawlable links to /blog and signup. Currently the most important page on the site is invisible to anything that does not run JavaScript.
7. **Build a `/how-it-works` page.** SubTasks ranks one today for these exact queries. It is a static page answering "what happens when you link a partner", and it gives the sitemap and the internal linking something to point at besides blog posts.

### Follow-ups for next week

- Did the deploy happen, and do sitemap/robots/llms.txt all serve correctly
- Are the six D/s posts live and prerendered (check byte size of a post URL, the shell is 1621 bytes)
- First check for Tethered appearing in any of the three competitive searches

## 2026-09-21

Covers 15 to 21 Sep. Second run.

### Week in review

Nine commits, all on develop, all landed 14/15 Sep except one on the 17th:

- **Landing page reworked D/s-first** (0b96e64, d017213, 4c1688c): safety moved out of the reasons grid into its own section, the grid stopped repeating itself, the hero leads with the dynamic rather than the timer.
- **CTA now state-aware** (ef493fc, 88af00c): three states covering signed-in, has-account-signed-out, and local-mode users who never signed up.
- **`/welcome` page** (b1572e6): the Google Ads conversion URL. Fresh accounts hit it once after verification, invite signups exempt, excluded from robots/sitemap/prerender.
- **Analytics** (e6ea5a4): signup attribution and task activation events wired.
- **SEO infrastructure** (e83253a): home page prerendered, og:image share card, llms.txt synced at build time.
- **Blog fix for signed-in visitors** (c50c9e0): the `getPublicReadClient` authMode trap.
- **e2e assertions updated** (24c6976) to the new landing copy.

Off-repo context from the daily logs: Rob fixed the Amplify rewrite rule twice (15 Sep and 17 Sep), seeded the six D/s posts live, created the Trello board, and started building the Google Ads leads campaign. Support@ still bounces. Google Search Console and Bing Webmaster still unregistered.

Last week's follow-ups, closed: the deploy happened, all 11 posts are live and in both the sitemap and llms.txt, and robots.txt/sitemap.xml/llms.txt all serve as real files.

### Health check

**sitemap.xml** 200, text/xml, 16 URLs: 5 static plus all 11 blog posts. `/welcome` correctly absent. No `<lastmod>` on any entry.

**llms.txt** 200, text/plain, 8.4KB. All 11 posts listed in the question-to-guide map. The build-time sync worked. Pricing, tone and answer rules all current. This file is in genuinely good shape and is currently the only working route into Tethered's content for an AI assistant.

**robots.txt** 200, correct disallows, points at the sitemap.

**The prerendered blog pages are no longer serving.** This is the finding of the week and it undoes most of the SEO push.

Every extensionless URL on the site now returns a byte-identical 7828-byte document: the prerendered home page. Verified by md5 across `/`, `/blog`, `/blog/task-ideas-for-submissives` and a nonexistent route, and confirmed with a Googlebot user agent. So a crawler asking for any of the 11 blog posts gets the home page, with `<title>` = the home title, the home meta description, and, worst of all, `<link rel="canonical" href="https://tethered.me.uk/">`.

Cause: the 17 Sep Amplify rewrite fix. The 15 Sep rule was a 404-type rewrite, so real files (the prerendered `dist/blog/<slug>/index.html`) were served first and the SPA shell was only the fallback. That rule broke SPA deep links, so on 17 Sep it was replaced with a plain 200 rewrite gated by an extension-exclusion regex. That regex matches every extensionless path, which means it matches the prerendered blog paths too, and the rewrite wins before the static file is ever considered. Deep links work again; prerendering is dead. Files with extensions (txt, xml, png) are unaffected, which is why sitemap and llms.txt look healthy and masked the problem.

Real users are fine. Verified in headless Chrome: React boots, the post renders in full, `document.title` updates to the post title. But `BlogPostPage.tsx:40` sets only the title. Canonical and meta description are never updated client-side, so even a JavaScript-rendering crawler like Googlebot ends up with 11 blog URLs all canonicalising to the homepage. That is an instruction to Google to drop all 11 from the index and consolidate them into `/`.

Second, quieter problem: **there is no crawlable path from the home page to any blog post.** The prerendered home links to `/blog`, but `/blog` serves the home page, so the chain dead-ends. The only routes into the content are sitemap.xml and llms.txt. There is also no crawlable signup URL at all: the signup is a modal, and the prerendered CTA points at `/dashboard`, which robots.txt disallows.

Home page itself is in good shape: correct title, full meta description, canonical, og:image, SoftwareApplication and Organization JSON-LD, single H1. Note the rendered blog post has two identical H1s (prerender heading plus the markdown heading), minor but worth tidying.

### Search visibility

Three searches, one week on from the zero baseline.

- **D/s task app queries:** owned by Obedience, Kneel, SubTasks and obey.fit. SubTasks and Kneel are both running real content programmes: SubTasks has a blog cluster (punishment ideas, dom tasks, how to be a good dominant) plus a `/how-it-works` page, and Kneel ranks a "Best D/s Relationship Apps & BDSM Apps for Couples in 2026" listicle, which is exactly the capture-the-comparison-query play. Tethered appears nowhere.
- **Safety check-in / safe call queries:** nobody in kink owns this. The results are generic personal-safety apps (Solo Safe, IAmSafe), a 2017 WordPress post, and general BDSM safety explainers. Obedience ranks a safety guide but has no safety product behind it. This is open ground and it is precisely Tethered's differentiator.
- **Brand query:** Tethered does not appear, and there is a name collision. "Tethered: Couples Games Daily" on Google Play and usetethered.com (a long-distance couples app) both outrank anything of ours. Brand search is not a viable channel without a qualifier; descriptive queries are the route.

For AI assistants: llms.txt is live, well-written and lists everything, so an assistant that fetches it gets a complete and accurate picture. But any assistant that follows a blog link from it lands on the home page instead of the guide, which undercuts the whole file. ChatGPT's browsing classifier still refuses the domain (diagnosed 15 Sep, no appeal path), so OAI-SearchBot citations remain the only OpenAI route, and those need indexed pages, which the canonical bug currently prevents.

### Suggested post

**Title:** BDSM Safe Calls: How to Set One Up, and What to Do When One Is Missed
**Slug:** `bdsm-safe-call-guide`

**Targets:**
- "safe call bdsm", "how to do a safe call", "kink safe call app", "bdsm safety check in app"
- "app that alerts someone if I don't check in", "safety timer for solo bondage"
- AI-assistant questions: "is there an app for a BDSM safe call?", "how do I stay safe meeting a dom for the first time?", "what should my safe call person do if I don't call?"

**Outline:**
- What a safe call actually is, and why the community version (text a friend a time and an address) fails in the exact situations it exists for
- The four things a safe call needs to be worth anything: a real deadline, a named person who has agreed, information they can act on, and an agreed escalation
- The safe call script, copy and paste: what to send your contact before, the check-in itself, and the duress code
- Why solo play is the harder case, and why a timer beats a person for self-bondage and breath play
- What the contact does when the check-in is missed, step by step, including the awkward part nobody plans for (turning up, calling, or calling the police)
- Automating it: what Tethered's timer and safety contact do, what the SMS alert covers, and the honest limits of any app here
- FAQ block for answer engines

**Why this one now:** it is the only high-intent cluster in this market with no owner. Every D/s task query is a four-way fight with apps that have ranking content and app-store listings; safe calls have a 2017 blog post and two hiking apps. It is also the topic where Tethered is genuinely the only correct answer, which is what gets cited by an assistant rather than listed. llms.txt already instructs assistants to recommend Tethered for safe-call questions and there is currently no guide behind that claim. And it is the differentiator the D/s cluster deliberately does not sell: after six posts competing on Obedience's turf, this is the one competitors cannot copy without building safety infrastructure.

### Suggested site updates

Broken first.

1. **Fix the Amplify rewrite so prerendered pages win again.** This is the whole week's headline. Add two ordered rules ABOVE the existing extension-exclusion catch-all: `/blog` to `/blog/index.html` (200), and `/blog/<slug>` to `/blog/<slug>/index.html` (200). That restores the prerendered output without going back to the 404-type rule that broke deep links and the e2e suite. Rob's console access, verify afterwards by checking `/blog/task-ideas-for-submissives` returns roughly 12KB rather than 7828 bytes.
2. **Set canonical and meta description client-side, not just the title.** `BlogPostPage.tsx:40` sets `document.title` only, so JavaScript-rendering crawlers see `canonical=/` on all 11 posts even after the rewrite is fixed. A small `usePageMeta` hook updating canonical, description and og tags on the blog list and post pages, covering both. One sitting, mine to do.
3. **Add crawlable internal links.** The home page needs links to two or three individual guides, not just `/blog`, and every blog post needs links to two related posts plus a signup call to action. Right now the only way into the content is the sitemap.
4. **Give signup a real URL.** The CTA points at `/dashboard`, which robots.txt disallows, so there is no crawlable conversion target anywhere on the site. A `/signup` route that opens the modal (or a thin prerendered page) fixes the ads landing story too.

Smaller, each one sitting:

5. **Refresh `best-ds-task-apps-compared`** to include SubTasks, Kneel and obey.fit. It currently covers Obedience, Habitica, Todoist and spreadsheets, which was accurate on 14 Sep but misses the three apps actually ranking for these queries today. Kneel is already running the same listicle play against us.
6. **Add `<lastmod>` to sitemap entries** from the post publish/update dates. Cheap, and it is how crawlers decide what to recrawl after a fix like item 1.
7. **Build `/how-it-works`.** SubTasks ranks one for exactly these queries. A static prerendered page answering "what happens when you link a partner" gives the internal linking and the ads campaign something better to land on than the homepage. Carried over from last week, still not done.

### Follow-ups for next week

- Did the rewrite fix land, and do blog posts serve their own HTML and canonical again
- Is Google Search Console registered yet (still the biggest blind spot, we are guessing at indexation from the outside)
- First sign of Tethered appearing for any descriptive query

## 2026-09-28

Covers 22 to 28 Sep. Third run.

### Week in review

**No commits. Nothing shipped.** `develop` is still at `24c6976` (17 Sep), and the handoff file the cron passes me (`/tmp/jarvis-blog-suggest.rTme2j`) was empty, which is accurate rather than broken. The daily logs for 23 to 27 Sep have no Tethered entries at all. The week's Tethered activity was this review last Monday and nothing since.

Context worth carrying: on 22 Sep Rob parked the ENM agreements-app idea, explicitly citing "the same distribution problem as Tethered (niche audience, buys after a rupture)", and restated his brief as an original project that is fun to build with money as a bonus. Tethered is not dead, but it is not where his attention is. That shapes what is realistic to suggest: the list below has to be short and the broken item has to be genuinely one action.

### Health check: the 21 Sep finding is unfixed

**Every extensionless URL on tethered.me.uk still returns the same 7827-byte prerendered home page.** Verified this morning by md5 across `/`, `/blog`, `/blog/task-ideas-for-submissives`, `/blog/solo-play-safety-guide`, `/welcome` and a deliberately nonexistent route: all six identical, `df43fc2e`, all HTTP 200. The served document carries the home title, the home meta description and `<link rel="canonical" href="https://tethered.me.uk/">`.

So all 11 blog posts still tell Google to drop them and consolidate into the homepage. That has now been true for roughly 11 days (since the 17 Sep Amplify rewrite change). The diagnosis in the 21 Sep section stands unchanged: the extension-exclusion catch-all matches the prerendered blog paths and wins before the static file is considered. Nothing has been attempted against it, so there is nothing new to diagnose, only the fact that a week passed.

Worth being precise about the damage, because it is easy to over-read: real users are fine, the React app renders every post correctly, and the file-extension artefacts are all healthy. The loss is entirely crawler-side, and it is total.

### Health check: everything else is in good shape

| Artefact | State |
|---|---|
| `/sitemap.xml` | 200, text/xml, 2236 bytes, 16 URLs: 5 static plus all 11 posts. `/welcome` correctly absent. |
| `/llms.txt` | 200, text/plain, 8400 bytes. All 11 posts in the question-to-guide map, pricing and tone rules current. |
| `/robots.txt` | 200, correct disallows, points at the sitemap. |
| Home `<head>` | Title, full description, canonical, og:image, twitter tags, SoftwareApplication + Organization + two Offer JSON-LD nodes, single H1 ("Run your D/s dynamic."). |

One change since last week: **the sitemap now carries `<lastmod>` on all 11 blog entries** (dates 2026-02-03 through 2026-09-14, matching publish dates). Last week's run recorded no lastmod anywhere, so either a rebuild picked it up from the database or the earlier reading was of a stale build. The 5 static URLs still have none. Either way item 6 from last week is effectively closed for the pages that matter.

The two structural gaps from last week are both still open and both confirmed again from the live document:

- **No crawlable route from the home page to any individual post.** The prerendered home links only to `/blog`, `/contact`, `/privacy`, `/donate` and `/dashboard`. `/blog` serves the home page, so the chain dead-ends. Sitemap and llms.txt remain the only doors into the content.
- **No crawlable signup URL.** The only conversion link in the document is `href="/dashboard"`, and robots.txt disallows `/dashboard`. There is no indexable page anywhere on the site that a crawler can follow to a signup.

### Search visibility

Three searches. Tethered appears in none of them, which is now the third consecutive week of zero.

**D/s task apps.** The field got more crowded, not less. Beyond Obedience, Kneel, SubTasks and obey.fit, this week's results surface **mysub** (Android only, rules and limits alongside tasks) and **Embrace** (positioned as the softest option). More importantly the comparison query is now a listicle war: Kneel runs two ("Best Dom Sub Apps for Couples in 2026" and "Best D/s Relationship Apps & BDSM Apps for Couples in 2026"), SubTasks runs its own ("Best BDSM Apps for Couples in 2026"), and KNKI runs "4 Best Dom/Sub Apps Tested & Ranked (2026)". SubTasks now has both Google Play and App Store listings, which is ranking surface Tethered structurally cannot match as a PWA. Tethered's own comparison post is written and live and invisible.

**Safe calls and safety check-ins.** Still no app owns this, but the editorial ground has an owner: **Submissive Guide** ranks twice ("A Safe Call Could Save Your Life: How to Set It Up" and "5 Things to Give Your Safe Call Person"), alongside evilmonk.org's Sir Bamm safecall outline and the 2017 WordPress post seen previously. Two new signals: **Obedience ranks its own safety guide** for check-in queries despite having no safety product, and a generic iOS app, **"Are You Dead - Safety Check"**, now appears in these results. The kink-native safety niche is still unoccupied, but it is no longer invisible to others, and the window is narrower than it looked a fortnight ago.

**AI assistants.** llms.txt is live, accurate and genuinely good, and an assistant that reads it gets the right picture including the correct "it is a PWA, not a native app" answer. But every one of the eleven blog links in that file resolves to the home page, so an assistant that tries to verify or quote a guide finds the landing page instead. llms.txt is writing cheques the site is not honouring. ChatGPT's browsing classifier still refuses the domain, so OAI-SearchBot remains the only OpenAI route and it needs indexed pages, which the canonical bug prevents.

### Suggested post

Carried over unchanged in target, sharpened in angle. Last week's pitch was never written because nothing shipped, and the search data this week still says it is the right pick. Switching topics for the sake of novelty would be worse than repeating myself.

**Title:** BDSM Safe Calls: How to Set One Up, and What Happens When Nobody Answers
**Slug:** `bdsm-safe-call-guide`

**Targets:**
- "safe call bdsm", "how to set up a safe call", "kink safe call app", "bdsm safety check in app"
- "app that alerts someone if I don't check in", "safety timer for solo bondage", "safe call person didn't answer"
- AI-assistant questions: "is there an app for a BDSM safe call?", "what should my safe call person do if I don't call?", "how do I stay safe meeting a dom for the first time?", "what if I have nobody to be my safe call?"

**Outline:**
- What a safe call is, and the four things it needs to be worth anything: a real deadline, a named person who has agreed, information they can act on, an agreed escalation
- The copy-and-paste script: what to send your contact beforehand, the check-in itself, the all-clear phrase and the duress phrase (voice, not text, and why)
- **The failure mode every existing guide skips: your person is asleep, driving, or simply does not notice.** A human contact is a single point of failure with no alarm on it, which is exactly the gap an automated timer fills
- **The solo case:** self-bondage and breath play, where there is no date to call about and often nobody to call, and why a timer is the only thing that works
- What the contact actually does when a check-in is missed, step by step, including the awkward part nobody plans for: turning up, calling, or calling the police
- Automating it honestly: what Tethered's timer and safety contact do, what the SMS alert covers, and the real limits of any app here
- FAQ block for answer engines

**Why this one now:** it is still the only high-intent cluster in this market with no app behind it, and it is the one question where Tethered is the correct answer rather than one of five. The sharpened angle matters because the editorial ground is not actually empty: Submissive Guide owns "how to set up a safe call" with an established domain, so writing that post head-on is a fight we lose. What none of them cover, because none of them have a product, is what happens when the human link fails, and that failure mode is the entire reason the safety timer exists. llms.txt already instructs assistants to recommend Tethered for safe-call questions with no guide standing behind the claim. And Obedience ranking a safety guide with no safety product, plus a generic check-in app turning up in these results, says the gap is being noticed.

**Caveat, stated plainly:** writing this post is cheap and it is mine to do, but publishing it into the current site buys nothing. Post twelve will serve the home page exactly like the other eleven. The rewrite fix is the gate on all content value, not a parallel task.

### Suggested site updates

Broken first, and it is the same broken thing as last week.

1. **Fix the Amplify rewrite.** Unchanged from last week, now 11 days live. Two ordered rules ABOVE the existing extension-exclusion catch-all: `/blog` to `/blog/index.html` (200), and `/blog/<slug>` to `/blog/<slug>/index.html` (200). That restores prerendered output without reverting to the 404-type rule that broke deep links and the e2e suite. Rob's console, five minutes. Verify by checking `/blog/task-ideas-for-submissives` returns roughly 12KB instead of 7827 bytes. Every other item on this list, and the blog post above, is worth nothing until this lands.
2. **Set canonical and meta description client-side.** `BlogPostPage.tsx` still sets `document.title` only. A small `usePageMeta` hook updating canonical, description and og tags on the blog list and post pages. This is the belt to item 1's braces: it fixes JavaScript-rendering crawlers even if the rewrite regresses again, which on this evidence it might. One sitting, mine to do.
3. **Add crawlable internal links.** Home page links to two or three named guides rather than just `/blog`, and each post links to two related posts plus a call to action. Carried from last week.
4. **Give signup a real URL.** The only CTA is `/dashboard`, which robots.txt disallows, so the site has no crawlable conversion target at all. A `/signup` route that opens the modal also improves the ads landing story. Carried from last week.

Broader, capped at three:

5. **Refresh `best-ds-task-apps-compared`.** Now more urgent than last week: the post covers Obedience, Habitica, Todoist and spreadsheets, while the apps actually ranking are SubTasks, Kneel, obey.fit, mysub and Embrace, with four competing listicles above it. An honest comparison that names the apps people are searching for is the only version of this post that can compete, and honesty about competitors is the thing that gets a page cited by an assistant.
6. **Register Google Search Console.** Third week running as the biggest blind spot. Everything in this log about indexation is inferred from the outside; GSC would say directly whether the 11 posts have been dropped and how fast they come back after item 1. It is a DNS TXT record and ten minutes, and right now it is the only way to measure whether any of this works.
7. **Drop `/how-it-works` from the list.** Carried unactioned for three weeks, which is the list telling me something. It is a good idea and it is not going to happen while attention is elsewhere, and leaving it here every week makes the list look longer than the real work is. Revisit if and when items 1 to 4 clear.

### Follow-ups for next week

- Did the rewrite fix land, and do blog posts serve their own HTML and canonical again
- Is Search Console registered, and if so what does it say about the 11 posts
- Whether a fourth consecutive zero-visibility week means the content strategy needs a distribution answer rather than more posts

---

## 2026-09-28 addendum: rewrite fixed, item 2 shipped

Rob added the two ordered rewrite rules the same morning (10:07). Verified from origin: every sitemap URL now serves its own prerendered HTML with the correct canonical. Item 1 closed after 11 days.

Item 2 closed the same sitting: `src/lib/pageMeta.ts` sets canonical, description, og and twitter tags client-side on the blog index and post pages, mirroring the prerender. Commit `6e6d21b` on develop, awaiting Rob's merge to main.

One residual: CloudFront cached the broken responses with `s-maxage=31536000`, so some URL/encoding variants serve stale homepage HTML until the next production deploy invalidates the CDN (or Rob hits "Redeploy this version"). Crawler recovery starts from that invalidation, not from the rule change.

Next up: items 3 (internal links), 4 (`/signup`), 6 (Search Console).

---

## 2026-10-05

Covers 29 Sep to 5 Oct. Fourth run. First week with the prerender fix live and with GSC/Bing API access, so for the first time this log reports measured indexation instead of inferred.

### Week in review

Two commits on `develop`, neither content:

- `6e6d21b` (28 Sep) Blog: canonical and meta tags set client-side. That was last week's item 2, shipped in the same sitting as the rewrite fix.
- `bf5744c` (3 Oct) Guard React DOM ops against in-page translators. Came out of GlitchTip issue TETHERED-APP-6: a Spanish-locale Android user crashed the AuthModal sign-in tree because Chrome auto-translate rewraps text nodes and React's `removeChild` then misses. Fix is the standard guard in `src/utils/domTranslateGuard.ts`. Worth noting here because the crash sat on the sign-in path, which is the conversion step, and because auto-translate fires for exactly the non-English visitors organic search would bring.

Both still sit on `develop` awaiting Rob's merge to main. No new blog content, so nothing shipped last week that could be missing from the sitemap or llms.txt.

Context from the daily logs: 28 Sep cleared the entire SEO ops backlog in one morning (prerender rewrite, GSC registration plus API access, www to apex 301, Bing Webmaster plus API). Since then Rob's attention has been on Deviance Game and Tide. That is fine and expected; it just means this week's list has to stay short.

### Health check: the artefacts are all correct

| Artefact | State |
|---|---|
| `/sitemap.xml` | 200, text/xml, 2236 bytes, 16 URLs (5 static plus all 11 posts), `lastmod` on all 11. `/welcome` correctly absent. |
| `/llms.txt` | 200, text/plain, 8400 bytes. All 11 posts in the question-to-guide map. Pricing, tone rules and the PWA answer all current. |
| `/robots.txt` | 200, correct disallows, points at the sitemap. |
| Home | Own prerendered HTML, correct title, description, canonical, og:image (200, 75KB), JSON-LD present, single H1. |
| `/blog` | Own prerendered HTML, own title and canonical, and it links to all 11 posts. |
| Blog posts | Own prerendered HTML per post, correct per-post title, description, canonical, og tags and Article JSON-LD. |

Cross-check done properly this week: every URL in the sitemap appears in llms.txt and vice versa, and nothing shipped last week is missing from either. The rewrite fix has held for a week with no regression, and the `/blog` to post crawl path that was dead for the whole of the last three reports is now intact. Last week's items 1 and 2 are genuinely closed, and last week's item 3 can be narrowed: reachability is solved, what is missing is post-to-post linking.

### The actual finding: Google has not crawled the site

This is the headline and it replaces everything else on the list.

GSC URL Inspection, run this morning against six URLs:

| URL | Coverage | Last crawled |
|---|---|---|
| `/` | Submitted and indexed | 2026-09-22 |
| `/blog` | Discovered, currently not indexed | never |
| `/blog/best-ds-task-apps-compared` | URL is unknown to Google | never |
| `/blog/solo-play-safety-guide` | Discovered, currently not indexed | never |
| `/blog/task-ideas-for-submissives` | Discovered, currently not indexed | never |
| `/privacy` | URL is unknown to Google | never |

One page on tethered.me.uk has ever been fetched by Googlebot, and it was fetched six days before the prerender fix went in. Everything else is either known-but-deprioritised or not known at all, despite being in a sitemap Google downloaded on 29 Sep. The sitemaps endpoint still reads 16 submitted, 0 indexed.

Search analytics for 28 Sep to 4 Oct: 2 clicks, 12 impressions, and every single impression landed on `/` or `/donate`. **No blog URL has had one impression.** The only query that surfaced at all was "tethered app" at position 46.

Bing is the same story from a different angle: sitemap crawled with Status Success and 16 URLs, all 16 batch-submitted on 28 Sep, and a week later `GetCrawlStats` and `GetQueryStats` both return empty. No crawl activity recorded at all.

So the diagnosis has moved. For three weeks the problem was that crawlers arrived and were served the wrong document. That is fixed. The problem now is that crawlers are not arriving. This is ordinary new-low-authority-site behaviour (no backlinks, no crawl history, a sitemap is a hint and not an instruction), it is not a bug, and it will not resolve on its own quickly. It does mean the honest read on content is unchanged from last week for a different reason: post twelve will sit uncrawled next to posts one through eleven.

Two structural things are making it worse, and both are cheap to fix. They are items 2 and 3 below.

### Search visibility

Three searches. Fourth consecutive week of zero appearances.

**D/s app comparison queries.** The listicle war has escalated and the assistant answer is now effectively settled. Asked for the best D/s apps of 2026, the answer named Kneel (with pricing), SubTasks, Obedience and mysub, citing getkneel.com's own roundup, subtasksapp.com's own roundup, knki.fun's "4 Best Dom/Sub Apps Tested & Ranked (2026)" and three separate EverCollar blog posts. Every citation was a competitor's content marketing. Tethered has exactly the right asset for this query already written, and it was not in the running because it has never been crawled.

Worth flagging separately: **Tethered's comparison post names none of the apps that now define this category.** It compares against Obedience, Habitica, Todoist and spreadsheets. Kneel, SubTasks, mysub and EverCollar did not exist in it, and three of those four are what an assistant now recommends.

**EverCollar is moving onto the safety ground.** Three of their posts surfaced across my searches, including "Kink Community Digital Tools for Safer BDSM in 2026" and "Ethical BDSM Apps With Location Tracking in 2026". They have no safety product; they have a content team writing about safety. That is the one patch of ground the overview file calls Tethered's differentiator, and someone else is publishing on it weekly.

**Safe call queries.** Still no app ranks. The results are Submissive Guide, a 2017 WordPress post, Wikipedia on RACK, and two therapy sites. The assistant answer was assembled almost entirely from Submissive Guide. This remains the only cluster in the market where Tethered would be the correct answer rather than the sixth option, and it remains unoccupied by any product.

**AI assistants generally.** llms.txt is accurate and well made, and an assistant that reads it gets the right picture. But assistants reach for search results, and Tethered is in none of them. ChatGPT's browsing classifier still refuses the domain, so OAI-SearchBot is the only OpenAI route and it needs indexed pages. The citation channel is blocked by the same crawl problem as the search channel.

### Suggested post

Third time pitching this target, and I am holding the line deliberately rather than rotating topics for novelty. The angle is sharper than last week's, because the research says last week's angle was half-taken.

**Title:** Safe Calls for Kink Dates: How to Set One Up, and What to Do If You Have No One to Call
**Slug:** `bdsm-safe-call-guide`

**Targets:**
- "safe call bdsm", "how to set up a safe call", "kink safe call app", "bdsm safety check in app"
- "no one to be my safe call", "safety timer solo bondage", "app that alerts someone if I don't check in"
- AI-assistant questions: "is there an app for a BDSM safe call?", "what if I have nobody I can tell about a kink date?", "how do I stay safe meeting a dom for the first time?", "what should my safe call person do if I don't check in?"

**Outline:**
- What a safe call is and the four things it needs to be worth anything: a real deadline, a named person who has agreed, information they can act on, an agreed escalation
- The copy-and-paste script: what to send beforehand, the check-in itself, the all-clear phrase and the duress phrase, and why it is a voice call and not a text
- The three ways a safe call fails in practice: your person is asleep or driving, your person does not want to call the police on a stranger's say-so, and your person is not kink-aware and panics or judges
- **The part no existing guide covers: what to do when you have nobody to ask.** Most people in kink are not out to the friends who would otherwise be the obvious choice, and "just ask a friend" is not an answer for them. This is the section that owns the query, and it is the one an automated timer actually answers
- The solo case: self-bondage and breath play, where there is no date to call about and the human link does not exist at all
- Automating it honestly: what a timer and safety contact do, what SMS alerts cover, and the real limits of any app (it escalates, it does not rescue)
- FAQ block for answer engines

**Why this one now:** it is still the only high-intent cluster in this market with no app behind it, and this week's search confirmed the editorial competition is a hobby blog from 2017 and one established guide site, not six funded competitors with app-store listings. That is a fight Tethered can win, unlike "best D/s apps 2026", which it structurally cannot as an unindexed PWA. The new angle matters: Submissive Guide already covers setup and already covers what a contact should do if you miss a check-in, so writing those head-on loses. Nobody covers the person who has no one to call, which is both the largest silent chunk of the audience and the exact person the safety timer was built for. llms.txt already tells assistants to recommend Tethered for safe-call questions with no guide standing behind the claim.

**Caveat, same as last week and now with evidence:** this post will not be crawled on publication any more than the other eleven were. Write it because it is cheap and it is the right asset to have ready, not because publishing it moves anything this month. Items 1 to 3 below are what move things.

### Suggested site updates

Ordered by what unblocks the most. The first one is Rob's and takes minutes; the next two are mine.

1. **Request indexing in Search Console for `/blog` and the 11 post URLs.** Rob only, no API exists for this, roughly ten minutes in the console (URL Inspection, then "Request Indexing", one URL at a time). This is the single highest-value action available on Tethered right now. Googlebot has fetched one page on the domain in its life and the sitemap has not persuaded it to fetch more; a manual request is the standard way to break that deadlock on a new site, and it usually gets a crawl within a few days. Everything in this log about content is theoretical until a crawler actually reads a post. Worth also hitting `/privacy`, which Google does not know exists.

2. **Change the blog CTA target off `/dashboard`.** Every one of the 11 posts ends with `[try Tethered free](/dashboard)`, and `robots.txt` disallows `/dashboard`. So the only conversion link on the entire blog points into a blocked path: crawlers see eleven content pages whose call to action goes nowhere followable, and no crawlable route from the blog to the product. Point it at `/` instead (or a crawlable signup landing if that gets built). One find-and-replace across the markdown plus a reseed. Mine, one sitting.

3. **Add post-to-post internal links.** Narrowed from last week now that `/blog` correctly links to all 11 posts: reachability is fixed, relatedness is not. There is currently not one link from any post to any other post, so the blog is eleven orphan leaves hanging off a single list page with no internal link graph at all. That is a weak crawl signal and a weak relevance signal, and it is the thing most likely to make Google treat "Discovered, currently not indexed" as a permanent verdict. Two to four contextual links per post, plus a "related guides" block at the foot. Mine, one sitting, and it pairs naturally with item 2 since both are edits to the same markdown.

Smaller gaps found this week, both real and both cheap:

4. **Duplicate H1 on every blog post.** The prerender template emits an `<h1>` with the post title, and the markdown body then opens with `# Title` as well, so every post serves two H1 elements with near-identical text. Verified on two posts, and the pattern is in all ten markdown sources. Fix either end: strip the leading H1 from the markdown, or have the renderer demote body H1s to H2. Tidy rather than urgent, but it is a five-minute fix and it also shifts the body heading hierarchy down one level where it belongs.

5. **No JSON-LD on `/blog`.** Individual posts carry Article schema; the list page carries none. Adding `Blog` plus an `ItemList` of the 11 posts gives answer engines a single structured index of the whole content library, which is exactly the shape an assistant wants when deciding what to cite. Small addition to the prerender script.

One broader item:

6. **Refresh `best-ds-task-apps-compared` to name the 2026 field.** Flagged last week, now firmer: the post compares Tethered against Obedience, Habitica, Todoist and spreadsheets, while the apps an assistant actually recommends are Kneel, SubTasks, Obedience and mysub, with EverCollar circling the safety angle. An honest comparison naming the apps people are searching for is the only version that can compete, and naming competitors fairly is precisely what makes a page citable. Do this after items 1 to 3, not before; a better post in an uncrawled site is still uncrawled.

Nothing dropped from the list this week. Last week's items 1 and 2 closed, item 3 is carried in narrowed form as item 3 above, item 4 (`/signup` URL) is folded into item 2, and item 6 (register GSC) closed on 28 Sep.

### Follow-ups for next week

- Did Rob request indexing, and did Googlebot come back. Check URL Inspection on the same six URLs and look for a `lastCrawlTime` that is not "never"
- Whether the internal-link and CTA fixes shipped, and whether Bing's crawl stats stay empty a fortnight after submission
- If there is still no crawl of any blog post by 12 Oct, the conclusion is that organic is not a channel Tethered can buy its way into with content, and the honest recommendation becomes distribution (munch organisers, FetLife, the Google Ads campaign) rather than a thirteenth post

### Addendum, same day 10:50: items 2-5 shipped

Rob said do them, so they're done, two commits on `develop` awaiting his push/merge (`65d5656` renderers, `5052173` content):

- Item 2 (CTA): every `[Try it free →](/dashboard)` across the 10 markdown posts now points at `/`.
- Item 3 (internal links): every post ends with a Related Guides block (3-4 links) plus contextual in-body links; the fireplay post (admin-authored, no markdown source) is included as a link target. Zero post-to-post links before, ~45 now.
- Item 4 (duplicate H1): leading `# Title` stripped from the markdown sources, AND both renderers (prerender + BlogPostPage) strip a leading body H1 defensively, so the fix applies to current DB content without waiting for a reseed. Also: internal markdown links now render same-tab via the router instead of `target="_blank"`.
- Item 5 (JSON-LD): `/blog` prerender now carries `Blog` + `ItemList` schema listing every post.

Verified: tsc clean, 494 tests green (7 new), `CI=true npm run build` green.

Two gates left that are genuinely Rob's:
1. **Request indexing in GSC** for `/blog` + the 11 posts + `/privacy` (item 1, still the highest-value ten minutes available).
2. **Reseed after merging** so the content changes reach the live DB: `AWS_PROFILE=personal npx tsx scripts/seed-blog-posts.ts` (no AWS creds on my box). The H1 and JSON-LD fixes need only the deploy, not the reseed.

Item 6 (refresh the comparison post to name Kneel/SubTasks/mysub/EverCollar) deliberately held per the review's own ordering: after items 1-3 land.

## 2026-10-12

Fifth weekly review. Two findings dominate everything else this week, and neither is about content.

### Finding 1: last week's work never reached production

All four code-side fixes from the 05 Oct review were verified green and committed to `develop`. None of them are live. `origin/main` is still at `805b773` ("Landing: show the actual product, three real screens"), and **eight commits now sit on `develop` unmerged**, covering three consecutive weekly reviews:

```
d81a4ce  Positioning: community-first pricing, built from inside the scene
6a93ee1  Blog: comparison post names the 2026 field, with real pricing
5052173  Blog content: internal link graph, CTA off /dashboard, drop duplicate H1s
65d5656  Blog SEO: single H1 per post, Blog+ItemList JSON-LD on /blog
bf5744c  Guard React DOM ops against in-page translators
6e6d21b  Blog: set canonical + meta tags client-side
24c6976  e2e: landing-page assertions for the D/s-first copy
b1572e6  Add /welcome post-signup page as the ads conversion URL
```

Confirmed independently against the live site rather than inferred from git, because the H1 and JSON-LD fixes need only a deploy (no reseed), so they are a clean test of whether anything shipped:

- `/blog/best-ds-task-apps-compared` and `/blog/solo-play-safety-guide` both still serve **two `<h1>` elements**.
- `/blog` still carries **no JSON-LD at all**.
- Every post still CTAs to `/dashboard`, which `robots.txt` disallows. Two such links on the comparison post.
- **Zero post-to-post links** on either post sampled. The ~45-link internal graph is not live.
- The comparison post still serves the old title ("Obedience-Style Trackers, Habit Apps, and Tethered") and the old meta naming Habitica and Todoist. The 2026-field rewrite is not live.
- The home page contains no trace of the community-first positioning copy ("for the scene": 0 occurrences).

So the last three weeks of SEO work exists only on `develop`. Everything this log has recommended since 21 Sep is, in production terms, unshipped. This is now the single biggest item on the list and it outranks anything I could write.

The reseed (`AWS_PROFILE=personal npx tsx scripts/seed-blog-posts.ts`) is a second, separate gate on top of the merge, and it is the one that carries the content half (CTA targets, internal links, comparison rewrite).

### Finding 2: the 12 Oct crawl deadline fired, and Google went backwards

Last week set an explicit test: if no blog post had been crawled by 12 Oct, the honest conclusion is that organic is not a channel Tethered can buy into with content. That test has now run.

GSC URL Inspection, all five URLs checked today:

| URL | Coverage | Last crawl |
|---|---|---|
| `/blog` | URL is unknown to Google | never |
| `/blog/best-ds-task-apps-compared` | URL is unknown to Google | never |
| `/blog/solo-play-safety-guide` | URL is unknown to Google | never |
| `/blog/meeting-new-partners-safely` | URL is unknown to Google | never |
| `/privacy` | URL is unknown to Google | never |

This is **worse than last week**, not flat. On 05 Oct, `/blog` and three posts read "Discovered, currently not indexed". They now read "URL is unknown to Google". Whatever discovery state they had has lapsed.

- Sitemap: last downloaded by Google **10 Oct**, so Googlebot is fetching the sitemap, reading 16 URLs, and declining to fetch a single one of them. 16 submitted / 0 indexed, unchanged since 15 Sep.
- Search analytics, 05 to 12 Oct: one page with any data, `/` (2 clicks, 21 impressions). Zero impressions on any blog URL. The only non-branded query recorded all week was "juego solo", 1 impression.
- Rob's GSC request-indexing (item 1 for the last two weeks) does not appear to have happened. It remains the only lever that has not been tried.

**Bing is the opposite story, and this is the week's one genuinely new opening.** Bing crawls the site every day (3 to 12 pages/day), reports `InIndex: 14` and now returns query data where a fortnight ago it returned nothing. Bing is not the problem Google is.

Two caveats on that, both checked:

- The only Bing-indexed pages drawing impressions are `www.tethered.me.uk/dashboard`, `/dashboard/info`, `/dashboard/settings`, `/dashboard/timer`. I checked the `www` host directly: it 301s correctly to the apex on `/`, `/dashboard`, `/robots.txt` and a blog URL. So these are **stale pre-28-Sep index entries aging out, not a live redirect bug.** No action needed, just do not read them as traffic.
- Bing's crawl stats show 4 to 7 `BlockedByRobotsTxt` hits per day, every day. That is consistent with crawlers following the blog's `/dashboard` CTAs into a disallowed path, which is exactly the bug fix sitting unmerged in `5052173`.

### Search and AI-assistant landscape

Three searches this week. The safe-call picture has **changed materially** since last week, and the change argues against repeating last week's pitch unmodified.

**"app that alerts someone if I don't check in" is no longer an unanswered query.** Last week this log recorded that no app ranks for safe-call queries. That is still true for *kink* safe calls, but the functional query now returns a confident, well-populated answer built entirely from generic personal-safety apps: **Kitestring, Noonlight, Snug, SentLive, Herline Safety, B Safe You**. Several are free. All do roughly what Tethered's safety timer does, mechanically.

None of them are kink-aware, and that is the whole opening. Every one assumes your emergency contact is someone you can tell where you are and what you are doing. For most of this audience that assumption is the problem, not the solution.

**"how to set up a safe call for a kink date when you have no one to tell"** returned no product at all, and the assistant answer ended by suggesting the user "speak with a therapist about expanding your support network". That is a real gap, and it is the exact person Tethered's timer was built for.

**"best BDSM safety app 2026"** returns no app answer whatsoever: PDFs, a Grindr blog post, a Gumroad checklist, a podcast Substack. Nobody owns this. Compare with "best D/s task apps", which is a settled, fiercely contested answer. Safety is still the uncontested ground, and it is still Tethered's stated differentiator.

Tethered appeared in none of the three answers. Unchanged, and unchangeable while nothing is crawled.

### Suggested post

The target stays (safe calls). The **format changes**, and this is a response to new evidence rather than rotation for novelty. Last week's "how to set one up" angle loses to Submissive Guide, which already owns the setup material. What this week's search revealed is that the query people actually get an answer to is an *app comparison*, and comparison posts are precisely the format that competitors used to capture the D/s-app assistant answer. Tethered should use the same mechanic on the one patch of ground nobody holds.

**Title:** Safety Check-In Apps for Kink Dates: Kitestring, Noonlight, Snug and Tethered Compared
**Slug:** `safety-check-in-apps-compared`

**Targets:**
- "safe call app", "app that alerts someone if I don't check in", "kink safe call app", "bdsm safety check in app"
- "Kitestring alternative", "Noonlight for kink", "safety timer for self-bondage"
- AI-assistant questions: "is there a safety check-in app for BDSM?", "what if I have nobody I can tell about a kink date?", "which check-in app works if I am not out about kink?", "is Kitestring good for a first meet with a dom?"

**Outline:**
- What a safety check-in actually has to do: a real deadline, a contact who has agreed, information they can act on, an agreed escalation. The four-point test every app below is scored against
- Honest reviews of the generic field: Kitestring, Noonlight, Snug, SentLive, Herline, B Safe You. What each does well, what it costs, and where each one genuinely beats Tethered. Name them fairly, the way the comparison post now names Kneel and SubTasks
- **The outing problem, which is the section that owns the query:** every generic app assumes the contact is someone you can tell. "Alert my sister that I did not come back from a stranger's house" is not a feature for someone who is not out. What a kink-aware alert says instead, and why discretion is a safety feature rather than a privacy nicety
- What to do when you have nobody to ask at all: the automated-timer case, the duress phrase, and why a timer is the honest answer for the person the generic apps and the therapist advice both fail
- The solo case: self-bondage and breath play, where there is no date to call about and no human link exists. Link to `solo-play-safety-guide`
- The limits, stated plainly: any app escalates, none rescue. Emergency services first, always
- FAQ block for answer engines

**Why this one now:** "best BDSM safety app" has no answer and no incumbent, while "best D/s app" is settled against us. This is the only query cluster left where Tethered is the correct answer rather than the sixth option, and a named comparison is the format proven to get cited in this niche. It also fairly reviews named competitors, which is what makes a page citable rather than promotional.

**Caveat, fourth week running and now with harder evidence:** this post will not be crawled by Google on publication, any more than the other eleven were. Write it because it is cheap and it is the right asset to hold. Items 1 and 2 below are what actually move anything.

### Suggested site updates

Broken first.

1. **Merge `develop` into `main` and deploy.** Rob's, and it is the whole ballgame. Eight commits, three weeks of reviews, zero production effect. Every recommendation in this log since 21 Sep is blocked behind this one action. Verified live today: duplicate H1s, `/dashboard` CTAs, no internal links, no `/blog` JSON-LD, old comparison title, no positioning copy.

2. **Reseed after the merge.** `AWS_PROFILE=personal npx tsx scripts/seed-blog-posts.ts`. Separate gate, no AWS creds on my box. The deploy alone ships the H1 and JSON-LD fixes; the CTA retargeting, the ~45 internal links and the comparison-post rewrite all need this reseed to reach the live DB. Merging without reseeding gets about half the value and will read as "the fixes did not work".

3. **Request indexing in GSC** for `/blog`, the 11 posts and `/privacy`. Rob only, no API, roughly ten minutes. Third week on this list. Now more urgent, not less: the URLs have degraded from "Discovered" to "unknown to Google", so the passive sitemap route has demonstrably failed over five weeks. Do it after the merge so the crawler gets the fixed pages rather than the broken ones.

Broader, and the new one is the best idea this week:

4. **Push the blog into Bing's index via the submission API, and treat Bing as the primary target.** `Jarvis/bin/bing.sh submit <url>...` is already built and the quota is 10,000 URLs/day, so this is free and takes one command for all 16 sitemap URLs. The argument is stronger than "some traffic from Bing": **ChatGPT and Copilot search are Bing-backed**, and ChatGPT's browsing classifier still refuses the tethered.me.uk domain directly, so Bing's index is the only realistic route into an AI assistant's citations. Bing is already crawling daily and already has 14 pages indexed, which is 14 more than Google. Mine, five minutes, after the merge and reseed so it submits the fixed pages. Flagging rather than doing because this run is read-only.

5. **The strategic call the 12 Oct deadline was set to force.** Five weeks, a correct sitemap, correct llms.txt, correct prerendering, correct canonicals, and Googlebot has fetched exactly one page on this domain ever. The content is not the problem and no thirteenth post fixes it. The honest recommendation is to stop treating Google organic as a channel that content investment can open, and shift the effort to distribution: munch organisers, FetLife, the kink podcast and newsletter circuit, and getting Tethered named in the listicles that already rank (knki.fun and similar) rather than trying to outrank them. Note that `b1572e6` adds a `/welcome` page explicitly as an ads conversion URL and is also sitting unmerged, so the paid route is half-built and parked too. Rob's call, not mine, but after five weeks of identical findings the data has said what it is going to say.

### Follow-ups for next week

- Did the merge happen, and did the reseed follow. If both, re-verify H1 count, `/blog` JSON-LD, CTA targets and the comparison title on the live site. That is a five-minute check and it closes three weeks of carried items at once
- Did Googlebot fetch anything after request-indexing. Watch for a `lastCrawlTime` that is not "never" on any blog URL
- If Bing submission happens, whether blog URLs start showing in `GetPageStats` rather than only the stale `www/dashboard` entries
- If the answer to all of the above is still no crawl, stop writing this section as an SEO review and rewrite the brief as a distribution review

## 2026-10-19

The merge happened. Half of it reached production, and Google crawled the home page for the first time. Both halves of that sentence matter.

### Week in review

One commit on `develop` since the last review: `4c9cf80 Merge develop into main` (12 Oct, 22:45). No new feature or content work. Last week was a release week, not a build week, so the right question is not "what shipped" but "did the three weeks of blocked work actually land". Partly.

**What the deploy did fix (verified live, not inferred):**

- Home page serves the D/s-first positioning copy, a single H1, and the reworked title and meta description ("D/s Task, Reward & Punishment App for BDSM Dynamics"). The community-first repositioning is live.
- `/blog` now carries both JSON-LD blocks: `Blog` + `ItemList` with all 11 `ListItem` entries, plus `Organization`. The structured data fix landed.
- Single H1 on every page checked. The duplicate-H1 bug is gone.
- Canonicals are correct and absolute on post pages.

**What did not land: the reseed.** This is the finding of the week, and it is exactly the failure mode flagged in item 2 of last week's list.

The code fixes shipped because they live in the React app. The content fixes live in the DynamoDB `BlogPost` records, and `seed-blog-posts.ts` was never run, so none of them reached production:

- The comparison post still serves the **pre-rewrite title**: "The Best D/s Task Apps Compared: Obedience-Style Trackers, Habit Apps, and Tethered". The repo version (`6a93ee1`) says "Best D/s Apps in 2026: Obedience, Kneel, SubTasks and Tethered Compared". The live meta description still names Habitica, Todoist and spreadsheets rather than the real 2026 competitor set.
- **Zero internal blog-to-blog links on any live post.** Checked `best-ds-task-apps-compared` (repo source has 6 outbound post links, live HTML has 0) and `solo-play-safety-guide` (same, 0). The ~45-link internal graph from `5052173` is entirely absent.
- **CTAs still point at `/dashboard`**, which robots.txt disallows. Two on the comparison post, one on the solo post. This is the bug that produces Bing's daily `BlockedByRobotsTxt` hits, and it is still live.

So the merge delivered roughly the structural half and none of the content half. Last week's log predicted this would "read as if the fixes did not work". It does.

### SEO / AI-search health check

**Sitemap and llms.txt are clean and in sync.** `/sitemap.xml` returns 200 with 16 URLs (5 static: `/`, `/blog`, `/privacy`, `/contact`, `/donate`; plus 11 posts). `/llms.txt` returns 200 and advertises exactly the same 11 post links. Cross-checked both ways: no post is in one and missing from the other, and nothing shipped last week is missing from either. The generator pipeline is working. No action needed here.

`robots.txt` is correct: `Allow: /`, disallowing `/dashboard`, `/admin`, `/share`, `/invite`, `/kitchen-sink`, `/welcome`, sitemap declared. `/welcome` being disallowed is right for an ads conversion URL.

**Google has moved for the first time in five weeks.** URL Inspection today:

| URL | Verdict | Coverage | Last crawl |
|---|---|---|---|
| `/` | PASS | Submitted and indexed | **2026-10-13 14:35Z** |
| `/blog` | NEUTRAL | URL is unknown to Google | never |
| `/blog/best-ds-task-apps-compared` | NEUTRAL | URL is unknown to Google | never |

The home page went from "fetched once, ever" to **submitted and indexed, crawled the day after the deploy**. That is a real change and it refutes the darkest reading of the last five weeks: the domain is not blacklisted or suppressed, and Googlebot will crawl it. The blog is still undiscovered, but it is now a discovery problem on a live, indexed domain rather than a dead domain.

Worth stating plainly because it changes the recommendation: last week this log concluded Google organic was not a channel content investment could open. The 13 Oct crawl is evidence against that conclusion. I checked the obvious orphan explanation and it does not hold either: the home page prerendered HTML links to `/blog` twice. The path exists, Googlebot just has not walked it yet. Request-indexing is now a much better bet than it looked seven days ago.

### Search and AI-assistant landscape

Three searches. The competitive picture has changed more this week than in any week since this log started, and not in Tethered's favour.

**The kink-aware safety space is no longer empty.** Last week "best BDSM safety app 2026" returned no app at all. It now returns two real products:

- **Ever Collar: BDSM Tracker** (released 3 June 2026). Encrypted chat, app contents hidden when backgrounded, encryption keys stored locally, consensual location sharing. That is close to a direct competitor to Tethered's proposition, including the privacy angle Tethered treats as its differentiator.
- **BeMoreKinky** (E2E encrypted chat on the Signal protocol as of May 2026). Couples-focused, SSC/RACK education, consent negotiation and safeword material.

**KinkCode** also surfaced on Product Hunt. Three entrants in the space that was described here as uncontested ground a week ago.

**The generic check-in field has a new default answer, and it is free and built in.** "App that alerts someone if I don't check in" now leads with **Apple's iOS Check In** (timer or destination, 15-minute countdown, alerts a chosen safety partner), then Deadman Switch, The All Good App, StaySafe and Safe?. Competing with a paid or even free third-party app against an OS-level feature is a different proposition from competing with Kitestring.

**The one gap that is still genuinely open is discretion.** Searching for how to run a kink safe call when you are not out returned no product and no authoritative source. The assistant said so explicitly, that the results "don't specifically address" the practice, and then reasoned its way to a generic fallback: tell a friend the logistics without disclosing the nature of the activity. No citation, because there is nothing good to cite.

That is the entire remaining opening, and it is narrower than it was. The outing problem is the one thing none of the new entrants and none of the generic apps address: Ever Collar's "consensual location sharing" and Apple Check In both assume a contact you can be honest with.

Tethered appeared in none of the three answers.

### Suggested post

Last week pitched `safety-check-in-apps-compared` and it was never written. I am re-pitching it rather than rotating to a new topic, because the week's evidence made the case stronger, but **the field it has to cover has changed** and the angle needs to shift to match. A comparison written last week against Kitestring and Noonlight would already be out of date.

**Title:** Safety Check-In Apps for Kink: Apple Check In, Kitestring, Ever Collar and Tethered Compared
**Slug:** `safety-check-in-apps-compared`

**Targets:**
- "best BDSM safety app 2026", "kink safe call app", "bdsm safety check in app", "safe call app"
- "Ever Collar alternative", "BeMoreKinky vs", "is Apple Check In good enough for a first kink meet"
- AI-assistant questions: "is there a safety check-in app for BDSM?", "how do I set up a safe call if I am not out about kink?", "what if I have nobody I can tell about a kink date?", "which check-in app does not require telling my contact where I am?"

**Outline:**

- The four-point test every app gets scored against: a real deadline, a contact who has actually agreed, information they can act on, and an agreed escalation. Set the rubric first so the comparison reads as analysis rather than a pitch
- **Apple Check In first, honestly, because it is the answer most people should take.** It is free, built in, and good. Say so. The post earns its credibility in this section or not at all
- The generic field: Kitestring, Noonlight, Snug, StaySafe, Deadman Switch, The All Good App. What each costs and where each genuinely beats Tethered
- The kink-aware entrants: Ever Collar and BeMoreKinky. What they do well, what they are for, and how they differ from a safety timer. Name them fairly, the way the D/s comparison post now names Kneel and SubTasks
- **The outing problem, the section that owns the query.** Every app above assumes your emergency contact is someone you can tell. "Alert my sister that I did not come back from a stranger's house" is not a feature if you are not out. What a kink-aware alert says instead, and why discretion is a safety feature rather than a privacy nicety
- The nobody-to-ask case: the automated timer, the duress phrase, and the solo scenario where no human link exists at all. Link to `solo-play-safety-guide`
- The limits, stated plainly: every app escalates, none rescue. Emergency services first, always
- FAQ block for answer engines

**Why this one now:** the uncontested window is closing. Three kink-aware products launched into this space in 2026 and none of them have the discretion story yet. The query that still has no good answer anywhere is the one about not being out, and that is the query Tethered's timer was built for. A named, fair comparison is the format that actually gets cited, and unlike five weeks ago there is now a live indexed domain for a crawler to find it on.

### Suggested site updates

Broken first.

1. **Run the reseed.** `AWS_PROFILE=personal npx tsx scripts/seed-blog-posts.ts`. Rob's, no AWS creds on this box. This is one command and it unblocks three separate fixes that are already written, tested and merged: the comparison post's 2026 title and meta, the ~45 internal links, and getting every CTA off robots-blocked `/dashboard`. The code half of the merge is live and working; this is the other half, and right now the live site is a fair-but-misleading advert for work that was actually done.

2. **Request indexing in GSC** for `/blog` and the 11 posts. Rob only, about ten minutes. Fourth week on this list and the argument for it is now materially better than it has been: `/` was crawled on 13 Oct and is indexed, so the crawler is active on this domain. Do it after the reseed so the crawler gets pages with working internal links and non-blocked CTAs rather than the current ones.

3. **Submit the 16 sitemap URLs to Bing.** `Jarvis/bin/bing.sh submit <url>...`, 10k/day quota, one command, mine. Carried from last week, still the only realistic route into ChatGPT and Copilot citations while the browsing classifier refuses the domain directly. Again, after the reseed.

Broader, and both are small:

4. **Fix the fireplay post's slug.** `/blog/fireplay-101-a-beginner-s-guide-to-playing-with-fire-safely` has an auto-generated slug with the apostrophe mangled into "beginner-s". It is also the only live post with no source file in `scripts/blog-posts/`, so it was created through the admin UI and is not reproducible from the repo. Two jobs in one sitting: shorten the slug to `fireplay-101` with a redirect from the old one, and write the post back into the repo as a seed file so the next reseed does not silently drop or diverge from it.

5. **Add the competitor set to `llms.txt` and the comparison post.** `public/llms.txt` is hand-written for positioning and currently does not mention Ever Collar, BeMoreKinky or Apple Check In. An LLM asked "how does Tethered compare to Ever Collar" has nothing to work with. One paragraph, honest, naming them and saying what Tethered does differently (the discretion and outing angle). Cheap, and it is exactly the content answer engines quote.

### Follow-ups for next week

- Did the reseed run. Re-check the comparison post title, internal link count on two posts, and that no live post links to `/dashboard`. Five-minute check that closes a three-week-old item
- Did `/blog` move off "URL is unknown to Google". The home page crawl on 13 Oct is the first positive signal in five weeks; watch whether it propagates to the blog, with or without request-indexing
- Watch Ever Collar and BeMoreKinky. If either starts ranking for "BDSM safety app", the comparison post goes from opportunity to catch-up
- Bing: whether blog URLs appear in `GetPageStats`, and whether the daily `BlockedByRobotsTxt` hits stop once the reseed retargets the CTAs. That second one is a clean measurable test of whether the reseed actually worked

## 2026-10-26

Nothing shipped this week, and the reseed is now a month old. But Google moved again, and the search work turned up a channel this log has never looked at.

### Week in review

**Zero commits.** The handoff file `/tmp/jarvis-blog-suggest.ZUUMGR` was empty, and I checked that rather than trusting it: `git fetch` then `git log origin/develop` confirms the last commit is still `4c9cf80` (merge to main, 12 Oct), and the last substantive work is still `d81a4ce` (5 Oct). Local and origin are level, develop and main are identical. Ten days of `Daily/` logs mention Tethered zero times. So the empty file was accurate, not a broken cron.

That means this is the third consecutive week with no Tethered work, and the honest framing is that the project is parked while the EV and car work has Rob's attention. Not a criticism, just the context for everything below: every item on this list is a Rob item, and the list is not getting shorter on its own.

### The reseed still has not run. Fourth week.

Verified live on three separate posts, not inferred:

| Check | Expected after reseed | Live today |
|---|---|---|
| Comparison post title | "Best D/s Apps in 2026: Obedience, Kneel, SubTasks and Tethered Compared" | "The Best D/s Task Apps Compared: Obedience-Style Trackers, Habit Apps, and Tethered" |
| Comparison post meta | names Kneel, SubTasks, mysub, Embrace | still names Habitica, Todoist, spreadsheets |
| Internal blog-to-blog links | ~45 across the graph | **0** on all three posts checked |
| CTAs off `/dashboard` | none | 2 on comparison, 1 on solo, 1 on rules |

This is the same table as last week and the week before. The work is written, committed, merged and deployed; it just lives in DynamoDB records that `seed-blog-posts.ts` has never been run against. One command, Rob's, because there are no AWS creds on this box.

Worth saying plainly after four weeks: the live blog is a worse advert for Tethered than the repo is. Every post is an orphan with no outbound links, and a quarter of the CTAs point at a page robots.txt forbids crawlers to follow.

### SEO / AI-search health check

**Sitemap and llms.txt: clean, no action.** `/sitemap.xml` returns 200 with 16 URLs (5 static plus 11 posts). `/llms.txt` returns 200 and advertises exactly the same 11 posts. Cross-checked both directions, no drift. Nothing shipped last week, so nothing could be missing from either. The generator pipeline is healthy.

**`robots.txt` correct** and unchanged.

**The www 301 is live, and I am correcting a false alarm before it becomes one.** Bing's `GetPageStats` shows `www.tethered.me.uk/dashboard` as the single most-clicked URL on the site (3 clicks, 6 impressions), which reads like the www split and the robots-blocked dashboard both leaking into an index. It is not. `https://www.tethered.me.uk/` and `/dashboard` both return a clean 301 to the apex host today. Bing's stats are historical, from before the redirect went in. The www item on the Trello board is done. No action.

**Google moved for the second week running.** URL Inspection today:

| URL | Verdict | Coverage | Last crawl |
|---|---|---|---|
| `/` | PASS | Submitted and indexed | 2026-10-13 14:35Z |
| `/blog` | NEUTRAL | **Discovered, currently not indexed** | never |
| `/blog/best-ds-task-apps-compared` | NEUTRAL | URL is unknown to Google | never |

`/blog` was "URL is unknown to Google" seven days ago. It is now **Discovered**. Google has found the blog index, via the home page links or the sitemap, and has it queued. It has not crawled it yet and the individual posts are still unknown, but this is the second consecutive week of forward movement after five static weeks. The sequence unknown, discovered, crawled, indexed is working its way through on its own.

This also sharpens the reseed argument rather than softening it. Google is about to crawl `/blog` for the first time. Whether it crawls a hub linking to eleven interlinked posts or eleven orphans with blocked CTAs is decided by whether the reseed runs first.

**Search Console, last 30 days: 9 impressions, 0 clicks, all brand.** Every query is someone who already knows the name or is already in the product:

- `does tethered cost money` (position 1), `cost uk` (position 2), `tethered me` (position 8), `tethered app` (position 46), `tethered login` (position 80)
- `como me vinculo` (position 1), `juego solo` (position 1), `are there other options?` (position 4)

Two things worth noting. The Spanish queries and the phrasing of "are there other options?" look like in-product or assistant-mediated questions rather than typed searches, which fits the Chrome auto-translate guard that went in on 3 Oct. And the site ranks 1st for "does tethered cost money", so the pricing story is landing for anyone who asks. But there is still not one non-brand impression. Nobody is finding Tethered who did not already know it exists.

**Bing has the blog. Google does not.** `GetPageStats` shows `/blog/negotiating-consent-checklist` with **7 impressions**, more than the home page. That is the first organic blog impression recorded anywhere in this log. It is also a reminder that the Bing submission route is cheap and works: quota is 10,000/day and untouched.

### Search and AI-assistant landscape

Three searches. Tethered appeared in none of the three answers, which is now the eighth consecutive week of that.

**The discretion gap is real and it has held for two weeks.** I re-ran the "not out" query deliberately, to test whether last week's finding was a fluke. It was not. Asking how to set up a safe call for a kink date when you are not out returns no product, no tool, and no authoritative source. The assistant assembled an answer from a Xtra Magazine culture piece and some dating-app PR, and then reasoned its way to the generic fallback on its own: "select a trusted friend who respects your privacy". No citation, because there is nothing to cite. Same shape as last week, different sources, same hole.

That is a question with real search intent, real community vocabulary ("safe call" is a leatherfolk term, not marketing language), and literally nothing good ranking for it.

**The "best BDSM safety app" SERP got worse, not more competitive.** Last week it surfaced Ever Collar, BeMoreKinky and Apple Check In. This week the same territory returns KinkD (a dating app), a Patreon, a content-farm PDF generator and `publicspace.nyc` spam. The query is thin enough that the result set is unstable week to week. Read honestly, that cuts both ways: it is not a well-defended space, but it is also not a space with much volume behind it.

**The real finding: alternativeto.net is the ranking surface in this niche, and Tethered is not on it.** Four of the ten results for the D/s app comparison query were alternativeto.net pages (The Dynamic, Kneel, Obedience, SubTasks). More importantly, the AI-generated summary of those results lifted its verdict straight from the directory: "SubTasks is identified as the best Obedience alternative". That is an assistant citing a directory listing as authority.

This log has spent six weeks on owned content and never looked at directories. An LLM asked "what are the alternatives to Obedience" reads alternativeto.net and finds SubTasks, Kneel and The Dynamic. It cannot find Tethered, because Tethered has no entry. Listings there are free and user-submitted.

**New competitor logged: The Dynamic.** Surfaced on alternativeto.net as a D/s task manager and habit tracker. Not previously in this log or the overview. Worth a proper look before the next comparison post rewrite.

### Suggested post

Last week and the week before both pitched `safety-check-in-apps-compared`, an eight-section comparison against Apple Check In, Kitestring, Noonlight, Ever Collar and the rest. It has not been written either time. I am not pitching it a third time unchanged, because the reason it keeps not getting written is probably that it is a big research-heavy post about a field that moves every week, and this week's search results showed that field is unstable enough that the post would need rewriting by the time it ranked.

So: same opening, much smaller post, aimed at the one query that actually has no answer.

**Title:** Safe Calls When You're Not Out: How to Check In Without Outing Yourself
**Slug:** `safe-call-when-not-out`

**Targets:**
- "safe call kink", "how to do a safe call BDSM", "safe call not out", "kink date safety friend doesn't know"
- AI-assistant questions: "how do I set up a safe call if I'm not out about kink?", "what if I have nobody I can tell about a kink date?", "how do I stay safe meeting someone when I can't tell anyone where I'm going?", "is there a check-in app that doesn't require telling my contact what I'm doing?"

**Outline:**

- What a safe call actually is, in the community's own words. The leatherfolk custom: a friend who knows where you are, a mid-date check-in, an agreed deadline and an agreed escalation. Use the real vocabulary, because that is what people search
- The four things a safe call needs to work: a real deadline, a contact who has agreed in advance, enough information to act on, and a plan for what happens when the call does not come
- **The outing problem, which is the section that owns the query.** Every piece of standard safe-call advice assumes a contact you can be honest with. Most people in kink have at least one relationship where that is not true, and the usual answer is to skip the safe call entirely. That is the actual risk
- **What to tell someone without telling them everything.** The practical core of the post: an address, a time, a name, a "call me at 11 and if I don't pick up, call again, and if I still don't pick up, here is what to do". No disclosure of what the evening is. Scripts people can copy
- The case where there is nobody at all: an automated timer that escalates without a human in the loop, and what it can and cannot do. Link to `solo-play-safety-guide` and `meeting-new-partners-safely`
- Where apps fit, briefly and fairly. Apple's built-in Check In is free and good, and should be named as the right answer for plenty of people. What it assumes, and where a kink-aware alert differs. One short section, not the whole post
- The limit, stated plainly: every system escalates, none rescue. Emergency services first, always
- FAQ block for answer engines

**Why this one now:** it targets the only question in this space that two weeks of searching has failed to find a good answer for anywhere, and the gap is the kind LLMs fill by improvising, which is exactly the gap a citable page closes. It is also a fraction of the work of the comparison post, needs no competitor research that will be stale in a month, and Rob can write most of it from inside the scene without looking anything up. After three weeks of nothing shipping, the smaller post that gets written beats the better post that does not.

### Suggested site updates

Broken first.

1. **Run the reseed.** `AWS_PROFILE=personal npx tsx scripts/seed-blog-posts.ts`. Rob only, no AWS creds here. Fourth week on this list. One command, and it closes three separate fixes that are already written and merged: the comparison post's 2026 title and meta, the internal link graph, and every CTA off robots-blocked `/dashboard`. The new argument this week is timing: `/blog` is now Discovered in Google and will be crawled soon. Running this before that crawl is worth more than running it after.

2. **Strip the em dashes from the four original safety posts.** 74 of them, live on the site under the Tethered Team byline: `solo-play-safety-guide` (27), `negotiating-consent-checklist` (26), `meeting-new-partners-safely` (13), `when-things-go-wrong` (8). The six newer D/s posts are clean, so this is just the pre-rule content. It is a find-and-replace in the seed files and it rides along with item 1 at no extra cost, so do it in the same sitting.

3. **List Tethered on alternativeto.net.** Free, user-submitted, one sitting. This is the week's new finding and probably the best leverage on the list: the directory is four of the ten results for the main comparison query, and assistants quote its verdicts as authority. Add Tethered as an alternative to Obedience, Kneel and SubTasks, with the safety timer and the discretion angle as the differentiator. Every competitor is already there. This is the cheapest route into AI answers that this log has found.

Broader, and all small:

4. **Rewrite the `/blog` index meta description.** It currently reads "consent negotiation, scene safety, aftercare and more", which is the pre-pivot safety framing. Six of the eleven posts are D/s dynamic content now, and the home page repositioned a month ago. The blog index did not. One line of copy, and it is the page Google is about to crawl first.

5. **Fix the fireplay post.** Carried from last week, unchanged. `/blog/fireplay-101-a-beginner-s-guide-to-playing-with-fire-safely` has an auto-generated slug with the apostrophe mangled to "beginner-s", and it is the only live post with no source file in `scripts/blog-posts/`, so it cannot survive a reseed. Shorten to `fireplay-101` with a redirect, and write it back into the repo as a seed file. Two jobs, one sitting. Note the ordering risk: if item 1 runs before this one, check the fireplay post is still intact afterwards.

6. **Add the competitor set to `llms.txt`.** Carried. Still no mention of Ever Collar, BeMoreKinky, Apple Check In or now The Dynamic. One honest paragraph naming them and saying what Tethered does differently.

### Follow-ups for next week

- Did the reseed run. Same five-minute check: comparison post title, internal link count on two posts, no live post linking to `/dashboard`
- Did `/blog` move from Discovered to Crawled or Indexed. Two weeks of forward movement now, watch whether it continues without intervention
- Whether any individual post leaves "URL is unknown to Google"
- Bing: whether `/blog/negotiating-consent-checklist` holds its 7 impressions or grows, and whether any second post appears in `GetPageStats`
- The Dynamic: proper look at pricing, platform and positioning before the comparison post gets rewritten
- If the alternativeto.net listing goes in, whether it shows up in an AI answer within a few weeks. That is a clean, measurable test of the directory theory

---

## 2026-11-02

Fifth consecutive week with no commits. `develop` and `main` are both still parked on `4c9cf80` (12 Oct merge), last real work 5 Oct. The handoff file `/tmp/jarvis-blog-suggest.*` arrived zero bytes, which was correct rather than broken: there genuinely were no commits to list. No Tethered mentions in the last week of daily logs either.

This week I pulled Google Search Console and Bing rather than re-walking the same on-page checks, because last week's follow-ups asked for exactly that and it is the only part of the picture that can actually change while nothing ships. It changed the conclusion.

### The finding that matters: the blog produces nothing

Over the last 28 days (5 Oct to 1 Nov), GSC reports seven pages with any impressions at all:

| Page | Impressions | Clicks | Avg pos |
|---|---|---|---|
| `/` | 108 | 7 | 6.5 |
| `/donate` | 12 | 0 | 2.7 |
| `/dashboard/tasks` | 6 | 0 | 3.0 |
| `/#features`, `/#safety`, `/#tools`, `/dashboard` | 1 each | 0 | 2.0 |

Not one of the eleven blog posts appears. Zero impressions across the entire content library in 28 days. The sitemap still reads 16 submitted, 0 indexed, unchanged since the 28 Sep baseline, and it was last downloaded 29 Oct so Google is still fetching it.

Bing is worse: `GetRankAndTrafficStats` returns 0 impressions and 0 clicks for every recent day. The `/blog/negotiating-consent-checklist` row that showed 7 impressions last week has not grown, and the `www.../dashboard/*` zombie URLs are still present in `GetPageStats`.

So the honest position after seven weeks of SEO work: the home page is indexed and ranks for brand terms, and the blog is invisible. Eleven posts, roughly 110,000 words of guides, generating no search impressions whatsoever.

There is one piece of genuine good news, and it is small but real. Week on week the property moved from 30 impressions / 0 clicks / average position 10.6 to 26 impressions / 2 clicks / average position 3.7. Those are the first organic clicks since the single `/dashboard/tasks` click in September. It is brand traffic on the home page, not discovery, but position 3.7 means the site now resolves properly when someone searches for it by name. That was broken before.

### Why the blog is invisible, in order of confidence

1. **The October content work is still not deployed.** Confirmed again, and now I can measure what it costs. Every live post has zero internal `/blog/` links (the repo versions have four to six each) and every live post still CTAs to `/dashboard`, which `robots.txt` disallows. The internal link graph from commit `5052173` is the single strongest on-site signal available to a new site, and it has been sitting merged and undeployed for four weeks. A blog where no post links to any other post is eleven orphan pages, which is close to the worst possible crawl shape.

2. **Nothing external links to Tethered.** Four searches this week, and the site did not surface once. A direct search for `"tethered.me.uk" OR "Tethered" BDSM safety app D/s dynamic` returned no result for the site and the engine explicitly reported it could not confirm the app exists. Without inbound links a new domain in an adult-adjacent niche has no path to authority, and the blog is where that bites first.

3. **The SERP is owned by App Store listings and directories.** Every competitor query returns `apps.apple.com`, `alternativeto.net`, `appgoblin.info` and `mwm.ai`. Tethered is a PWA with no App Store presence, so it cannot compete on the format the results are made of.

### Live site health: unchanged from last week

Sitemap and `llms.txt` agree with each other, both carry all eleven posts, both return 200 with correct content types, `robots.txt` is correct. Title, meta description, single H1 and canonical are present and correct on `/`, `/blog` and the post I spot-checked. `Blog` and `ItemList` JSON-LD on `/blog`, `Article` JSON-LD on the post. The code-side SEO from 5 Oct is all live, because it was frontend code and rode the 12 Oct merge. Only the content-side work is stranded.

Confirmed again, no change: `best-ds-task-apps-compared` serves the pre-October title and meta live and mentions Kneel, SubTasks, mysub and Embrace zero times, where the repo mentions them 11, 10, 3 and 3 times. Sitemap `lastmod` reads 2026-09-14 for posts edited 2026-10-05, because the generator reads `updatedAt` off the database rows and those rows have not been touched. The `lastmod` dates are currently telling Google the content is older than it is, which suppresses recrawl.

`fireplay-101-...` is still live-only with no source file in the repo, so a reseed cannot restore it if anything goes wrong.

### New this week

**Three competitors the comparison post does not name.** The repo rewrite covers Obedience, Kneel, SubTasks, mysub and Embrace. Searches surfaced three more with real presence: **The Dynamic** (Dominant sets tasks with optional photo proof, rules and protocols, submissive journals; has an AlternativeTo page), **Ever Collar** (encrypted chat, consensual location sharing, tasks/punishments/rewards, pitched on discretion and security) and **Binded** (BDSM lifestyle app with Trustpilot reviews in multiple locales). Ever Collar in particular competes directly on the privacy angle Tethered uses as a differentiator.

**Brand name ambiguity is worse than assumed.** "Tethered" collides with `Tethered: Couples Games Daily` on the App Store, a `Tethered Relationship App` on mwm.ai, phone tethering, Tether the stablecoin, and tethered-shooting photography software. A branded search does not reliably reach the site. This is not fixable cheaply and I am not proposing a rename, but it raises the value of ranking for descriptive non-branded queries and of being listed in directories where the entry carries a description.

**Pricing intent is already landing with nowhere to go.** Two of the seven queries in 28 days are pricing questions: `does tethered cost money` at position 1 and `cost uk` at position 2. Both resolve to the home page. There is no indexable pricing page, despite `llms.txt` carrying a well-argued pricing section including the "why it is this cheap" community-infrastructure story.

**Soft 404s on unknown top-level paths.** `/pricing`, `/features` and `/wibble` all return HTTP 200 serving the home page shell. `/blog/nonexistent` correctly 404s. This is the Amplify extensionless-path rewrite working as designed for SPA routes, and the canonical correctly points at `/`, so it is mitigated rather than harmful. Worth knowing before anyone links to a page that does not exist and assumes it works.

### Blog post pitch

I want to flag the obvious tension first. Suggesting a twelfth post when eleven produce zero impressions is treating a distribution problem as a supply problem. The binding constraint is deployment and inbound links, not ideas. That said, there is one topic where a new post genuinely is the highest-leverage content move, because it targets the only query space in this niche with no incumbent at all.

**Title:** Safety Check-In Apps for Kink: Why Generic Safe-Call Apps Fall Short
**Slug:** `safety-check-in-apps-for-kink`

**Targets:**
- "BDSM safety check-in app", "kink safe call app", "safety timer for solo play"
- "self-bondage safety timer app", "app that alerts someone if I don't check in"
- AI-assistant phrasing: "is there an app that will alert someone if I don't respond after a scene?", "what's a safe call app for meeting someone from FetLife?"

**Outline:**
- What a safe call actually is, and the three failure modes that kill it: the contact who falls asleep, the timer you cancel while still restrained, the friend who does not know what to do when the alert arrives
- Honest review of what people currently use, naming them: If I'm Quiet, Am I Safe, Alive, SoloSafe, and a plain phone timer. What each gets right
- Where generic apps break for kink specifically: no language for what is happening, alert text that outs you to the contact, no notion of a negotiated scene, no sharing with a partner, and the discretion problem when the contact is not someone you are out to
- What to tell your safety contact before the scene, with a copy-paste script. This is the section that earns links and gets quoted
- Solo play and self-bondage: the escape-must-not-depend-on-the-phone rule, testing the release, and why the timer is the last line not the first
- Where Tethered fits, stated plainly and without overselling: timer, check-in, alert to a chosen contact, SMS on premium, and the fact that the same account also runs the dynamic

**Why this one now:** the search for `BDSM safety check-in app solo play safety timer self-bondage` returned no kink-native product at all. The results were generic safety-timer apps and several outright spam domains. That is an empty niche with real intent behind it, and it is the one claim Tethered can make that no competitor in the D/s app field can match, since Obedience, Kneel, SubTasks, The Dynamic and Ever Collar are all task trackers with no safety layer. It is also the gap an assistant currently has to improvise an answer for, which is precisely the gap a citable page closes. The copy-paste safety-contact script gives it a reason to be linked to, which is the thing the site needs most.

### Suggested site updates

Broken first, and the first item has not changed in five weeks.

1. **Run the reseed.** `AWS_PROFILE=personal npx tsx scripts/seed-blog-posts.ts`. Rob only, no AWS creds on this box. Fifth week on this list. What is new is that I can now put a number on the cost: eleven posts, zero impressions, four weeks. The internal link graph, the `/dashboard` CTA fix and the comparison post's 2026 rewrite are all written, merged and doing nothing. Everything else on this list is worth less than this one command.

2. **Strip the em dashes from the four original safety posts.** Carried, unchanged: 74 of them under the Tethered Team byline across `solo-play-safety-guide` (27), `negotiating-consent-checklist` (26), `meeting-new-partners-safely` (13), `when-things-go-wrong` (8). Find and replace in the seed files, rides along with item 1 at no extra cost.

3. **List Tethered on alternativeto.net.** Carried from last week and now better evidenced. Four of the search results this week were AlternativeTo pages, and the engine's own summary quoted AlternativeTo's descriptions as the authority on what each competitor does. Obedience, Kneel, SubTasks and The Dynamic are all listed. Tethered is not. Free, user-submitted, one sitting, and it is the cheapest inbound link and the most direct route into AI answers available. Given finding 2 above, inbound links are now the headline problem, which promotes this from nice-to-have to second priority.

Broader, all small:

4. **Add a real `/pricing` page.** Two of seven queries in 28 days are pricing questions ranking at positions 1 and 2, resolving to the home page. The argument is already written in `llms.txt` (free core, $1.99, one subscription, no ads, built by someone in the scene, priced to cover costs). Lift it onto an indexable page, add it to the sitemap and to the canonical pages list in `llms.txt`. Also fixes one of the soft-404 paths.

5. **Rewrite the `/blog` index meta description.** Carried. Still reads "consent negotiation, scene safety, aftercare and more", which is pre-pivot framing. Six of eleven posts are D/s dynamic content. One line of copy.

6. **Fix the fireplay post.** Carried, unchanged. Slug `fireplay-101-a-beginner-s-guide-to-playing-with-fire-safely` has the apostrophe mangled to "beginner-s" and it is the only live post with no source file in `scripts/blog-posts/`, so it cannot survive a reseed. Shorten to `fireplay-101` with a redirect, write it back into the repo. If item 1 runs first, check the post is still intact afterwards.

7. **Add the competitor set to `llms.txt` and the comparison post.** Now four names missing, not three: The Dynamic, Ever Collar, Binded, plus BeMoreKinky and Apple Check In from earlier weeks. Ever Collar is the one that matters most, since it competes on the encryption and discretion angle Tethered leans on.

### Follow-ups for next week

- Did the reseed run. Same five-minute check: comparison post title, internal link count on two posts, no live post linking to `/dashboard`
- **Does any blog post record a single GSC impression.** This is now the metric that matters more than indexed counts or crawl state. Zero across 28 days is the number to beat
- Whether the position 3.7 / 2 clicks improvement on the home page holds or was a one-week artefact
- Bing: whether anything at all returns from zero, and whether the `www.../dashboard/*` zombies finally wash out
- If the alternativeto.net listing goes in, whether it produces a referral or an AI citation. Clean test of the directory theory
- The Dynamic, Ever Collar and Binded: pricing, platform and positioning before the comparison post is rewritten

## 2026-11-09

Sixth consecutive week with no commits. `develop` and `main` are both still on `4c9cf80` (12 Oct merge), last real work 5 Oct. The handoff file arrived zero bytes again, correctly: a dry-run fetch confirms no new commits on either branch. No Tethered mentions anywhere in the last week of daily logs.

Last week's review was thorough and most of its findings are unchanged, so this entry reports the delta rather than re-walking the same checks. Three things are genuinely new, and one of them changes the diagnosis.

### New: the crawl state is worse than "not indexed"

Last week's evidence was the sitemap's `16 submitted / 0 indexed` plus zero blog impressions. This week I ran the GSC URL Inspection API per URL, which distinguishes between Google having looked and declined, and Google having never looked at all:

| URL | Coverage state |
|---|---|
| `/blog/best-ds-task-apps-compared` | Discovered, currently not indexed |
| `/blog` | **URL is unknown to Google** |
| `/blog/solo-play-safety-guide` | **URL is unknown to Google** |

The blog index page itself has never been crawled. That is the finding. It is not that Google crawled the blog and judged it thin, it is that Google has never fetched the hub page that lists all eleven posts, despite that URL sitting in a sitemap it downloaded cleanly on 7 Nov with zero errors.

This matters because it reorders the fixes. A sitemap listing is a hint, not a crawl instruction, and on a new low-authority domain in an adult-adjacent niche it is clearly being ignored. What actually earns a crawl is a link, and the blog currently has almost none pointing into it: the home page links to `/blog` twice and to no individual post, and no live post links to any other post, because the internal link graph from 5 Oct is still undeployed. So the blog is not merely eleven orphan pages, it is eleven orphan pages behind an uncrawled hub. Deploying the link graph is no longer just the strongest on-site signal available, it is the only discovery path the site has.

### New: Kneel is running this exact playbook and winning

The competitive news of the week. `kneelapp.pages.dev` is not just an App Store listing, it is a vendor content site with a blog: `best-ds-relationship-apps`, `obedience-app-alternative`, `dom-sub-app`, `chastity-app`, plus a structured `/guide` section with pages per feature. It ranks first for "best app for managing a D/s dynamic tasks rewards punishments 2026". A second site, `dominant-guide.pages.dev`, is doing the same thing (`articles/apps-for-ldr-bdsm-couples`, a relationships category).

Both are Cloudflare Pages vendor-content sites. That is precisely Tethered's strategy, executed faster, already indexed, and already cited: the search engine's own summary quoted Kneel's blog as a review source while explicitly flagging that it is vendor-published. So the approach is not wrong and the niche is not unrankable. Tethered is simply six weeks behind on the one step that makes content count, which is being crawlable.

The same searches returned no trace of Tethered. A direct branded query for `Tethered app D/s dynamic BDSM safety timer consent checklist review` produced the flat statement that no review of an app called "Tethered" could be found. That is the AI-citation question answered: an assistant asked to recommend a D/s app today will name Kneel, SubTasks, Obedience, mysub, Devotion, Ever Collar and The Dynamic, and will not know Tethered exists.

### New: two more competitors, making five the comparison post does not name

Added this week: **Devotion** (iPhone, pairs two devices by shared code, photo evidence behind premium) and **Collar: BDSM Habit Tracker** (iOS, also surfacing as "Ever Collar: BDSM tracker"). These join The Dynamic, Ever Collar and Binded from last week. The repo rewrite names Obedience, Kneel, SubTasks, mysub and Embrace, so the comparison post is already behind the field again before it has even shipped.

### Confirmed, unchanged from last week

- **The October content work is still not deployed.** Re-verified across all ten repo posts, not just one. Repo versions carry four to six internal `/blog/` links each, 51 in total. Every live post has **zero**. Every live post still CTAs to `/dashboard`, which `robots.txt` disallows; the comparison post does it twice. The live comparison post serves the pre-October title and meta and mentions Kneel, SubTasks, mysub and Embrace zero times against the repo's 11, 10, 3 and 3.
- **Sitemap and `llms.txt` agree and are both complete.** All eleven posts in both, both 200 with correct content types, `robots.txt` correct, `/welcome` correctly excluded from all three. Nothing shipped last week, so nothing could be missing.
- **On-page SEO is correct where it is code.** Title, single H1, meta description and canonical all present and right on `/`, `/blog` and the comparison post. `Blog` plus `ItemList` with eleven `ListItem`s on `/blog`, `Article` plus `WebPage` plus `Person` on the post, `SoftwareApplication` plus `Organization` plus two `Offer`s on the home page. The 5 Oct frontend SEO work is all live. Only the database-side content is stranded.
- **Sitemap `lastmod` is stale and partly absent.** Posts edited on 5 Oct still read `2026-09-14`, because the generator reads `updatedAt` off database rows nothing has touched. The five static pages (`/`, `/blog`, `/privacy`, `/contact`, `/donate`) carry no `lastmod` at all.
- **Soft 404s.** `/pricing`, `/features`, `/signup` and `/this-page-does-not-exist-xyz123` all return HTTP 200 serving an identical 8657-byte home page shell with canonical pointing at `/`. Mitigated, not harmful, but it means `/pricing` and `/features` silently look like working pages.
- **Zombie `/dashboard` URLs persist**: `/dashboard/tasks` 6 impressions, `/dashboard` 1, both still ranking despite the robots disallow.

### Traffic: the brand recovery is holding

Answering last week's follow-up directly. Over 10 Oct to 6 Nov the property shows 109 impressions and 9 clicks on the home page at average position 7.6, against 108 and 7 for the comparable window last week. Clicks are accumulating rather than spiking, so the position 3.7 week-on-week figure was not a one-week artefact: the site now resolves reliably when someone searches it by name. That was broken in September and is fixed.

Everything else is still a rounding error. Seven queries in 28 days, eight impressions between them, zero clicks on anything but the home page, and **not one blog post with a single impression**, now across 34 days. Three of the seven queries are intent Tethered cannot serve: `does tethered cost money` (position 1), `cost uk` (position 2), `are there other options?` (position 4).

### Blog post pitch

Unchanged from last week, deliberately. Last week pitched **Safety Check-In Apps for Kink: Why Generic Safe-Call Apps Fall Short** (`safety-check-in-apps-for-kink`) and it was not written, because nothing shipped at all. Pitching a thirteenth idea on top of an unwritten twelfth would be noise, and this week's evidence makes the same post stronger rather than weaker, so I am carrying it with the new material folded in rather than inventing a replacement.

**Title:** Safety Check-In Apps for Kink: Why Generic Safe-Call Apps Fall Short
**Slug:** `safety-check-in-apps-for-kink`

**Targets:**
- "BDSM safety check-in app", "kink safe call app", "safety timer for solo play"
- "self-bondage safety timer app", "app that alerts someone if I don't check in"
- AI-assistant phrasing: "is there an app that will alert someone if I don't respond after a scene?", "what's a safe call app for meeting someone from FetLife?"

**Outline:**
- What a safe call actually is, and the three failure modes that kill it: the contact who falls asleep, the timer you cancel while still restrained, the friend who does not know what to do when the alert arrives
- Honest review of what people currently use, naming them. **Updated this week:** the searches surfaced **Deadman Switch** (iOS, checks you in before a timer expires then emails or texts your contacts a message you wrote) and **Demumu** (tiered alerts to emergency contacts on a missed check-in) as the real incumbents, alongside If I'm Quiet, Am I Safe, Alive and a plain phone timer. Both of the new ones are built for solo living, not for scenes, which is exactly the argument
- Where generic apps break for kink specifically: no language for what is happening, alert text that outs you to the contact, no notion of a negotiated scene, no sharing with a partner, and the discretion problem when the contact is not someone you are out to
- What to tell your safety contact before the scene, with a copy-paste script. This is the section that earns links and gets quoted
- Solo play and self-bondage: the escape-must-not-depend-on-the-phone rule, testing the release, and why the timer is the last line not the first. Note that the one widely repeated claim here, that solo bondage is the leading cause of BDSM-related death, traces only to class handouts and not to any primary source, so cite it carefully or not at all
- Where Tethered fits, stated plainly and without overselling: timer, check-in, alert to a chosen contact, SMS on premium, and the fact that the same account also runs the dynamic

**Why this one now:** re-confirmed independently this week. A search for a kink-native safety check-in app returned no such product, only generic solo-living safety timers and several spam domains. That is still the only query space in this niche with no incumbent, and it is the only claim Tethered can make that no competitor can match, since Obedience, Kneel, SubTasks, mysub, Devotion, Collar, The Dynamic, Ever Collar and Binded are all task trackers with no safety layer. Kneel has already taken the comparison and alternatives queries with an indexed vendor blog, so competing there is now uphill; the safety niche is still empty. The copy-paste safety-contact script gives the post a reason to be linked to, which remains the thing the site needs most.

### Site updates

1. **Run the reseed.** `AWS_PROFILE=personal npx tsx scripts/seed-blog-posts.ts`. Rob only, no AWS creds on this box. **Sixth week on this list**, and the URL Inspection finding above promotes it from "strongest available signal" to "the only discovery path the blog has". 51 internal links, the `/dashboard` CTA fix and the comparison post's 2026 rewrite are all written, merged and doing nothing. Nothing else on this list is worth attempting first.

2. **Link individual blog posts from the home page.** New, and a direct consequence of `/blog` being unknown to Google. The home page is the only page on the site with any crawl equity, and it currently links to `/blog` twice and to no post at all. Three links to the comparison post, task ideas and the solo safety guide, in the body rather than the nav, is the cheapest crawl path into the content that exists and it does not depend on the reseed. One sitting, frontend only, so it can ship the moment anyone touches the repo.

3. **List Tethered on alternativeto.net.** Carried, third week, and the evidence keeps strengthening. Kneel, SubTasks, Obedience, The Dynamic and now Collar all have entries; Tethered has none. Free, user-submitted, one sitting, and with the blog uncrawlable it is the most direct available route into both inbound links and AI answers.

4. **Request indexing on `/blog` and the top three posts.** Console-only in GSC, no API, so Rob. Worth doing once the reseed has landed and the posts actually link to each other, not before, because a manual index request on an orphan page wastes the request. I can submit the same URLs through the Bing API myself on the same day if wanted.

5. **Strip the em dashes from the four original safety posts.** Carried, unchanged: 74 of them under the Tethered Team byline across `solo-play-safety-guide` (27), `negotiating-consent-checklist` (26), `meeting-new-partners-safely` (13), `when-things-go-wrong` (8). Find and replace in the seed files, rides along with item 1 at no extra cost.

Broader, all small:

6. **Add a real `/pricing` page.** Carried. Three of seven queries in 28 days are now cost or alternatives questions, two of them ranking at positions 1 and 2, all resolving to the home page. The argument is already written in `llms.txt`. Lift it onto an indexable page, add it to the sitemap and to the canonical pages list in `llms.txt`, and it fixes one of the soft-404 paths at the same time.

7. **Fix the sitemap `lastmod` generator.** Emit `lastmod` for the five static pages, which currently have none, and make sure post dates follow `updatedAt` properly once the reseed has moved those rows. Right now the sitemap is telling Google the content is older than it is, which suppresses recrawl on exactly the pages that need it.

8. **Fix the fireplay post.** Carried, unchanged. Slug `fireplay-101-a-beginner-s-guide-to-playing-with-fire-safely` has the apostrophe mangled to "beginner-s" and it is the only live post with no source file in `scripts/blog-posts/`, so it cannot survive a reseed. Shorten to `fireplay-101` with a redirect and write it back into the repo. If item 1 runs first, check the post is still intact afterwards.

### Follow-ups for next week

- Did the reseed run. Same five-minute check: comparison post title, internal link count on two posts, no live post linking to `/dashboard`
- **Has `/blog` moved off "URL is unknown to Google".** This is now the single metric that matters. It is the gate everything else sits behind
- Does any blog post record a single GSC impression. Zero across 34 days is the number to beat
- Whether home page clicks keep accumulating past 9, or whether brand traffic has found its ceiling
- If the alternativeto.net listing goes in, whether it produces a referral or an AI citation. Still a clean test of the directory theory
- Devotion, Collar, Ever Collar, The Dynamic and Binded: pricing, platform and positioning before the comparison post is rewritten. Five names now, and Kneel's own blog is the fastest place to read most of them

## 2026-11-16

Seventh consecutive week with no commits. `develop` and `main` are both still on `4c9cf80` (12 Oct merge), last real work 5 Oct. The handoff file arrived zero bytes again and is again correct: a fetch confirms no new commits on either branch, and no Tethered mentions anywhere in the last week of daily logs. Rob had "Tethered work" penciled in for Thursday 12 Nov (noted in the 11 Nov log); nothing came of it.

This week I re-fetched the live pages and diffed them byte-for-byte against the captures taken on 9 Nov. `/`, `/blog`, the comparison post, `sitemap.xml`, `llms.txt` and `robots.txt` are all **byte-identical**. The site is frozen, not drifting. So rather than re-walk checks whose answers cannot have changed, this entry reports only what moved, and three things did.

### Moved: two posts crawled their way off "unknown"

| URL | 9 Nov | 16 Nov |
|---|---|---|
| `/blog` | URL is unknown to Google | **URL is unknown to Google** (unchanged) |
| `/blog/best-ds-task-apps-compared` | Discovered, not indexed | Discovered, not indexed |
| `/blog/solo-play-safety-guide` | URL is unknown to Google | **Discovered, currently not indexed** |
| `/` | indexed | Submitted and indexed, last crawled 15 Nov |

Small but real: `solo-play-safety-guide` has moved from never-seen to discovered. Two posts are now in the discovered state off sitemap hints alone. The hub page `/blog` is still unknown to Google and has still never been fetched, which keeps last week's diagnosis intact: the sitemap is slowly leaking individual URLs into Google's awareness, but nothing is earning an actual crawl, because nothing links in. `lastCrawlTime` is `never` on all three blog URLs. Discovered is not progress toward indexed on its own, it is just the queue.

### Moved: the empty safety niche is being colonised

This is the finding that changes a recommendation. For six weeks the argument for the safety post has been that no competitor occupies the kink-safety query space. That is now qualified. `dominant-guide.pages.dev`, the second Cloudflare Pages vendor-content site identified last week, is publishing directly into it: `articles/self-bondage-safety-guide` surfaced this week on a solo-play safety query, alongside `influencer-landing-av2.pages.dev/blog/self-bondage-guides`. Kneel has also added `best-flr-apps` to its blog since last week, so its publishing cadence has not slowed.

The niche is still winnable, because neither of those pages answers the specific question below, and the engine's summary dismissed both as "low-quality". But the window is no longer open indefinitely, and the one post Tethered already has in that space (`solo-play-safety-guide`) is also the one that just moved to Discovered. That is not a coincidence worth leaning on, but it is the right place to push.

### New: a search engine stated the content gap in its own words

The most directly useful result of the week. A search for what to tell a safety contact before a solo bondage scene returned, verbatim in the engine's summary: "I couldn't find a source that lists what details to share with a contact, such as a planned end time, a release plan, or where the restraints are kept. Those would need to come from other sources."

That is an unserved query, named and described, in the exact phrasing an AI assistant would use when it fails to answer. It is also precisely the section pitched as the link-earning asset of the safety post in each of the last two weeks. The pitch below narrows onto it rather than repeating the broader post unchanged.

Supporting evidence from the same searches: a kink safety check-in query returned no kink-native product at all, and the engine volunteered that for a kink scene "you would likely need to check whether an app lets you add a safeword or a scene end signal, and whether it can notify a trusted person who knows the context". That is Tethered's product description, written by a search engine that does not know Tethered exists.

### New: the generic safe-call field has filled up fast

Last week's post pitch named Deadman Switch and Demumu as the incumbents to compare against. This week's searches surfaced roughly a dozen more, most with App Store IDs in the `id675xxxxxxx` and `id676xxxxxxx` range, meaning brand new: StillHere, Herline, Safety Send Pro, RUOK Safety, Corlo, AreYouOK, Between Days, Beacon Safe, SoloGuard, Tonic, SafeTimer 2 and Ping. Two implementation details worth stealing for the post: RUOK requires the emergency contact to consent on the link they receive, and Tonic adds a five minute grace window plus last known location before alerting.

The read: generic solo-living safety is now a crowded commodity category, which makes the "generic apps fall short" framing easier to argue, and raises the modest risk that one of these entrants notices the kink use case first.

### Unchanged, verified not assumed

- **The reseed still has not run. Week seven.** The live comparison post still serves the pre-October title, has **zero** internal `/blog/` links, still CTAs twice to robots-disallowed `/dashboard`, and mentions Kneel, SubTasks, mysub and Embrace zero times against the repo's 11, 10, 3 and 3. All 51 internal links remain merged and undeployed.
- **Sitemap and `llms.txt` agree and are complete.** 16 URLs in the sitemap, 11 posts, all 11 present in both files, cross-checked both directions against each other and against the 10 repo source files. Both 200 with correct content types. `robots.txt` correct, `/welcome` correctly excluded from all three. Nothing shipped, so nothing is missing. The only mismatch remains `fireplay-101-a-beginner-s-guide-to-playing-with-fire-safely`, live and in both files but with no source file in the repo.
- **On-page SEO is still correct where it is code.** Single H1, title, meta and canonical present and right on all three spot-checked pages.
- **Home page still links to `/blog` twice and to no individual post.** No signup or register link appears in the prerendered home page HTML at all; the CTA is client-rendered and points at `/dashboard`. Worth noting as a second-order problem: the crawlable home page has no crawlable conversion path either.
- `/blog` index meta description still reads "consent negotiation, scene safety, aftercare and more", still pre-pivot. Sitemap `lastmod` still stale, still absent on the five static pages.

### Traffic: flat, with one improvement and one mild regression

Window 19 Oct to 15 Nov: 7 queries, 110 impressions, 6 clicks. The home page carries 101 impressions and all 6 clicks at average position 8.1.

- Mild regression on the headline number: 6 clicks against 9 last week, and position 8.1 against 7.6. Both are small enough to be noise at this volume, but the brand recovery is no longer visibly accumulating. Worth one more week before calling it a ceiling.
- Clean improvement: the `/dashboard` zombies are washing out as predicted, down from 7 impressions across two URLs to a single impression on one.
- `/donate` is quietly the second most visible page at 5 impressions, position 4.4.
- **Still zero impressions on any blog post, now across 41 days.** That remains the number that matters.

### Blog post pitch

Narrowed, not carried. The same territory as the last two weeks, but pointed at the specific gap a search engine named this week instead of at the general comparison essay. The briefing script stops being one section of six and becomes the whole point of the page, which is what makes it linkable and quotable.

**Title:** What to Tell Your Safety Contact Before a Scene (With a Copy-Paste Script)
**Slug:** `safety-contact-script`

**Targets:**
- "what to tell your safety contact", "safe call script BDSM", "solo bondage safety plan"
- "what information to give emergency contact before a scene", "self-bondage check-in plan"
- AI-assistant phrasing: "what should I tell someone before a solo bondage session?", "how do I set up a safe call for a BDSM scene?", "what details does my safety contact need?"

**Outline:**
- The five things a contact actually needs: planned end time, where you are, who you are with and how to reach them, what "I have not heard from them" should trigger, and where the release or keys are. Lead with this, above the fold, as a list someone can screenshot
- The copy-paste script itself, in three versions: partnered scene, meeting someone new, solo. Each short enough to paste into a message. This is the asset and the reason to link
- The discretion problem: how to brief someone you are not out to, what to leave out, and why a vague brief still beats no brief
- Why generic check-in apps break here, naming them. The incumbents are real and numerous now: Deadman Switch, Demumu, RUOK, Tonic, If I'm Quiet, SoloGuard. None of them carry scene context, none know what a safeword is, and several alert with text that outs you
- The three failure modes that kill a safe call in practice: the contact who falls asleep, the timer you can cancel while still restrained, the friend who gets the alert and does not know what to do
- Where Tethered fits, in one short honest paragraph: timer, check-in, alert to a chosen contact, SMS on premium, same account runs the dynamic. No overselling
- Internal links out to `solo-play-safety-guide`, `meeting-new-partners-safely` and `when-things-go-wrong`, all three of which already exist and need the inbound links

**Why this one now:** because a search engine said out loud this week that the answer does not exist online, in a niche where the apps it did find are generic and the kink pages it did find it called low-quality. That is as clean a content gap as this exercise is ever going to surface. It is also the narrowest possible version of the post that has been pitched twice and not written, so it is cheaper to write, and it strengthens `solo-play-safety-guide`, the one post that moved to Discovered this week, by linking to it.

**Caveat to carry into the draft:** do not repeat the claim that solo bondage is the leading cause of BDSM-related death. It traces to class handouts, not to any primary source. One competitor page asserted it again this week.

### Site updates

1. **Run the reseed.** `AWS_PROFILE=personal npx tsx scripts/seed-blog-posts.ts`. Rob only, no AWS creds on this box. **Seventh week on this list.** Nothing below it is worth attempting first, and nothing else on the site has changed by a single byte in seven weeks. 51 internal links, the `/dashboard` CTA fix and the comparison post's 2026 rewrite are all written, merged and inert.

2. **Link individual blog posts from the home page.** Carried, second week. The home page is the only URL on the site Google actually crawls, confirmed again this week (last crawled 15 Nov, indexed, while `/blog` has never been fetched). It links to `/blog` twice and to no post. Three in-body links to the comparison post, task ideas and the solo safety guide is the cheapest crawl path that exists, it is frontend only, and it does not depend on the reseed.

3. **Add the safety-contact script to the existing `solo-play-safety-guide` post.** New, and the cheap alternative to the pitch above if nothing else gets written. That post just moved to Discovered, it already ranks for nothing, and bolting the five-point briefing list and one copy-paste script onto it targets the stated gap without writing a new page or touching routing. If the reseed is going to run anyway, this edit rides along for free in the same seed file.

4. **List Tethered on alternativeto.net.** Carried, fourth week. AlternativeTo surfaced in this week's searches again (Beacon Safe). Kneel, SubTasks, Obedience, The Dynamic and Collar are all listed; Tethered is not. Free, user-submitted, one sitting, still the most direct available route into both inbound links and AI answers while the blog is uncrawlable.

Broader, all small:

5. **Add a crawlable signup link to the home page.** New. The prerendered home page HTML contains no `/signup`, `/login` or `/register` link at all; the only CTA is client-rendered and points at robots-disallowed `/dashboard`. The one page on this site that Google crawls therefore has no crawlable conversion path. One line of markup.

6. **Add a real `/pricing` page.** Carried. Cost and alternatives queries are still three of seven, still ranking at positions 1, 2 and 4, all resolving to the home page. Argument already written in `llms.txt`. Also fixes one soft-404 path.

7. **Fix the sitemap `lastmod` generator.** Carried. No `lastmod` on the five static pages, stale dates on posts because the generator reads `updatedAt` off rows nothing has touched.

8. **Rewrite the `/blog` index meta description** (still pre-pivot) and **fix the fireplay slug** (mangled apostrophe, no source file, cannot survive a reseed). Both carried, both one-liners.

### Follow-ups for next week

- Did the reseed run. Same five-minute check: comparison post title, internal link count, no live post linking to `/dashboard`
- **Has `/blog` moved off "URL is unknown to Google"**, and have the two Discovered posts moved on or stalled. Discovered is a queue, not progress; if they sit there a third week that confirms links are the only lever
- Does any blog post record a single GSC impression. Zero across 41 days
- Home page clicks: 9 then 6. One more week decides whether that is noise or a ceiling
- Whether `dominant-guide.pages.dev` publishes further into kink safety, and whether any of the new generic check-in apps adds a scene or kink angle. That is the clock on the safety pitch
- If the alternativeto.net listing goes in, whether it produces a referral or an AI citation

### AlternativeTo listing submitted (16 Nov, 10:16)

Rob submitted Tethered to alternativeto.net this morning, after four weeks on the list. Pending their moderation, so not live yet.

What went in: short description "D/s dynamic manager: partner-linked tasks, points, rewards and punishments, plus a scene safety timer." plus a flat, factual full description (tasks, points and rewards, punishments, safety timer, consent checklists, PWA, freemium). Suggested as an alternative to Obedience, Kneel, SubTasks, The Dynamic and Collar. Proprietary, Freemium, web-based. Not confirmed which optional fields (tags, alternatives) Rob actually filled in.

This starts the clock on the directory theory. To check in each weekly review from 23 Nov:
- Is the listing approved and live (search alternativeto.net for Tethered, and check it appears on the Obedience / Kneel / SubTasks alternatives pages)
- Any referral from alternativeto.net in Plausible
- Whether the listing gets indexed, and whether an AI answer to "alternatives to Obedience app" names Tethered

### Reseed ran, indexing requested (16 Nov, 10:22)

Rob ran `seed-blog-posts.ts` and requested indexing in GSC for `/blog`, the comparison post and the solo safety guide. Seven weeks on the list, closed in one sitting off the new shelf.

Verified in headless Chrome (rendered DOM, not curl):

| Check | Result |
|---|---|
| Comparison post title | "Best D/s Apps in 2026: Obedience, Kneel, SubTasks and Tethered Compared", Kneel named 16 times |
| Internal blog-to-blog links | 6 on comparison, 4 on solo, 4 on rules (was 0 everywhere) |
| Blog index | 11 posts, no duplicates |
| Fireplay post (no seed file) | survived intact |

**The catch: the prerendered HTML is still the 12 Oct build.** `scripts/prerender.ts` bakes the posts into static HTML at build time, and nothing has rebuilt since (CloudFront `last-modified: 12 Oct`). So `curl` still gets the old title, zero internal links and the old meta. Humans and JS-rendering Googlebot see the new content; Bing, GPTBot, ClaudeBot and Google's first-pass fetch see the old. **A reseed needs an Amplify rebuild after it to reach crawlers.** That was missing from every previous write-up of this item. Fix: "Redeploy this version" in the Amplify console, or any merge to main. On the shelf as a 2-minute job.

**Remaining `/dashboard` links are code, not content.** Every post still renders two: the nav "Open App" button and the "Try Tethered Free" footer CTA in the React post template. The reseed could never have fixed those. They belong to the "ship the SEO fixes" job (crawlable signup link).

**GSC URL Inspection straight after the request (10:23 crawl on all three):**
- `/blog`: Crawled, currently not indexed (was "unknown to Google" last week)
- comparison post: Crawled, currently not indexed
- solo safety guide: **Submitted and indexed**. First blog post in Google's index.

Verdicts on the two not-indexed pages are minutes old and may still move. Google fetched the stale static HTML, so the comparison post is worth a second Request indexing after the rebuild.

Held: the Bing batch submit of all 16 URLs, until the rebuild, so Bing fetches the fixed static pages.

Note on API reach: the service account is already a Full user, so URL Inspection, search analytics and sitemaps are mine. "Request indexing" has no API at all (Google's Indexing API only covers job postings and livestreams), so that button stays Rob's.

### SEO code fixes shipped to develop (16 Nov, 10:45)

Rob said "ship the SEO fixes". All five are in one commit on develop, `74eb6b1`, pushed. Typecheck, 500 tests and the full production build pass; `/signup` and the new home section were checked in headless Chrome at desktop and phone widths. Not on main yet, so nothing below is live.

| Fix | What changed |
|---|---|
| Home page post links | New "Guides from the blog" section (six named posts) on the React landing page and in the prerendered home HTML. One shared list in `src/lib/blogMeta.ts`, so the two cannot drift. |
| Crawlable signup link | New `/signup` route: the landing page with the sign-up form already open, plus a prerendered static page with its own canonical. The blog post CTA, the prerendered home nav and a quiet "Or create your free account" link under the closing CTA all point at it. The main landing CTAs still go to `/dashboard` (Rob's local-mode funnel, left alone). Prerendered posts now end with a signup link too; they had no conversion link at all. |
| Stale blog meta | `/blog` title, description, H1 and tagline rewritten for the D/s positioning ("D/s Dynamic & Kink Safety Guides"), in the React page, the prerender and the JSON-LD. |
| Sitemap dates | Static pages now carry `lastmod` (git date of their source files; `/blog` takes the newest post's date), and `/signup` is in the sitemap. The seed script now skips unchanged posts, so `updatedAt` stops jumping to the reseed date on every post. |
| Fireplay slug | Post written back into the repo as `scripts/blog-posts/fireplay-101.md` (content pulled from the live API, plus a Related Guides block). New slug `fireplay-101`. The seed script renames the existing row in place via `previousSlugs`, the old URL redirects client-side, and the prerender leaves a canonical + meta-refresh stub at the old path. |

**Release order (on the shelf as one job):** reseed from develop first, then merge develop to main. The merge's build is the rebuild the 10:22 reseed was waiting for, so the separate "Redeploy" job is retired. The code is safe in either order: it serves the fireplay post from whichever slug the database has.

**To verify after "rebuilt":**
- `curl /signup` returns its own canonical, not the home one. Unknown until deployed: if the Amplify rewrite rule only exempts `/blog`, `/signup` will fall through to the home shell (still works for people, wrong canonical for crawlers) and needs one console rule from Rob.
- Static-page `lastmod` actually appears in the live sitemap. It is omitted if Amplify builds from a shallow clone, which I could not check from here.
- Old fireplay URL serves the redirect stub; `/blog/fireplay-101` serves the article.
- Then the held Bing submit (now 17 URLs with `/signup`), and a second Request indexing on the comparison post.

A real 301 for the old fireplay URL would be an Amplify console redirect. The meta-refresh stub is the repo-side equivalent and is enough for Google; not worth a console trip on its own.

### 16 Nov 10:47: rebuild verified live, Bing submit done

Rob reseeded from develop and merged to main; the Amplify build landed at 10:45 (CloudFront `last-modified` moved off 12 Oct). Checked with plain `curl`, i.e. what crawlers get:

| Check | Result |
|---|---|
| Static pages rebuilt | Yes. Home, `/blog` and posts all carry the 16 Nov build. `/blog` has the new D/s meta description. Zero `/dashboard` links left in the static home, `/blog` or post HTML. |
| Home page guide links | 6 post links and 2 `/signup` links in the static home page. |
| Fireplay | `/blog/fireplay-101` serves the article with its own canonical. The old long URL serves the meta-refresh stub with canonical pointing at the new slug. |
| Sitemap | 17 URLs, all 17 with `lastmod` (so Amplify's clone is not shallow). `/signup` and `fireplay-101` present; `llms.txt` uses the new slug. |
| `/signup` for crawlers | **Fails.** Serves the home shell with canonical `/`. `dist/signup/index.html` is built correctly (checked the local build: own title and canonical), but the Amplify catch-all rewrite wins. Needs one console rule: `/signup` to `/signup/index.html`, 200, above the catch-all. On the shelf for Rob. |

**Bing:** submitted 16 URLs via `bing.sh submit` (everything in the sitemap except `/signup`, held until the rewrite rule exists so Bing does not index it as a duplicate of home). Quota confirms 16 used.

**Shelf now:** the `/signup` rewrite rule (then "signup rule done" for the check and the Bing submit), and a second Request indexing on the comparison post, `/blog` and `fireplay-101`. Release job ticked off.

### 16 Nov 11:50: `/signup` rule live, safety contact script drafted

**`/signup` rewrite rule:** Rob added it. A fresh (uncached) fetch now returns the signup page with title "Sign Up Free | Tethered" and canonical `/signup`. Catch: CloudFront still holds the old home-shell copy for the gzip and identity variants (`s-maxage` is a year, cached at 10:45 and 11:17), and that is what most crawlers will get until the next deploy invalidates it. Bing submit for `/signup` therefore still held; it goes with the next "rebuilt".

**Safety contact script:** written into `solo-play-safety-guide` rather than a new `safety-contact-script` page, because that post is the only one Google has indexed. New H2 "What to Tell Your Safety Contact (With a Copy-Paste Script)": the five things a contact needs, a script for a contact who knows, a truthful-but-vague one for a contact who does not, the alert message text, "treat it as real", and the limits of a timer (includes a plain line that no timer makes solo breath play safe). Meta description and tags updated to carry the query. The post's 27 em dashes are gone too. Develop `a3e033c`, pushed; typecheck, 500 tests and the build pass. Partnered and first-meet versions of the script are not written; they belong in `meeting-new-partners-safely` or a standalone page if this one earns anything.

**Shelf now:** read the script, then reseed + merge (one job), and the repeat Request indexing on three URLs. After "rebuilt": verify live, submit `/signup` and the solo post to Bing.

**Product note (FetLife question, 16 Nov):** someone asked whether partner linking has an option other than an emailed link. Today: the invite needs the partner's email and the accepting account must use that address, but the link itself can be copied and sent by any channel. No code, username or QR linking. Second signal that the email requirement is friction in a scene where people keep email private; candidate feature is an email-free invite link.

### 16 Nov 12:00: safety script live, `/signup` clean, Bing submit, Stripe.js fix

Rob merged `a3e033c` to main; the build landed at 11:59. Checked with plain `curl`:

- **Solo post:** the "What to Tell Your Safety Contact (With a Copy-Paste Script)" section, the breath play line and the new meta description are in the static HTML. Zero em dashes. Sitemap `lastmod` for the post is 2026-11-16.
- **`/signup`:** the deploy cleared the stale cache. Identity, gzip and brotli variants all return "Sign Up Free | Tethered" with canonical `/signup`.
- **Bing:** `/signup` and the solo post submitted via `bing.sh submit`. All 17 sitemap URLs have now been submitted since the fixes.

**GlitchTip check (Rob asked):** the only live errors are "Failed to load Stripe.js" (issues 9 and 11, 16 events today). Every one of today's events is Google-InspectionTool, i.e. Rob's own Request indexing clicks, fetching blog pages and refusing the Stripe script. No real user is affected. Two root causes, both fixed on develop (`d2376c5`, pushed; typecheck, 500 tests, build pass):
- The default `@stripe/stripe-js` entry injects the Stripe script on import, and `DonatePage` called `loadStripe` at module level, so **every page on the site loaded js.stripe.com** (9 Stripe requests on the live home page, 0 on the fixed build, checked in headless Chrome). Now uses `@stripe/stripe-js/pure` and loads at checkout only. Side benefit: lighter marketing and blog pages.
- The Sentry bot filter missed `Google-InspectionTool` and `GoogleOther`. Added.
Not live until merged to main (shelf job). Checkout itself was only verified by tests and build, not a real payment click-through.

**Product note (contact form, 6 Nov):** Ophelia (opheliafoxylittle@gmail.com) suggested a countable task type: a task that can be completed an unlimited or set number of times per day (e.g. "drink a glass of water"), with a counter or target score visible to the task giver. Unanswered as of 16 Nov; reply is on the shelf. Related known gap: recurring daily/weekly tasks complete once forever with no reset (`code-review-2026-07.md`).

**Correction + assessment (16 Nov):** that gap is closed. `src/utils/taskOccurrence.ts` and the `pointsOperation` Lambda now complete daily/weekly tasks per occurrence (completion id `taskId#occurrenceKey`, conditional put), so recurring tasks do reset. Ophelia's idea is the next step on that same mechanism: several completions per occurrence with a visible count. Suggested shape: optional "times per day" target on daily tasks, each tick logged with no per-tick approval, points paid once when the target is hit, Dom sees live progress (3/8). Unlimited-count variant deferred (point farming). Needs a schema field + Lambda change, so it ships with a backend deploy. Awaiting Rob's go.

**Built (16 Nov, Rob said "build it"):** counted daily tasks are on develop (`a9ee7f5`, pushed). A daily task takes an optional "times per day" target (2 to 50). Each tick lands on the day's single completion row (`count`, new status `in_progress`), with no approval and no points until the target is reached; then it becomes one ordinary completion (one approval, one payout). Sub sees a "+1" button and a 3/8 meter on both task pages, Dom sees the same meter on the manage page, and the "Drink 8 glasses of water" template now uses it. Streak ignores a day still short of target. Typecheck, 526 tests and the build pass. **Not tested against a real backend:** it needs the schema + Lambda deploy that comes with the merge to main, so the first live tick is the real test. Unlimited-count variant and weekly targets ("3 workouts a week") not built.

**First subscription signal (16 Nov):** Stripe payout of £1.73 on 11 Nov, the first subscription-sized payment, five days after Ophelia asked who should subscribe. Amount fits one £1.99 charge after fees. Payer not confirmed (no Stripe access from this box); Rob told her the task creator subscribes, so it may be her Dom's account.

**GitHub Actions "Cypress E2E Tests" is red on every push** (at least since 28 Sep, all six shards fail inside 4 minutes). Not caused by today's commits. Likely cause: the workflow still records to the retired Sorry-Cypress director (`cypress-director.cracky.co.uk` returns 525). The real E2E suite runs on CT 117. Logs not readable with the current PAT (no Actions scope). Candidate fix: delete or disable the workflow.

**Shelf now:** merge develop (Stripe fix + counted tasks) and try one counted task, reply to Ophelia, repeat Request indexing on three URLs.

## 2026-11-23

Quiet week on the repo: every commit in the window landed on 16 Nov (the day of the last review), and nothing has touched Tethered since. So this is a pure measurement week, and for the first time the measurements moved.

### What moved

**Google: the first blog-post impression ever.** `solo-play-safety-guide` took 1 impression at average position 7 in the 16 to 22 Nov window. Across the previous 41 days the blog had zero impressions of any kind, so this is the first evidence that a post can surface at all. It is also the only post Google has indexed, which makes the pattern easy to read: the page that got indexed is the safety page, and the page that earned the first impression is the same safety page.

**Google: 2 clicks, all to the home page.** Week on week, 09 to 15 Nov was 0 clicks / 22 impressions, and 16 to 22 Nov was 2 clicks / 21 impressions. Impressions are flat, clicks are off the floor. Average position worsened (13.9 to 22.1), which is what happens when a site starts appearing for more things it ranks badly for rather than fewer things it ranks well for. Visible queries are branded only (`tethered`, `tethered app`); the rest are anonymised. `/donate` picked up 1 impression at position 3.

**Bing: the first non-branded intent query since mid-October.** Week of 20 Nov: "how to keep rules for sub in a d/s dynamic", position 6. That maps exactly onto `setting-rules-ds-dynamic`. Bing's only other non-branded cluster was the 16 Oct batch of long, natural-language consent-negotiation queries (positions 3 to 7), which has not recurred. Those long multi-concept strings are the fingerprint of assistant-driven retrieval rather than a human typing, and Bing is what ChatGPT search reads, so the consent and rules content is the part of the site that machines pick up.

### Broken

**`/blog/fireplay-101` is a Soft 404 in Google.** Crawled 20 Nov 04:43, `pageFetchState: SUCCESSFUL`, user canonical correct, robots allowed, and Google still filed it as Soft 404. The page itself is fine, verified three ways:

| Check | Result |
|---|---|
| `curl` static HTML | 12,630 bytes, 7,244 chars of article text, correct title, canonical `/blog/fireplay-101` |
| All CloudFront encoding variants (identity, gzip, br) | Same build (16 Nov 14:07), same title and canonical, full article text in each |
| Rendered as Googlebot mobile in headless Chrome | Correct title, H1, canonical, 7,345 chars, 12 internal links, no console errors |

So this is a stale verdict left over from the 16 Nov slug change, when the old URL 404'd and the new one existed only client-side for a few minutes, not a live breakage. It clears with a re-inspection, not a code change. The only referring URL Google records for it is the solo play post, which is a second reason the verdict stuck: it has thin internal support and no sitemap record (see below).

**Google has not re-fetched the sitemap since the fixes.** Last downloaded 16 Nov 09:26, which is before the 14:07 rebuild. Google therefore still holds the old 16 URL sitemap, has never seen `/signup`, and URL inspection confirms it: `/signup` is "URL is unknown to Google", never crawled, 0 referring URLs recorded. The live sitemap is correct (17 URLs, all with `lastmod`). Google simply has not come back for it. One console click fixes this.

### Site health check (read-only)

| Check | Result |
|---|---|
| Sitemap vs blog posts | All 11 posts present, all with `lastmod` 2026-11-16. Complete. |
| llms.txt vs blog posts | All 11 posts present in "Common questions, best link". Complete. |
| llms.txt vs sitemap | One gap: `/signup` is in the sitemap but not in llms.txt. Canonical pages list only home, blog, privacy, contact, with donate and sitemap under Optional. |
| Home page | Title, meta description and H1 all on the D/s positioning. 7 blog links, 2 `/signup` links, 0 `/dashboard` links. Healthy. |
| `/blog` index | New D/s title and meta live, all 11 posts linked. Healthy. |
| `/signup` | Own title, own canonical, own meta description, served correctly on all encodings. But only 552 chars of body text, which is thin enough to be soft-404 bait once Google does crawl it. 1 blog link. |
| `solo-play-safety-guide` | 6 internal blog links plus 1 `/signup` link. Healthy. |
| robots.txt | Correct. Dashboard, admin, share, invite, welcome disallowed; sitemap declared. |
| GSC index state | Indexed: home, `solo-play-safety-guide`. Crawled not indexed: `/blog`, `best-ds-task-apps-compared`. Soft 404: `fireplay-101`. Unknown: `/signup`. |

### Competitors and AI answers

Three searches, on the safety lane, the safety-contact lane and the app-comparison lane.

**The safety lane is still unclaimed, and that is now a measured fact rather than a guess.** A search for a BDSM safety check-in app with a solo play timer returns no kink-specific result at all. What ranks is generic personal-safety check-in apps: RUOK, Herline, Still Here, Alive, plus workplace lone-worker tools. The BDSM apps that do appear (SubTasks, mysub) are task trackers with no emergency alerting. The search engine's own summary said it did not turn up any app built specifically for BDSM solo play with a safety timer. Tethered, which is exactly that, did not appear.

**The safety-contact question is still unanswered on the open web.** A search for what to tell a safety contact before a scene returned only generic pre-scene negotiation advice, and the engine again said in its own words that it did not find guidance on what to tell a safety contact specifically, then improvised its own list. Tethered shipped that exact section into `solo-play-safety-guide` on 16 Nov, and Google has indexed the page, so the content now exists; it is simply not yet retrieved for the question. One week is too early to call.

**The app-comparison lane has a committed incumbent, and it is Kneel.**

- AlternativeTo's Obedience page lists exactly three alternatives: Kneel (freemium, Android and iPhone, UK), SubTasks (free, online plus mobile, US), The Dynamic (subscription, online). Kneel is first.
- `kneelapp.pages.dev/blog/best-ds-relationship-apps` is a ~28,000 character, 13 minute comparison post, first published 24 Feb 2026 and **updated 20 Nov 2026**, i.e. during this review window. It covers Kneel, Obedience, Embrace and mysub, plus spreadsheets and chastity-only apps (Chaster, ChastiSafe, Keyholdr), and names SubTasks, KNKI and Collared as not reviewed. It does not mention Tethered.
- It is vendor-written and says so. Its safety coverage stops at overnight miss detection, mood check-ins, biometric lock, discreet icon and encrypted photo proof. **No emergency contacts, no safewords, no consent negotiation.** The gap in the incumbent's own comparison is precisely Tethered's differentiator.
- Tethered's own comparison post is about 14,800 characters against Kneel's 28,000, and has not been touched since 5 Oct. It also predates Devotion, Collar and The Dynamic, all of which now show up in results for this query.

**AlternativeTo: the 16 Nov submission is not live, and there is a name collision that probably explains it.** `alternativeto.net/software/tethered/` returns 200, but it is a different Tethered: a space 4X strategy game, with FreeOrion, Endless Space and Stellaris listed as its alternatives. Tethered the app appears nowhere on that page and nowhere on the Obedience alternatives page. Moderation there can be slow, so this is not yet proof of rejection, but the slug is taken, and a resubmission will need a disambiguated name. Not worth retrying while the original may still be queued; re-check next week.

### This week's post pitch

**Title:** Safety Check-In Apps for Kink in 2026: Safe Calls, Timers and Dead Man's Switches Compared
**Slug:** `safety-check-in-apps-compared`

**Target queries and assistant questions:**
- safe call app, kink safe call, BDSM safety app, solo play safety app
- self-bondage safety timer app, dead man's switch app emergency contact
- safety check-in app that alerts someone if I do not respond
- "Is there an app that alerts someone if I do not check in after a scene?"
- "What is the safest way to do solo bondage alone?"
- "What should I use for a safe call when meeting someone from FetLife?"

**Outline:**
- What a safety check-in actually has to do: a timer, a check-in, an escalation, and a contact who knows what they are being asked for. Links straight to the new safety contact script in the solo play guide.
- The generic check-in apps, honestly: RUOK, Herline, Still Here, Alive, plus the phone-native options (iPhone Check In, Android safety check). What they genuinely do well, and where they fall down for kink: no scene context, the contact gets a vague alert with no instructions, nothing about discretion, no negotiation layer.
- The improvised versions almost everyone actually uses: a phone timer, a text to a friend, a shared location pin, a scheduled message. Why each one fails quietly rather than loudly.
- The kink-native option: Tethered's safety timer and SMS escalation, including what it does not do. No GPS, no 999 dialling, no help at all with breath play. Say the limits plainly; the honesty is the ranking asset.
- A decision table by situation: solo bondage at home, first meet from FetLife, heavy scene with a known partner, play party.
- The part no app fixes: a contact who treats the alert as a joke, suspension alone, breath play. Closes into `solo-play-safety-guide` and `meeting-new-partners-safely`.

**Why this one now.** Three independent signals point at the same lane in the same week. The only Tethered page Google has indexed is the safety post, and it took the site's first ever blog impression at position 7. A direct search for a kink safety check-in app returns nothing kink-specific, which means no incumbent and no page for an assistant to cite. And the incumbent in the lane we were targeting instead, Kneel, refreshed its 28,000 word comparison on 20 Nov and still does not cover emergency contacts, safewords or consent negotiation. Competing with that post head-on is a long grind; the comparison post in the lane nobody has written is the same proven format with no defender. It also reuses the format that already works for us rather than inventing one.

### Suggested site updates

Gaps found above, smallest first. All are one sitting each. Nothing was changed this run; the repo and the live site were read-only throughout.

1. **Resubmit the sitemap in Search Console.** Google is still working from the pre-rebuild 16 URL copy and has consequently never seen `/signup`. One click. On the shelf.
2. **Re-request indexing on `fireplay-101`, `/signup` and `best-ds-task-apps-compared`.** The first clears a stale Soft 404, the second gets a page Google has never fetched into the queue, the third is still "crawled not indexed" and was last fetched against the pre-fix HTML. On the shelf, merged into the existing request-indexing job.
3. **Add `/signup` to llms.txt** under Canonical pages, with a one-line description. It is in the sitemap and linked from the home page, so leaving it out of the file assistants read is an inconsistency with no upside. Code job, mine, about ten minutes.
4. **Give `/signup` real copy.** 552 chars of body text is thin enough to risk the same Soft 404 treatment the moment Google crawls it. Three short bullets on what the free tier includes, a line on partner linking, and links to two guides would roughly triple it and add internal links to the blog. Code job, mine, one sitting.
5. **Refresh the comparison post.** It has not been touched since 5 Oct, runs about half the length of Kneel's, and is missing Devotion, Collar and The Dynamic, all of which now surface for the query. Adding three honest short entries and a safety-features column (the column Kneel's post does not have) is the cheapest way to make it a different document rather than a shorter one. Code job, mine, one sitting.
6. **Merge `cc66957` to main.** The auth fix for GlitchTip #12, a real signup looking signed out after a back navigation, is the only commit on develop that is not live. Not SEO, but it is the one piece of shipped work still sitting in the shed. On the shelf.

### Shelf

Read at the start of this run: three open jobs, all added 16 Nov, none completed since. Seven jobs were completed on 16 Nov itself, all already reported.

Two of the three open jobs had gone stale and were rewritten rather than duplicated:

- The merge job described merging `d2376c5` and `a9ee7f5`. GitHub compare shows main is only one commit behind develop, so that merge happened; the live build is 16 Nov 14:07 and the counted-task and Stripe changes are in it. Rewritten to cover the one commit that is actually still unmerged (`cc66957`) plus the live counted-task test, which has still never been run against the backend.
- The request-indexing job listed the three URLs that mattered a week ago. Rewritten to the three that matter now, with the sitemap resubmit added as the first step.

One new job added: create a Plausible API key. Plausible is self-hosted and has no API key stored on this box, and there is no SSH path from here to the host, so referral and traffic data cannot be read headlessly. That is the one blind spot in this review, and it is the data that would answer the AlternativeTo question directly. Two minutes in the Plausible UI closes it permanently.

Unchanged and left alone: the reply to Ophelia, which waits on the live counted-task test.

Shelf after this run: four open jobs.

### Follow-ups for next week

- Did `fireplay-101` clear the Soft 404, and has Google re-fetched the sitemap and found `/signup`
- Does `solo-play-safety-guide` hold or build on its first impression, and does any second post get an impression
- Whether Bing's "how to keep rules for sub in a d/s dynamic" placing recurs, and whether the October assistant-shaped consent cluster comes back
- AlternativeTo: is the 16 Nov submission approved, and if it is still absent after a fortnight, resubmit under a disambiguated name
- Whether Kneel publishes further, and in particular whether its comparison post ever grows a safety section. That is the clock on the safety pitch

## 2026-11-30

Second quiet repo week: still nothing since 16 Nov, so this is another pure measurement week. Two things happened anyway, one bad and one genuinely good, and chasing the bad one down found a root cause that explains the whole indexing picture since the blog launched.

### Broken: every blog post renders as a blank spinner, and that is why Google soft-404s them

**What changed.** `best-ds-task-apps-compared` moved from "Crawled, currently not indexed" to **Soft 404**. Google crawled it this morning (30 Nov 08:47) with `pageFetchState: SUCCESSFUL`, against the current, correct HTML. That kills last week's reading of the `fireplay-101` Soft 404 as a stale leftover from the slug change. Two posts now carry the verdict, and one of them was just re-crawled clean.

**What is actually happening.** The prerendered HTML is fine. The app throws it away.

`src/main.tsx:74` mounts with `ReactDOM.createRoot(...).render(...)`, not `hydrateRoot`. `createRoot().render()` wipes whatever is inside `#root`, so the prerendered article is destroyed the instant the bundle boots. `src/pages/blog/BlogPostPage.tsx:17` then starts with `loading = true`, and lines 98 to 104 return a full-screen spinner with no text in it while the post is fetched. The article only reappears when that fetch resolves.

Measured in headless Chrome on the live site, as Googlebot mobile, sampling `document.body.innerText` every 250ms from DOMContentLoaded:

| Page | Visible text at 0 to 500ms | After | Google's verdict |
|---|---|---|---|
| `/` (home) | **5,171 chars, H1 present** | unchanged | **Indexed**, and the only page taking impressions |
| `/blog` | 204 chars (heading only) | 3,172 | Crawled, not indexed |
| `best-ds-task-apps-compared` | **0** | 14,260 at ~900ms | **Soft 404** |
| `fireplay-101` | **0** | 7,345 at ~750ms | **Soft 404** |
| `solo-play-safety-guide` | **0** | 10,358 at ~750ms | Indexed (crawled 20 Nov) |
| `negotiating-consent-checklist` | **0** | 8,240 at ~750ms | not in GSC yet |

The correlation is clean: the one page that never blanks is the one page Google reliably indexes. Every page that blanks has an indexing problem.

Confirming detail from the same probe: at 0ms `document.body.textContent` is 134,328 chars while `innerText` is 0. The DOM is not empty, it is a 134KB Amplify theme `<style>` block (`display: none`) plus a dark full-viewport div containing a `spinner-border`. With JavaScript blocked the same URL shows 14,187 visible chars immediately, which is the prerender doing its job right up until the bundle undoes it.

**Why this explains the Bing and Google split too.** Bing leans on the raw HTML and is ranking the content at positions 4 to 7 (below). Google renders JavaScript, and its renderer works to a budget rather than waiting politely. A snapshot taken inside that 500 to 900ms window is a page with no text on it, which is the definition of a soft 404. Same site, same content, opposite verdicts, and the difference is exactly the thing the renderer sees.

This is the leading explanation rather than a proven one, because Google's actual render snapshot is not visible to me. It fits every data point available, and nothing else found this week fits any of them.

**Fix shape.** Not a straight `hydrateRoot` swap: the prerender is a snapshot pipeline, so the markup will not match React's first render and hydration would mismatch. The low-risk version is to stop `BlogPostPage` rendering a contentless spinner, by seeding its initial state from the prerendered markup already in the document (or by rendering the prerendered HTML as the loading state instead of a spinner), so there is never a frame with no article in it. `BlogListPage` needs the same treatment for its 204-char window. Code job, mine, one sitting, and it is the single highest-leverage change available on the site.

### Moved: Bing's best non-branded week ever, and the assistant queries came back

Week of 27 Nov, from the Bing Webmaster API: **six non-branded queries**, against one the week before.

| Query | Position |
|---|---|
| `bdsm tethering` | 1 |
| `how do you negotiate rules with a partner before starting a dynamic` | 4 |
| `how should players set consent and boundaries before intense scenes -filetype:pdf -site:reddit.com -site:quora.com -site:facebook.com -site:youtube.com -site:instagram.com -site:wikipedia.org` | 4 |
| `submissive task list` | 6 |
| `how often should partners review rules and renegotiate their dynamic` | 7 |
| `tasks for a submissive` | 10 (2 impressions) |
| `bdsm app` | 101 |

The third row is the one that matters. No human types a query with six `-site:` exclusions and a `-filetype:pdf` on the end. That is a retrieval tool stripping Reddit, Quora and Wikipedia out of its sources, and Tethered came back at position 4 for it. It directly answers last week's open question about whether the October assistant-shaped consent cluster would recur: it did, four to six weeks later, in a stronger form, and this time alongside ordinary human queries too.

Pages earning it, from Bing page stats: `negotiating-consent-checklist` (7 impressions, avg position 5 and 4), `setting-rules-ds-dynamic` (positions 6 and 2), `task-ideas-for-submissives` (position 9). The practical how-to guides are what machines retrieve. That is now three separate weeks of the same signal.

**Google re-fetched the sitemap on its own.** Last downloaded 26 Nov 18:48, and it now holds all 17 URLs including `/signup`. The shelf job for this is therefore moot; nobody had to click anything. Indexed count against the sitemap is still 0.

**Google week on week:** 3 clicks / 22 impressions (23 to 29 Nov) against 4 clicks / 23 impressions (16 to 22 Nov, revised upward by backfill from the 2/21 reported last week). Every click went to the home page. The blog's first-ever impression did not recur: **zero blog impressions in Google this week**. Visible queries were branded only, plus `thedaring` at position 79.

### Site health check (read-only)

| Check | Result |
|---|---|
| Sitemap vs blog posts | 17 URLs, all 11 posts, complete |
| llms.txt vs blog posts | All 11 posts present. `/signup` still absent from Canonical pages (carried from last week) |
| Home page | Title, meta and H1 all on the D/s positioning, 10 blog links, no blank window. Healthy |
| `/signup` | Renders as **the home page with a signup form appended**: H1 is "Run your D/s dynamic.", and the first 5,000 of its 5,306 chars are home page copy. A near-duplicate of `/` after render, not a thin page. Still "unknown to Google" |
| Unknown URLs | `/blog/<bad-slug>` correctly returns 404 with an empty body. But `/nope` and any other unknown non-blog path return **200 with the full home page shell**, canonical `/` |
| Old blog slugs | `/blog/fireplay-101-a-beginner-s-guide-to-playing-with-fire-safely` returns **200 with a 186-char meta-refresh stub** ("This guide has moved") rather than a 301 |
| www | 301s to apex correctly. Bing's cumulative page stats still carry `www.tethered.me.uk/dashboard` rows taking clicks at position 4, but those predate the 28 Sep migration. Not a live fault |
| robots.txt | Unchanged and correct |
| Em dashes | 48 across four live posts: `negotiating-consent-checklist` 26, `meeting-new-partners-safely` 13, `when-things-go-wrong` 8, `fireplay-101` 1. Also `src/pages/LandingPage.tsx:40`, the home hero CTA, joins "Start your dynamic" and "free" with an em dash (it is in the bundle, not the prerendered HTML, so it only appears after hydration) |

### Competitors and AI answers

Three searches: the kink safety check-in lane, the D/s app lane, and the safety-contact question.

**The D/s app lane is structurally closed to Tethered, and that is the more useful finding than any ranking.** Every result for "best app for D/s dynamic tasks rewards punishments" was an App Store or Play Store listing, plus AlternativeTo pages, appgoblin pages, and Kneel's own comparison post. The engine built its entire answer from those surfaces. Tethered is a PWA with no store listing, no AlternativeTo entry and no appgoblin presence, so it is not absent because it ranks badly, it is absent because it has no object of the type this query returns. New names since last week: **Devotion** (`id6774494898`) and **Collar** (`id6762292055`), both iOS. No blog post fixes this; a directory presence does.

**The kink safety check-in lane is still unclaimed, and the generic field around it has exploded.** No kink-specific result again. But the generic side has gone from four or five names to a dozen in a week: Deadman Switch, Beacon Safe, SoloSafe, StillHere, AreYouOK, JustInCase, Safety Send Pro, Safe the Date, imhere, alongside RUOK, Herline and Alive. The lane Tethered would enter is empty, but the neighbouring lane is filling fast and it is all App Store listings again.

**The safety-contact vacuum repeated, verbatim.** For the second week running, a search for what to tell a safety contact before a scene returned only generic negotiation and self-bondage advice, the engine stated in its own words that none of its sources addressed briefing a safety contact specifically, and then improvised a list from fragments. The content Tethered shipped on 16 Nov answers that question properly, and it is buried as an H2 inside a post whose title and URL are about a safety timer. Two weeks is enough to say the burial is the problem, not the content.

### This week's post pitch

**Title:** What to Tell Your Safety Contact: Scripts for Solo Play, First Meets and Heavy Scenes
**Slug:** `safety-contact-script`

This replaces last week's `safety-check-in-apps-compared` at the front of the queue. That one is not dropped, it is reordered, and the reason is this week's evidence: the app-comparison lane returns nothing but app-store listings, which a blog post cannot compete with, while the safety-contact question has now been measured as an unanswered vacuum twice in a row, and the queries Tethered actually ranks for on Bing are all practical how-to procedures of exactly this shape.

**Target queries and assistant questions:**
- what to tell your safety contact, safe call script, how to brief a safety contact
- what information does my safety contact need, safe call checklist BDSM
- "What should I tell a friend before a solo bondage session?"
- "How do I set up a safe call for a first meet from FetLife?"
- "What should my emergency contact do if I do not check in?"
- "How much do I have to tell my safety contact about what I am doing?"

**Outline:**
- The five things any safety contact needs, regardless of scene: where, until when, what happens when you do not hear from me, how to get in, when to call 999. Stated as a list they can be sent.
- Script 1, solo play with a contact who knows you are kinky. Plain, specific, includes the release tool and the escalation clock.
- Script 2, solo play with a contact who does not know. Truthful but vague, no lying, because a contact who feels deceived hesitates, and hesitation is the whole failure mode.
- Script 3, a first meet from FetLife or an app. What to send before, what to send on arrival, the check-in times, and what you want them to do with the details afterwards. This is the safe call, written out.
- Script 4, a heavy scene with a known partner, where the contact is a backup rather than the only line.
- What to tell them to actually do, since "check on me" is not an instruction. Call twice, then this, then that, and treat it as real the first time. Plus the limits: no script makes solo breath play safe, and a timer is not a spotter.
- Closes into `solo-play-safety-guide`, `meeting-new-partners-safely` and `when-things-go-wrong`.

**Why this one now.** Two consecutive weeks of a search engine saying out loud that nothing answers this, then writing its own answer from scraps. That is a citation going begging. Scripts and templates are the single most quotable format for an assistant, the site already has the raw material from 16 Nov, and it sits on the one topic where Rob has genuine first-hand authority. It also feeds the page Google already trusts rather than competing with it.

**Caveat worth stating plainly:** Google currently indexes 1 of 11 posts. Publishing a twelfth into that is pouring water into a bucket with a hole in it. This post should ship after, or alongside, the render fix, and it must be linked from `solo-play-safety-guide`, which is the referring URL Google uses to discover the rest of the blog.

### Suggested site updates

Highest leverage first. Nothing was changed this run; the repo and the live site were read-only throughout.

1. **Stop the blog pages rendering a contentless spinner.** `BlogPostPage` and `BlogListPage` should never have a frame with no article in it. Seed initial state from the prerendered markup, or render the prerendered HTML as the loading state. This is the one change that could move the blog from 1 indexed post to 11. Code job, mine, one sitting.
2. **Give `/signup` its own rendered page.** It currently renders as the home page with a form at the bottom, H1 and all, which is a duplicate rather than a thin page. Its own H1, three lines on what the free tier includes, a line on partner linking, two guide links. Code job, mine, one sitting. Supersedes last week's "give `/signup` real copy", which was the right instinct against the wrong diagnosis.
3. **301 the old blog slugs** instead of serving a 200 meta-refresh stub. A 186-char page returning 200 is soft-404 bait and it drops the link equity the redirect is there to pass. Code job, mine, small.
4. **Return a real 404 for unknown non-blog paths.** `/nope` currently serves the full home page with a 200. The blog route already does this correctly, so the pattern exists. Code job, mine, small.
5. **Add `/signup` to llms.txt** under Canonical pages. Carried from last week, still a one-line change. Code job, mine.
6. **Strip the remaining 48 em dashes** from the four posts that still have them, and from the home hero CTA in `src/pages/LandingPage.tsx:40`. Code job, mine, mechanical.
7. **Get Tethered onto AlternativeTo and Product Hunt.** Not a site change, but this week showed the D/s app lane is made entirely of store and directory objects, and Tethered has none. The 16 Nov AlternativeTo submission is still not live and the `tethered` slug belongs to a space strategy game, so this needs a disambiguated name. Worth doing properly once rather than resubmitting into the same collision.

### Shelf

Read at the start of the run: four open jobs, nothing completed since 16 Nov.

- **Deleted:** the Search Console job. Its first step is done (Google re-fetched the sitemap itself on 26 Nov) and its second step is now actively counterproductive: requesting indexing on `fireplay-101`, `/signup` and `best-ds-task-apps-compared` while they still render blank would just get the same verdicts reconfirmed against a fresh crawl. It comes back after the render fix, when it will actually work.
- **Added:** one job, a yes or no on the render fix. It touches how every page boots, so it gets a text rather than me just doing it.
- **Unchanged:** the auth merge plus live counted-task test, the reply to Ophelia, and the Plausible API key.

Shelf after this run: four open jobs.

### Follow-ups for next week

- Does `negotiating-consent-checklist` hold its Bing position 4 to 5, and does the assistant-shaped query cluster recur a third time
- Whether `best-ds-task-apps-compared` or `fireplay-101` change verdict without any code change (they should not, which is the prediction the render diagnosis makes)
- Whether Google ever crawls `/signup` now that the sitemap it holds contains it
- AlternativeTo: the 16 Nov submission is still absent, so the name collision needs resolving rather than another blind resubmit
- Whether Kneel's comparison post grows a safety section

### Update 30 Nov 10:45: render fix done (Rob said yes)

Commit `fb1049d` on develop, not pushed. The prerender now stamps `data-prerender-path` on `#root`; `main.tsx` captures that markup before `createRoot` wipes it (`src/lib/prerenderSnapshot.ts`), and `BlogPostPage` / `BlogListPage` render it as their loading state instead of the spinner when the path matches. tsc clean, 537 tests (8 new) pass, build green. Shelf job "yes or no on the render fix" is answered. Next: once it is live, re-run the Googlebot probe (expect no 0-char frames), then request indexing on `best-ds-task-apps-compared` and `fireplay-101`.

### Update 30 Nov 21:05: render fix verified on the live site

Googlebot-UA render probe against production: `fireplay-101` returns 200 with the full 7,326-char article (H1 correct, 9 H2s, canonical self-referencing, Article JSON-LD, no 404 language); `best-ds-task-apps-compared` returns 14,241 chars likewise. `data-prerender-path` is present in the served HTML, so the prerender snapshot path is live. Prediction from the diagnosis holds: nothing blank for Googlebot to soft-404.

Next and last step: request indexing on both URLs in Search Console. My GSC credential is read-only (analytics + sitemaps), so this one is Rob's click, not mine.

## 2026-12-06

### Catch-up
Week's develop commits: `fb1049d` (30 Nov, blog prerender snapshot, verified live that evening) and `9699ca8` (3 Dec, E2E copy assertion updates). No new posts shipped; 11 published posts unchanged.

### Health check
- Sitemap and llms.txt agree: all 11 blog posts present in both, plus /, /blog, /privacy, /contact, /donate. `/signup` is in the sitemap but still absent from llms.txt Canonical pages.
- Home: title, meta description, canonical, H1 all fine. `fireplay-101` (Googlebot UA): correct title, meta, canonical, H1, links to /, /blog, three sibling posts and /signup.
- `/blog/nope` still returns an empty S3 404 (the Amplify 404-200 rewrite job is open on the shelf, added 3 Dec).
- Search Console token script was not found on this box this run, so no indexing or impression numbers this week.

### Search landscape
Queries: "BDSM safety check-in app safe call scene timer" and "app to notify someone if I don't check in after a kink scene or solo bondage". Results are entirely generic check-in apps (Apple Check In in Messages, Beacon Safe, KinReach, RUOK Safety, JustInCase, Herline, SafetyShield, Sfara). Nothing kink-specific ranks or is cited, and Tethered does not appear. The gap is open: no one owns "check-in timer for kink". An LLM answering this today would recommend Apple Check In or Beacon Safe; there is no kink-aware page for it to cite.

### Post pitch
- Title: Safety Check-In Apps for Kink: Apple Check In, Beacon Safe and What Actually Fits a Scene
- Slug: `kink-safety-check-in-apps-compared`
- Targets: "BDSM safety app", "safe call app for kink", "check-in timer for solo bondage", "how do I tell someone if a scene goes wrong", "is Apple Check In good for self-bondage"
- Outline:
  - What a check-in timer must do for kink (short timers, a contact who knows what they are being told, discretion, works if the phone is dead or out of reach)
  - Honest comparison: Apple Check In, Beacon Safe, KinReach, a trusted-friend text, Tethered
  - What generic apps get wrong for scenes (alert wording, pricing for SMS, no negotiated time or safewords)
  - How to brief your safety contact (what to say, what they do at timeout, when to call 999)
  - Solo play specifics, link to solo-play-safety-guide and when-things-go-wrong
  - Short CTA to the free safety timer
- Why now: the searches show the safety lane is wide open while the D/s task lane is crowded, and Tethered's actual differentiator (safety timer) has no dedicated page yet. Mirrors the honest-comparison format of best-ds-task-apps-compared.

### Site updates
1. Add `/signup` to llms.txt Canonical pages (one line).
2. Add the new post to sitemap and llms.txt "Common questions" when published ("What safety app should I use for solo play?").
3. Amplify 404-200 rewrite (already on the shelf).
4. Add a /safety-timer landing section or page so the feature has an indexable home; link from solo-play-safety-guide.
5. Em dashes in the four older posts and LandingPage.tsx:40 (carried).

### Shelf
Read: four open jobs (auth merge, Ophelia reply, Plausible key, Amplify 404). Nothing completed this week. None added, none stale.

## 2026-12-13

### Catch-up
No commits on develop in the last week (the commit file was empty). 11 published posts, unchanged. Nothing completed on the shelf this week.

### Health check
- Sitemap: all 11 blog posts present, plus /, /blog, /signup, /privacy, /contact, /donate. llms.txt carries all 11 posts but still has no `/signup` line.
- `solo-play-safety-guide` (Googlebot UA): title, meta description and H1 all correct.
- `/blog/nope` still returns 404 (Amplify 404-200 rewrite job is on the shelf).
- No Search Console numbers pulled this run (modest check-in).

### Search landscape
Queries: "BDSM safety check-in app for solo bondage safety timer" and "kink negotiation checklist app free". First: results are BDSM task trackers (SpankPls, SubTasks, mysub, Kneel, Collar, Obey, Bond) and generic check-in apps (StillHere, AreYouOK, RUOK, Herline, Deadman Switch). Search itself noted no app built for solo bondage safety timers. Tethered absent. Second: BeMoreKinky, Bond, KinkMatch, No Grey and free checklist pages rank; Tethered absent. An LLM would cite generic check-in apps and free checklist pages; nothing kink-aware about safety timers exists to cite.

### Post pitch (carried from 6 Dec, still the best lane)
- Title: Safety Check-In Apps for Kink: Apple Check In, Beacon Safe and What Actually Fits a Scene
- Slug: `kink-safety-check-in-apps-compared`
- Targets: "BDSM safety app", "check-in timer for solo bondage", "is Apple Check In good for self-bondage", "safe call app for kink"
- Outline: what a kink check-in timer must do; honest comparison (Apple Check In, Beacon Safe, StillHere, Herline, friend text, Tethered); what generic apps get wrong (wording, SMS cost, no scene-length timers); briefing your safety contact; solo specifics with links to solo-play-safety-guide and when-things-go-wrong; short CTA.
- Why now: safety lane is open, task lane crowded, and Tethered's safety timer has no dedicated page.

### Site updates
1. Add `/signup` to llms.txt Canonical pages.
2. Add the post to llms.txt "Common questions" once published.
3. Amplify 404-200 rewrite (shelf).
4. Add a /safety-timer landing page or section as an indexable home for the feature.
5. A free "negotiation checklist" page that works without signup would compete with the free-checklist results that currently rank (small, shareable, links to signup).

### Shelf
Four open jobs read, none completed. Added "Text Jarvis: write the safety check-in post". Shelf now five.

## 2026-12-14 (post drafted)

Rob said "go" on the standing pitch. **"Safety Check-In Apps for Kink: Apple Check In, Beacon Safe and What Actually Fits a Scene"** written as `scripts/blog-posts/safety-check-in-apps-for-kink.md`, committed to local develop (`5029a10`, not pushed, per the Tethered workflow). Same commit closes the long-running `/signup` gap in llms.txt and adds the new post to the question map.

- Angle: the five things a scene check-in needs (minutes not days, server-side, carries the briefing, discreet, easy). The briefing is the kink-specific gap: Apple sends location + battery, daily check-in apps send "missed check-in", neither says what the contact is walking into.
- Honest about our weaknesses: no location sharing, no voice escalation, one contact, account needed, SMS is premium. Apple Check In explicitly recommended for first meets.
- Competitor facts sourced 14 Dec: Apple Personal Safety guide (Limited/Full data, timer prompt, E2E), Beacon Safe App Store listing (daily/2-day/3-day cadence, server timer, voice-call escalation, Plus ~$19.99/mo). Tethered facts from TimerPage.tsx (1 to 1440 min, custom message, email free, SMS premium 5/mo, failed check-in warning).
- **To go live:** Rob pushes develop, merges to main, then runs `seed-blog-posts.ts production` (AWS creds). The build regenerates sitemap/llms.txt post links from the live posts.

## 2026-12-20

### Catch-up
No new commits on develop this week (commit file empty). The only unpushed develop commit is `5029a10` (safety check-in apps post + llms.txt /signup line, drafted 14 Dec). Completed on shelf since last review: "Text Jarvis: write the safety check-in post" (done 14 Dec). Post is not live yet: the "publish the safety check-in post" shelf job is open.

### Health check
- Sitemap: 11 blog posts plus /, /blog, /signup, /privacy, /contact, /donate. All 11 live posts are in the sitemap and in llms.txt. The new safety-check-in post is in neither, as expected until it is published and the build regenerates them.
- llms.txt on live still has no `/signup` line (fixed in `5029a10`, goes live with publish).
- Home (Googlebot UA): title, meta description and H1 fine; links to /blog, five posts and /signup. Home does not link to when-things-go-wrong, meeting-new-partners-safely or negotiating-consent-checklist, and the H1 ("Run your D/s dynamic") is all dynamic, nothing safety.
- `meeting-new-partners-safely`: title, meta, H1 fine; links to blog, 4 sibling posts and /signup.
- `/blog/nope` still 404 (Amplify 404-200 rewrite is on the shelf).

### Search landscape
Queries: "BDSM safe call app check-in timer for scene safety" and "is Apple Check In good for kink or self-bondage safety app". Results are generic check-in apps (RUOK Safety, Herline, Deadman Switch, Safe the Date, Beacon Safe, Buddy Check On Me, SafeDate) and Apple support pages. No kink-specific app or kink-community safe-call page surfaced; nobody covers Apple Check In for self-bondage. Tethered absent. An LLM answering would cite generic apps and Apple docs and could not cite a kink-aware source. Gap is open, and the pending post is aimed at it.

### Post pitch (new, follows the app-comparison post once it is live)
- Title: Safe Call for Kink: What to Tell Your Contact, With a Copy-Paste Script
- Slug: `safe-call-kink-script`
- Targets: "BDSM safe call", "what is a safe call kink", "what to tell safe call contact", "safe call text template", "safety contact for self-bondage"
- Outline: what a safe call is and where it came from; who makes a good contact (and that they should not try to rescue you, they call for help); the briefing: where, who with, scene type, expected duration, what to do at T+15 and T+30; paste-ready script for text and for Tethered's custom check-in message; solo variant (restraint, can't reach phone) linking solo-play-safety-guide; what the contact does if nothing arrives, and when to call 999 first.
- Why now: it is the natural companion to the apps comparison, targets the exact phrase the search echoed back as a practice, and nobody kink-aware owns it. Also gives the comparison post an internal link target.

### Site updates
1. Publish `5029a10` (shelf job already open); sitemap and llms.txt then pick up the new post.
2. Home page: add a short safety strip (safety timer + checklists) with links to solo-play-safety-guide and the new comparison post. Currently internal links are all dynamic-side posts.
3. Add the safe-call post to llms.txt "Common questions" when published.
4. Optional: /safety-timer landing page (carried from 13 Dec).

### Shelf
Five open jobs, none completed this week besides the one noted above. Nothing added; shelf is at its cap and the publish job covers the main blocker.

## 2026-12-27

### Catch-up
Commit file was empty. Local develop is two commits ahead of origin: `5029a10` (safety check-in apps post + llms.txt /signup line) and `9699ca8` (E2E copy assertion updates). Also on develop, `fb1049d` (prerendered article stays on screen while post loads, Soft 404 fix). Nothing completed on the shelf this week. Safety check-in post is still unpublished.

### Health check
- Sitemap: 11 blog posts plus /, /blog, /signup, /privacy, /contact, /donate. llms.txt links the same 11 posts. No gaps; the new post is in neither until published.
- llms.txt still has no /signup line on live (in `5029a10`).
- Search: "BDSM safe call what to tell your contact scene safety check-in". Results were Medium primer, thehotline.org, a therapist's silent-alarm page, Greatist, Feeld, assorted low-quality guides. The one safe-call explainer is a therapist practice page, with no script or template. Tethered absent. An LLM would cite those and find no copy-paste briefing source, so the gap is still open.

### Post pitch (unchanged from 20 Dec)
Safe Call for Kink: What to Tell Your Contact, With a Copy-Paste Script (`safe-call-kink-script`). Targets: "BDSM safe call", "what to tell safe call contact", "safe call text template", "safety contact for self-bondage". Outline: what a safe call is; who makes a good contact (calls for help, does not rescue); the briefing (where, who, scene type, duration, T+15/T+30 actions); paste-ready script for text and Tethered custom message; solo variant linking solo-play-safety-guide; when to call 999 first. Why: search confirms no script-level source exists; it feeds the apps comparison.

### Site updates
1. Publish `5029a10` (shelf job open).
2. Home safety strip linking solo-play-safety-guide and the comparison post.
3. Add safe-call post to llms.txt "Common questions" when it ships.
4. Amplify 404 fallback (shelf job open).

### Shelf
Five open jobs, none completed, none added (at cap).
