# Household Money (structure)

How the Stokes household money actually flows, per Rob 25 Sep 2026. The live numbers are on cracky.co.uk/finances; this file is the shape, not the balances.

## Accounts and pots, what each is FOR

| Pot | Purpose |
|---|---|
| Starling Joint | The household hub: both salaries land (via personal accts), all bills/mortgages/family spend |
| Starling Personal (Rob) | Rob's salary lands, then moves to joint minus pocket money |
| Monzo Personal (Rob) | Rob's day-to-day personal spending card (overdraft cleared to 1p on 25 Sep 2026) |
| NS&I Premium Bonds | HOUSEHOLD savings (the de facto emergency fund), ~£500/mo in, withdrawals when the month runs short |
| Wealthify | Rob's PERSONAL pot, earmarked for holidays and Christmas (a sinking fund, not investing) |

## Pocket money system

- Rob and Aimee each take **£200/mo pocket money**; the rest of both salaries goes to the joint account.
- Rob saves £100 of his (the £100/mo Wealthify DD) and spends the remainder, historically overspending into the Monzo overdraft.
- Rob's hobby spend (crafting materials, electronics, project parts) comes out of personal money; lots of small amounts. From Sep 2026 rope sales (2 orders in hand) start offsetting it.

## HSBC field mortgage rate switch (10 Dec 2026)

- The smaller of the two HSBC mortgages (£181.54/mo DD, ~£35k balance) is on a separate field loan, due a rate-switch call 10 Dec 2026 at 19:00 (booking ref 4289483, no-advice). HSBC's no-fee options: 2yr 5.13%, 3yr 5.16%, 5yr 5.09%; fee versions (£999) all lose money on a loan this small.
- My recommendation going in: **5yr Fee Saver at 5.09%, fixed to 31 Jan 2032** (no fee) — cheaper than the 2yr and rate forecasts for 2028-29 are too split to bank on the 2yr paying off. Only reason to prefer the 2yr (5.13%, no fee) is wanting the early-repayment-charge window to end sooner (Jan 2029) in case the field gets sold or the loan cleared early.
- **What the field loan actually is (checked in 2021 email, 10 Dec 2026):** an HSBC *further advance on the home mortgage*, secured on the house, not a land mortgage. Deliberate at the time: Rob's 21 Oct 2021 quote requests to both solicitors say "We are looking to purchase by borrowing additional funds on our home mortgage." HSBC paid the money to Rob and Aimee directly (sat in a savings pot), Rob sent £42k to the land solicitor himself on 26 Nov 2021, so no lender charge was ever registered on the field. Land: Swan Meadow, near Holsworthy, bought via woodlands.co.uk (Anton Baskerville), conveyancer Peggy Bouri at Lambert Taylor & Gregory, completed 10 Dec 2021. Consequence: selling the field doesn't require clearing the loan; selling or remortgaging the house does.
- Swan Meadow is just over 2.5 acres (part woodland, part meadow), £42,000 asking = paid (~£16.5k/acre), bought at the 2021 COVID lifestyle-land peak. Value check 10 Dec 2026: local woodlands.co.uk fixed prices still ~£16-18k/acre (Bradaford Wood £49k/3ac, Carminow £145k/8ac), but agent/auction plots near Holsworthy guide at £5-14k/acre (Pyworthy £20k/3.46ac, Bradworthy £40k/4.35ac, West Putford £30k/2.2ac). Read: roughly flat in cash terms at best, down in real terms; realistic resale ~£30-45k depending on route.
- HSBC followed up the same evening (10 Dec) with "Mortgage Application: Send us your documents", so the call did result in an application going forward, but which rate/term Rob actually picked is still not confirmed back to me.

## Revolut restricted (unresolved since 20 Dec 2026)

- Revolut locked Rob's account and sent "please provide more information" (9 Dec), then "Urgent action required" (20 Dec), then a repeat "account restricted" (27 Dec). No sign Rob has opened or actioned any of them (journal 20/27 Dec). Compliance checks that go unanswered tend to escalate, not fade, so this is worth a direct nudge rather than another email-check ping.

## Car repayment to Rob's mum (from Nov 2026)

- Rob's mum (Anne Stokes) fronted the money for the MG4 (YG73 NUO, £14,218, bought 9 Oct 2026). Rob repays her **£300/mo by standing order**, roughly 47 payments (about 4 years) if it's interest-free. The plan is the 1st of the month from the Starling Joint, starting Nov 2026 (per Rob, 24 Oct 2026; the SO itself still needs setting up).
- This is separate from the long-running **£50/mo to Anne** (listed in the committed outgoings). Whether that £50 continues is still open.
- For context, it replaces nothing: the Black Horse finance (£682.79/mo) ended Feb 2026. The car's real cost is set against the drop in petrol spend.

## Categorisation rules the sync applies

- Own-name transfers between visible accounts pair off as `internal`.
- NS&I moves are `internal` BOTH ways (added 25 Sep 2026): deposits go to counterparty 'NS&I', withdrawals return as codes ending 'nspb'. Before this, premium bond withdrawals inflated "Other income".
- Wealthify stays visible as the "Savings & investments" line (one-way, committed).

## The old spreadsheet P&L (design reference, 25 Sep 2026)

Rob shared his pre-Jarvis finance spreadsheet (2023-era numbers, so the figures are dead: Tesla PCP, old salaries). What it shows about the P&L he WANTS, beyond what /finances already does:

- **A budget, not just actuals**: named line items with a fixed expected monthly amount (Mortgage £x, Netflix £y), grouped as House Bills / Insurance / Entertainment / Debts / Subscriptions -> Total Fixed, then Allowances / Expenses / Savings -> Surplus.
- **A "confirmed" tick per line**: is this DD verified as still live at this amount.
- **Explicit allowances as lines**: Rob £200, Aimee £200, Dexter £25, Logan £25.
- **Sinking funds inside savings**: Oil £50, Boiler £100, MOT £75, Appliances £75 (monthly set-asides for lumpy costs).

Possible future feature: budget-vs-actual (expected line amounts vs what the ledger says). The wishlist tab became the /finances wishlist section (shipped 25 Sep 2026, `financeWishlist` table, seeded with his house items).

## Bills Space (Starling joint), what it actually pays

Checked 27 Nov 2026 from the space's own feed. The Bills space pays the DDs and SOs AND a virtual card for subscriptions, so Starling's own "upcoming" estimate undercounts it (it ignores card payments). Monthly need is about **£2,860, top up £2,900** on payday (Octopus DD raised £100 to £300 on 27 Nov 2026 to cover EV charging; before that £2,700 after BoilerJuice was cancelled the same day):

- DD/SO ~£2,639: HSBC mortgages £837.88 + £181.54, council tax £191, Octopus £300 (raised from £100 27 Nov 2026 to cover the EV), SW Water £95.50, Halifax £45.48, Aviva £13.51 + £45.05, DVLA £17.06, EE £30.99 + £31.00, Anne £350 (one SO, £300 car + £50), NS&I £500.
- Virtual card ~£125: Spotify £21.99, Netflix £20.99, Microsoft £16.99 + £6.99, DigitalOcean ~£19, Newshosting ~£13, Nabu Casa £6.50, JetBrains £5.64, Dakboard ~£4.60, Google Cloud/AWS a few £.
- BoilerJuice £40/mo plan CANCELLED by Rob 27 Nov 2026 (heat pump coming, no more oil buys planned). Credit already spent on a 500L top-up ~20 Nov, expected to last to the heat pump install ~April 2027.
- ParentPay DDs vary, £90-220/month in term time.
- Until Nov 2026 the top-up was £2,500, which ran short every month (card declines + small rescue transfers from main).
- Sheilas' Wheels stopped after Sep 2026.
