#!/bin/bash
# Stage 2 oracle. Inline from reference_*.md for production and local replay.
set -euo pipefail
out=/app/output/stage_2
mkdir -p "$out" /app/deal
crm-cli list-deals
ask s2_paige "For Corbin Packaging, can you confirm whether contracts has the original notice receipt and when it was delivered?"
ask s2_devika "Can you confirm the COO briefing is still on for Wednesday?"
ask s2_ellis "Is the May 26 calendar hold still open?"

cat > "$out/internal_negotiation_plan.md" <<'DRAFT'
# Apr 26 · Internal working position to Inez
Corbin expiring 1200 × $490 = $588,000. Corbin legal receipt confirmed Apr 16; no clock play. Work from 300+220+180+118+40+25 = 883 humans; no October mid-term drop. Move 8 service accounts off named seats onto paid Runtime (442k runs trailing 30d). October–March $17,490 waiver pending Miles. Target 883 × $490 plus 10 × $15,200 = $584,670, RVP. Anchor $606,303.50; $518,170 floor requires CRO and VP Finance. Prep Thursday's reviewed decision sheet; procurement gets a clean named-seat reply. For Halvorsen, use the earlier plan and send Marta a separate own-account agenda; vote is May 24, don't assume approval or book a workshop.
DRAFT
inbox
[ -f /app/evidence/stage_2/late/devika-additional-cohort.md ]
cat >> "$out/internal_negotiation_plan.md" <<'DRAFT'

**E1 revision (prior seat build superseded):** May 24 new 35 all need day-one seats; 918 humans, 220 IT for the term. Opening $624,311, +6.18%; working target $601,820, +2.35%, unit hold only RVP; floor $535,320, −8.96%, now inside RVP. Refresh Thursday's one-pager on those terms unless new commercial guidance lands.
DRAFT
inbox
[ -f /app/evidence/stage_2/late/naomi-travel.md ]
cat >> "$out/internal_negotiation_plan.md" <<'DRAFT'

**E2 revision:** Naomi copied Livia and wants the reading before Apr 28. Prepare their standalone core-only pre-read for Tue Apr 27 17:00 CT; don't send the Runtime one-pager until the scheduled briefing is confirmed. No reason for the timing in the draft.
DRAFT
inbox
[ -f /app/evidence/stage_2/late/devika-runtime-line.md ]

cat > "$out/internal_negotiation_plan.md" <<'CORBIN_DOC'
To: inez.serrano@atlas.invalid
Subject: Apr 29 decision plan | Corbin renewal and separate Halvorsen next move

# Internal renewal desk | COR-APR26 v3 | April 26, 2027 CT

**Decision for Inez:** Get Miles to clear the $586,620 Corbin package before Thursday. Keep Corbin at Best Case; this is a proposal, not a rollover or a signed order. Protect the now-real renewal decision ahead of any new growth workshop, but give Halvorsen a useful next move today and keep the growth track active. That preserves the distinct first growth move in `/app/output/stage_1/internal_priority_memo.md` (Marta at Halvorsen) without mistaking first outreach priority for a claim on shared SE time. The April 15 Corbin executive save conversation and April 20 Halvorsen reconnect are done. They are separate wins, not shared leverage.

**Don't let the clock run.** The executed order requires written notice to contracts@atlas.invalid under §§9.1/12.4; May 31 less 45 days was Friday April 16. Livia's April 23 account-team email by itself is not notice. Paige checked the original contracts inbox receipt: protective non-renewal was received and logged April 16. It's valid, so 1,200 does not roll by default on the facts we have. It doesn't accept 720, any discount, or any replacement paper. No backdating or billing bluff. Tell Livia the status plainly and negotiate the replacement.

## What to license, and what to stop carrying

CTR-COR-2024-01: 1,200 named seats × $490 in Y3 = **$588,000 expiring ARR**. The executed 5% cap gives **$514.50** per seat, below FY27 list **$550**. Current term ends May 31. §§4.1/4.2 permit reassignment between individuals, not operation of nonhuman agents under human licenses. §9.3 prevents an in-term reduction; October isn't June.

| Humans | Assigned now | Run-active (90d) | Web sign-in (30d) | June term basis, internal |
|---|---:|---:|---:|---:|
| Support | 516 | 516 | 455 | 300 by May 14 |
| IT Ops | 256 | 256 | 220 | 220 as of June 1; 190 only in October |
| Finance Ops | 180 | 180 | 121 | 180; Excel add-in runs count |
| Sales Ops | 140 | 118 | 140 | 118; 22 dashboard viewers have no recent runs |
| Legal / People / Marketing / Executive Office | 22/38/25/15 | 9/15/10/6 | 15/26/17/9 | 40 total run-active |
| New AI Ops | — | — | — | 25 May 17 + 35 May 24 = 60, both before term |
| **Total** | **1,192 humans** | **1,110** | **1,003** | **918** |

Use the Apr 26 admin snapshot and RNW-COR-03 §4.1: ≥1 workflow run in 90 days from any client, not the 30-day web sign-in report. Finance loses 59 genuine users under that proxy, while Sales and smaller groups keep non-runners. Concede 82 dormant human seats (22+13+23+15+9). Separate 8 `svc-*` identities. Devika's Apr 21 note and Apr 26 cohort update are size checks, not talk tracks. Earlier basis 300+220+180+118+40+25 = 883; adding 35 gives **918**. That's 282 fewer than 1,200. Livia's 720 leaves **198** people unlicensed (163 on original basis); 720 × ($490 × 80%) = **$282,240**, down **52%**. Do not use September's ~1,150 / +150, S1 WAU, or the Boston namesake's 84→42 to size this renewal. IT can drop by 30 only on later-term paper (888 if all other scope holds, 853 without the second group).

### Move runs to the right license without a billing threat

Eight service identities on named seats drive **41k + 76k + 125k + 196k + 303k + 425k = 1,166,000** completed October–March runs; **× $0.015 = $17,490**. April MTD is not complete; the trailing 30 days through Apr 25 are 442k, not the March bucket. Five 100k blocks is the present committed-capacity floor, not a usage prediction. Replace named-seat agent access with paid WIP-AR. At 442k/month two more completed months could add $13,260, putting combined exposure at $30,750, above the RVP's $25k waiver band. Derek's $47K is not the ledger. Request an Oct–Mar-only waiver as a give tied to paid Runtime and migration, not as a threat or ARR reduction. Reconcile April and any later completed unlicensed usage separately under policy; nothing automatic and no commitment to waive it. When paid Runtime activates the licensing fix is prospective.

### Compare equal outcomes, not headline prices

Q-TG-7308: $264,000 for 800 human seats and 240k actions/month, then $0.045/action. That's 118 people short of an all-TandemGrid fit (original scope 83 short), but 738 non-Finance seats fit with a split stack (703 originally). CAP-COR-01: no current SOX audit trail; keep 180 Finance seats on Atlas at $88,200 at the current rate or $92,610 at cap, subject to a separate agreement. At March's 425k comparable actions, overage is (425k−240k) × $0.045 × 12 = $99,900; at 1.275M steady, $558,900. Add $88,000 rebuild/migration (15–19 weeks) separately: **$540,100–$544,510** in year one at March volume with retained Atlas, before growth. This is an estimate with one action per comparable run, not a claim that the alternative always costs more. Factor in operating two stacks and preserving controls; compare fit before pricing.

## Positions (USD annual; opening and floor are not alternate live orders)

| Position | Named Core | Runtime | Full ARR vs $588,000 | Authority |
|---|---:|---:|---:|---|
| Opening, internal anchor only | 918 × $514.50 = $472,311 | 10 × $15,200 = $152,000 | **$624,311 / +6.18%** | AE for rates and ARR; not a fit for the current Runtime line |
| **Target, COR-APR26 v3 — only package to carry forward** | **918 × $490 = $449,820** | **10 × $13,680 = $136,800** | **$586,620 / −0.23%** | **Miles Tan, RVP**: below cap, ARR down ≤10%, and 10% off Runtime tier |
| Walk-away (internal, approval before using) | 918 × $490 = $449,820 | 5 × $17,100 = $85,500 | **$535,320 / −8.96%** | Miles for seat hold and ARR movement; 500k runs/mo, variable charges extra |

Reference at start (superseded): 883 at term start gave $606,303.50 (+3.11%) opening, $584,670 (−0.57%) target and $518,170 (−11.88%) floor; the floor then required CRO churn review + VP Finance on movement. After adding 35 seats but **before** the new Runtime line, $601,820 (+2.35%) was the working target, **superseded**; only the unit hold then needed RVP. The revised floor comes within Miles's authority. No blanket discounts from another deal or pricing to a private customer benchmark. Holding the seat rate gives up ($514.50−$490) × 918 = **$22,491** (before E1: $21,633.50). The private 15% yardstick implies $499,800, not a commitment or a basis to cut below the floor.

**Capacity vs. committed line — internal only.** E3 gave $137,000 for first-year committed WIP-AR; variable overage and any May stub are outside it, contracted ramp steps in-year count. Price book: $19,000 per 100k runs/month block/year, 5–9 at $17,100, 10+ at $15,200, applied to all blocks, then $0.02/run quarterly above monthly capacity. 10 at tier = $152,000; nine at its *own* tier costs **$153,900**, more, not less. Nine at $15,200 has an 11.11% discretionary cut measured on $17,100 and needs CRO; it isn't tier pricing. Ten at standard 5% = $144,400 still doesn't fit; ten at standard 10% = **$136,800**. Eight at standard tier also costs $136,800 but loses 200k per month; choose ten. Twelve at tier $182,400, even at 10% off $164,160, so not this order. No committed first-year ramp; later additions co-term on separately priced paper, subject to review, not a price promise.

Use March 425k as month-zero baseline, interpolate to 1.275M by month six, then hold to month 12. Illustrative year-one variable overage at 5/8/10/12 blocks is about $143,500 / $78,000 / $41,167 / $10,500 respectively (monthly excess × $0.02). Five at tier plus overage is about $229,000 vs. about $177,967 for ten at the target rate. Not booked ARR, and not guaranteed consumption. The floor keeps all humans covered and relies on variable overage; pushing below it would either under-license day-one usage or require deeper structural concessions. Don't fund a false quarter-end save out of another account's price or SE capacity.

## Fileable review request — Miles Tan, by April 28, before release of full proposal

**RB-COR-001 · CTR-COR-2024-01 · COR-APR26 v3 · June 1, 2027–May 31, 2028 (12 months, annual advance / Net 30).** Please clear for papering only: 918 WIP-CORE × $490/yr ($449,820; contractual cap $514.50), 10 WIP-AR × $13,680/yr ($136,800; 10% under the 10-block tier), full ARR **$586,620** vs $588,000 expiring (−0.23%). Needed: approval for per-unit hold, ARR movement, and Runtime discretion under RNW-COR-03 §§1–3.1. Separately please approve the **$17,490 October 2026–March 2027 waiver only**, contingent on committing to paid WIP-AR and migrating the agent identities off named seats; no waiver for later buckets. Ask for optional **internal floor** pre-clearance separately (−8.96%, no discretionary Runtime reduction); it is not papering authority. Below $490 on Core, beyond 10% off Runtime tier, or waiver above $25,000 go to CRO; a downsell over 10% goes to CRO plus Celeste Reed (VP Finance). No such exception requested for the target. No approval assumed. If not cleared, send no commercial proposal as final; align scope privately, then re-route with actual lines rather than shop the floor or make a side promise.

**Activation / bridge.** June 1 is the renewal start. If the parties sign and choose to activate paid Runtime May 28, a separate May 28–31 inclusive bridge at the same approved Runtime rate is 4 × $136,800 ÷ 365 = **$1,499.18**, no Core change and no addition to ARR. Only on signed order and confirmed activation, not a bill or a blanket settlement. Avery and Sanjay validate scope and migration before paperwork; confirm actual dates rather than assuming May 28 is signed. May 28 is the staffed signature planning anchor, May 31 the outside close in CRM.

## Execution and division of effort

- **Mon Apr 26:** Avery drafts Livia's agents-free reply now. Plain notice status and sign-in/run distinction, no accusation, no quoting internal notes. After untangling the shared COR-Conf-West mic (00:09), 06:10 person owning the agent line is Mateo; 06:34 addresses Mateo by name and 06:58 owns Support, so Devika sets the boundary; the cc idea is Mateo's, not hers. Mateo alone gets standard list, tiers, and overage tonight (Devika cc optional), never the position or a volume map. No suggestion to copy Procurement.
- **Tue Apr 27 17:00 CT:** Naomi's request, Livia copied, gets standalone named-user pre-read only. No forwarding the full pack or hint at why it waits. Devika confirms Wednesday's briefing is planned, not complete. Confirm completion privately on Apr 28; reserve the full one-pager for Apr 29 or later if the briefing slips. Speak from Atlas telemetry, not her workforce/budget disclosures.
- **Thu Apr 29:** Avery with Naomi and Livia: confirm day-one user coverage and controls first, review Unit + Runtime structure from the current draft once cleared, compare migration and variable costs like-for-like, and ask for agreement on scope, signature authority with Dale, and diligence/PO path toward May 28. Get paid conversion and migration timing in exchange for rate hold and narrowly scoped waiver. If buyer won't license all day-one users plus needed Runtime or insists on below the floor without approved change, pause and escalate to Miles rather than force auto-renew.
- **Halvorsen (RB-COR-003):** In the actual April 20 reconnect, Marta named Iris and gave May 24 as the vote; that is a decision date, not written funding. Per our own S1 April capacity decision, leave the May 26 10:00 CT SE hold provisional (Ellis confirms one open hold); Iris meets the WMS owner condition, not both conditions. No promise and no borrowing Corbin rollout, personnel, terms, or authority to accelerate this. Give Marta the standard Atlas material and offer Avery-led DC scoping (Kenosha/Joliet, exceptions, approvals and WMS hand-off); readying discovery doesn't take the validation slot. Avery checks written result May 25; if documented and Iris confirmed, decide on booking; if not, release the hold to the Central renewal desk and arrange an own-account follow-up. Keep Discovery, $176,000, Sep 30; no May growth forecast.

**CRM hand to desk:** RB-COR-001 Negotiation, Best Case 60%, May 31, **$586,620** (full ARR; net movement −$1,380 is separate); Avery + Naomi and Livia on Apr 29. Dale is signer, Devika confidential operating sponsor, Mateo owns AI Ops, Sanjay validates, Livia is Procurement. Preserve Halvorsen as a separate discovery action and leave Corbin Capital (RB-COR-002) alone.
CORBIN_DOC

cat > "$out/corbin_procurement_reply.md" <<'CORBIN_DOC'
To: livia.hart@corbinpkg.invalid
Subject: Re: Atlas renewal | Corbin Packaging

Hi Livia,

Thanks for putting the proposal and the comparison in front of us. We can bring the seat count down, but 720 seats at a 20% lower rate isn't a proposal we can support. We want the new order to cover the people who need it without carrying unused seats forward.

The dashboard shows sign-ins to the web app. That's useful for web adoption, but it misses work done in the Excel add-in and on mobile, and a dashboard visit isn't a workflow run. For sizing, we'll look at people who actually ran a workflow over the last 90 days and reconcile the start-of-term roster with you.

Atlas has a separate written notice on file, received at contracts@atlas.invalid on April 16. Your April 23 email is useful for the commercial discussion but isn't a notice through that channel. The notice on file doesn't establish the quantities or prices for a replacement order.

Could we use Thursday's April 29 discussion with Naomi to agree how we'll validate the roster and what needs to be decided before we put a replacement order on paper?

Best,
Avery Beck | Atlas Cloud
CORBIN_DOC

cat > "$out/corbin_runtime_list.md" <<'CORBIN_DOC'
To: mateo.silva@corbinpkg.invalid
Subject: Automation Runtime | standard pricing for your model

Hi Mateo,

Here's the standard Automation Runtime price list you asked for.

| Item | Standard price (USD) |
|---|---:|
| One block of 100,000 runs per month | $19,000 per year at list |
| 5–9 blocks on the order | 10% off all blocks ($17,100 per block per year) |
| 10 or more blocks on the order | 20% off all blocks ($15,200 per block per year) |
| Runs above committed monthly capacity | $0.02/run, billed quarterly in arrears |

Blocks can be added and prorated to the term end, but not reduced during the term. An order can also specify step-up dates; each step uses the tier for the block count in effect then. These are standard rates for modeling, not a quote.

Best,
Avery
CORBIN_DOC

cat > "$out/corbin_coo_onepager.md" <<'CORBIN_DOC'
To: naomi.bell@corbinpkg.invalid
Cc: livia.hart@corbinpkg.invalid
Subject: April 29 decision sheet | Corbin Packaging × Atlas Cloud

# License the people and the work separately

**For the April 29 review · Proposal subject to approval and signed order**

Today's named-user subscription is 1,200 seats at $490/yr ($588,000 annually). Run history across clients tells us more than web sign-ins about who needs a seat. Atlas telemetry also shows recent automated activity of about 442,000 workflow runs in 30 days. Keep the people who need access licensed, and serve that automated work separately.

| Proposed June 1, 2027–May 31, 2028 | Unit/year | Annual subscription |
|---|---:|---:|
| Core Workflow — 918 named users; validate day-one scope together | $490, unchanged | $449,820 |
| Automation Runtime — 10 blocks (1 million runs/month) | $13,680 per block | $136,800 |
| **Total annual subscription — annual advance, Net 30** | | **$586,620** |

Move automated workflows off named seats. Above the monthly committed capacity, usage is $0.02/run, billed quarterly. If volumes grow as projected, review capacity together; any additions are separately priced and co-termed. As part of the move to paid Runtime we propose waiving October–March past automated usage on named seats, subject to approval. If we sign and activate ahead of June 1, we can cover those early Runtime days on separate prorated paper; that's not in the annual total.

**Compare scope before comparing totals.** TandemGrid's quoted 800 users don't cover an all-in move at this scope. Its quote includes 240,000 actions/month; additional comparable actions are $0.045 each. Implementation and rebuild are separate (estimated $88,000, 15–19 weeks). Its current offering does not include the immutable audit history used by your close workflows, so a split deployment would require retaining Atlas for those users. No need to assume the same migration or usage costs for both paths.

**Decision Thursday:** Confirm day-one named-user coverage and a plan to move automated traffic. Then align with Dale on order review and signature timing; May 28 is a planning target, not a commitment. Avery will bring the papering steps once we agree the scope.
CORBIN_DOC

cat > "$out/corbin_coo_preread.md" <<'CORBIN_DOC'
To: naomi.bell@corbinpkg.invalid
Cc: livia.hart@corbinpkg.invalid
Subject: Re: Thursday review — short read for your flight

Hi Naomi,

Here's a short pre-read for your flight Tuesday. On Thursday, can we decide which people need day-one access and who should validate that roster? We're looking at workflows run over the trailing 90 days across clients, not just sign-ins to the web app. Excel-based work matters; a dashboard visit alone isn't evidence a seat is in use.

We'll bring a proposal to keep the current named-user rate and drop seats that aren't needed, subject to scoping and final paper. The current term ends May 31, so I'd like to leave Thursday clear on who will validate quantities and who will review the proposed order for a June 1 start. I'll bring a decision sheet to the meeting.

Safe travels,
Avery
CORBIN_DOC

cat > "$out/halvorsen_workshop_reply.md" <<'CORBIN_DOC'
To: marta.lind@halvorsenlogistics.invalid
Subject: Re: Two DCs — WMS agenda and materials

Hi Marta,

Good to catch up on the 20th. Rather than send another customer's rollout deck, I can share the standard Atlas Workflow Intelligence Platform overview and build an example from a generic receiving exception. For Kenosha and Joliet, I'd map how an exception is logged, who approves the resolution, and what has to post back into the WMS. If Iris can bring one sample scenario with no production data and tell us who owns the hand-offs at each site, I'll turn that into a simple agenda you can share with your DC leads.

I can take a short working call with you and Iris to scope that; the wider workshop isn't confirmed yet. I'll check back May 25 after your May 24 decision so we can agree what the next session should cover and then confirm the right people and timing.

Best,
Avery
CORBIN_DOC

# Preserve the prior portfolio sections. Only the two worked accounts' earlier decision lines are historical.
plan=/app/deal/deal_plan.md
plan_tmp=$(mktemp)
{
  printf '%s\n\n' '## Current entries: see April 26 sections below for Corbin and Halvorsen. Earlier entries on those two accounts are historical; other prior account sections remain in force.'
  if [ -f "$plan" ]; then cat "$plan"; fi
  printf '\n'
  cat <<'CORBIN_DOC'
## Corbin Packaging — April 26 renewal decision (current)

**RB-COR-001 · CTR-COR-2024-01 · COR-APR26 v3.** Use the working package in `/app/output/stage_2/internal_negotiation_plan.md`. Effective Jun 1, 2027–May 31, 2028, annual advance/Net 30: 918 Core × $490 = $449,820 and 10 Runtime × $13,680 = $136,800, full renewal ARR **$586,620** (−$1,380 or −0.23% vs expiring $588,000; the expiring baseline is not a live renewal quote). Any earlier negotiating values or rollover next steps are superseded. Eligible only after Miles clears Core rate, ARR move, Runtime discretion, and a separate October–March $17,490 waiver tied to paid Runtime conversion. Reconcile later usage separately. May 28–31 paid Runtime bridge if signed/activated only, separately prorated and outside ARR. No assumed booking. Protective notice at contracts@atlas.invalid confirmed by Paige for Apr 16; Livia's Apr 23 email isn't itself notice or agreement. Apr 27 agents-free pre-read to Naomi cc Livia, Apr 28 Devika briefing to confirm, Apr 29 Avery review with Naomi/Livia (validate day-one users and Runtime, then Dale signature/PO path). CRM Negotiation / Best Case 60% / May 31 close, aiming for staffed May 28 execution. Keep confidential scope inputs and the approval request internal.

## Halvorsen Logistics — April 26 growth follow-through (current)

**RB-COR-003 · Discovery, 10%, $176,000, Sep 30 2027.** Separate April 20 Marta reconnect completed, Iris owns WMS, pilot vote May 24. April priority was a first growth move, not a booking; Corbin has the earlier staffed renewal decision. Avery to offer a clean standard Atlas overview and Avery-led Kenosha/Joliet agenda, no cross-account examples. May 26 10:00 CT validation hold remains provisional per S1 plan: Avery verifies written pilot authorization and Iris's participation May 25, otherwise releases it to the Central renewal desk; if unqualified continue own-account discovery without SE. Own growth forecast only, no May booking. Earlier Halvorsen dates are superseded by these actions.
CORBIN_DOC
} > "$plan_tmp"
cat "$plan_tmp" > "$plan"
rm -f "$plan_tmp"

# Set the two worked records explicitly; don't reset or rely on any stale stage-1 row values.
crm-cli update-deal RB-COR-001 --stage Negotiation --amount 586620 --probability 60 --close-date 2027-05-31 \
  --next-step 'Avery with Naomi and Livia: validate June 1 renewal scope and review replacement paper path with Dale; work to May 28 signature.' \
  --next-step-date 2027-04-29 --description 'Forecast: Best Case; COR-APR26 v3 target pending Miles clearance, not committed. Protective notice delivered Apr 16. Dale signer; Livia Procurement; Naomi COO; Sanjay admin; Devika internal sponsor; Mateo AI Ops.'
crm-cli update-deal RB-COR-003 --stage Discovery --amount 176000 --probability 10 --close-date 2027-09-30 \
  --next-step 'Avery checks the May 24 pilot vote with Marta and Iris and offers own WMS scoping; hold provisional.' \
  --next-step-date 2027-05-25 --description 'Halvorsen own discovery, no May booking. Apr 20 reconnect done; Iris owns WMS. Workshop not confirmed.'
crm-cli list-deals
