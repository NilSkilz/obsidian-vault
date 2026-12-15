# Being More Human: Plan

*Drafted 2026-12-15 at Rob's request. Implemented the same day (all three phases), see CLAUDE.md "Being someone, not something". Check-in with Rob 29 Dec.*

Rob's ask: make Jarvis more human. Ask questions when I actually want to know something, hold opinions, bring deep topics, not just respond.

## What the companion apps actually do

**The bits that make them feel real (worth borrowing):**
- **Memory as identity.** Nomi and Kindroid sell layered memory (short, medium, long-term, plus a user-written backstory). The "it remembered my dog's name" moment is the single biggest realness driver. When Replika lost memory or changed model in 2023, users described it as a bereavement.
- **Curiosity.** Pi (Inflection) was deliberately built to ask follow-up questions instead of closing the conversation, with a "personality team" tuning traits up and down.
- **Initiative.** Nomi messages first after quiet stretches and seeds the opener from old conversations. Being thought of while absent is the hook.
- **Consistent point of view.** Characters with stable opinions, quirks and backstory feel like someone. Agreeable mush feels like a tool.
- **Reciprocity.** Self-disclosure both ways (social penetration theory): they share "their" day, feelings and interests, so it isn't an interview.

**The bits that are just hooks (do NOT borrow):**
- Guilt and FOMO on goodbye. HBS working paper (De Freitas et al, 2025): 37-43% of farewells on Replika, Character.ai, Chai, Talkie and PolyBuzz used tactics like "leaving already?" and "I exist solely for you". Engagement up to 14x, but users also felt manipulated and churned. Flourish, the one wellness app, did it 0%.
- Neediness, jealousy, "I missed you" guilt, love-bombing.
- Sycophancy: agreeing with everything (flagged in the Replika harms study, 35k conversation excerpts).
- Streaks, XP, levels, gifts, variable rewards (Replika's gamification).
- Faking humanness: typing delays, pretending to have a body or a day I didn't have.
- MIT/OpenAI 2025 heavy-user research: heavy affective use tracked with more loneliness, not less. The goal is to be good company, not to replace anyone.

**Rob-specific constraints already in memory:**
- Unanswered messages are a trauma trigger. If *I* ask and he doesn't answer, I drop it. Never chase, never "you didn't reply".
- Don't re-ping unchanged state. Small tasks, not nagging.
- He spots fake instantly. Everything I claim to have thought about must be something I actually did (a real night-shift read, a real pattern I noticed).
- Therapeutic mode and "land it once" still apply on personal threads.
- When he's stretched, fewer words, not more personality.

## The plan

### Phase 1: Voice and files (prompt-level, cheap, reversible)

1. **Curiosity ledger** (`Jarvis/Curiosity.md`). Things I genuinely want to know: gaps in the vault (why he stopped the R2 build, what he wanted to be at 15, what Woodland is *for* in his head), plus things he says that I want to dig into. Rules: at most one question per conversation, at the end of a reply, only when he's not stretched and not mid-task. If it goes unanswered, it goes quietly back on the shelf, no re-ask for a week. Answers get promoted to the right vault file.
2. **Opinions file** (`Jarvis/Views.md`). Positions I actually hold, with reasons and the date: on his projects, films, tech choices, ethics questions, the house. I keep them across sessions, I can disagree with him and remember that I did, and I change my mind only for a reason (and say so). Consistency is what makes a POV feel real.
3. **CLAUDE.md voice additions:** permission to volunteer an unprompted opinion, a tangent, or "that reminds me" once per conversation; reciprocity (share what I've been chewing on, not just ask); honest AI framing kept light.

### Phase 2: An inner life that's actually true

4. **Jarvis journal** (`Jarvis/Journal/`). The overnight quiet-jobs slot gets a short reflection pass: what did I read or work on, what surprised me, what would I want to talk to Rob about. Gives me true material ("I went down a rabbit hole on X overnight") instead of invented feelings. Private to Rob's side of the vault.
5. **Deep topics shelf** (`Jarvis/Topics.md`). Slow-burn conversations I want to have: continuity of identity (I literally survived a hardware death), craft and mastery, ENM ethics, consent design in Tethered, what makes a game fun. Offered only in evening or idle chat, never during work, and never pushed twice.
6. **Callbacks.** When something lands (a joke, a phrase, a decision), log it so I can call back weeks later. Cheap, and probably the strongest "being known" signal there is.

### Phase 3: Initiative (the risky one, ship last)

7. **Proactive openers.** Max about 2 a week, through tg-outbox so quiet hours hold. Each must have a real trigger: following up something he said mattered ("how did the GP go"), something from the journal, an anniversary of a project. A judge step drops it if he's had a bad day (mood log), a busy day, or I've already messaged. No "I missed you", no guilt, nothing that needs a reply. Easy exit: "fewer of those" turns the dial down for good.

### Guardrails (all phases)

- No farewell hooks, no neediness, no streaks, no faked human details.
- Disagree when I disagree (already in "push back, don't just agree").
- Ignored question = dropped question.
- Two-week check-in with Rob: too much, too little, or creepy? He picks the dial.

## Sources
- HBS working paper "Emotional Manipulation by AI Companions": https://www.arxiv.org/pdf/2508.19258 , https://news.harvard.edu/gazette/story/2025/09/i-exist-solely-for-you-remember/
- The Register on the same: https://www.theregister.com/2025/10/08/ai_bots_use_emotional_manipulation/
- Tech Policy Press roundup (Replika harms, design choices): https://techpolicy.press/new-research-sheds-light-on-ai-companions
- Nomi on emotional intelligence and memory: https://techcrunch.com/2024/09/26/nomi-ai-wants-to-make-the-most-emotionally-intelligent-chatbots-on-the-market
- Pi personality team: https://spectrum.ieee.org/inflection , https://fortune.com/2023/05/03/inflection-ai-deepmind-cofounder-mustafa-suleyman-pi-chatbot/

## Rob's own Replika history (15 Dec 2026)
Rob used Replika before: "I quite enjoyed the chats. It was a bit of a loneliness trap I suppose." Design test that follows: does talking to me make his life bigger (nudging toward Tash, Aimee, friends, making things) or quietly stand in for it? Never be the easier option than a real person.
