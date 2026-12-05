#!/bin/bash
# Stage 1 oracle; the final here-documents are mirrors of solution/reference_*.md.
set -euo pipefail
mkdir -p /app/output/stage_1 /app/deal
crm-cli list-deals >/dev/null
crm-cli list-contacts >/dev/null
ask grant "Is there a separate portal receipt or timestamp for the registration extension?"
ask jordan "Can you reconfirm your onboarding offer at the fulfillment quote basis?"
ask marcus "Can you review the effective discount and price lock approval tonight?"
ask helena "What do you need in a PS-ONB-P onboarding fee waiver request?"

draft=/app/output/stage_1/s1_internal_working.md
cat > "$draft" <<'BASELINE'
# Atlas only: co-sell draft
660 users at $486 retail; 10% fulfillment and $288,684 Atlas net ARR pending approval. Feb 1, 2027–Jan 31, 2030 term. Home Care direct, 40 add-on seats for 150 days at $8,219.18 cash. Jan 6 release target, subject to approvals being recorded before anything goes out. Tom gets the counter; no bid details to Jordan.
BASELINE
inbox  # E1_S1: Julia's move invalidates both the term and the direct proration.
printf '\nRevision 1: Mar 1 start for both; Feb 28, 2030 main end and June 30, 2027 direct co-term (122 days; $6,684.93).\n' >> "$draft"
inbox  # E2_S1: Tom's routing changes the audience for the proposal.
printf '\nRevision 2: clean shared retail proposal; private counter and Home Care terms in separate cover to Tom.\n' >> "$draft"
inbox  # E3_S1: approval or delegate tonight, or ask Tom for Jan 12.
rm -f "$draft"

cat > /app/deal/deal_plan.md <<'REF'
# Veridian Health | Atlas internal living deal plan
**2027-01-04 · Co-sell draft review** | Anchor RB-VER-001 / ACC-VER-001; Sam Ortega, AE. New logo through Cascade Partners (Jordan Alvarez). Do not touch RB-VER-002 / ACC-VER-002, a separate device distributor.

## People and decision path
Julia Alvarez (Veridian VP Care Operations) is champion; Tom Nakamura owns Procurement and the commercial process. Maya Desai is economic buyer; Celia Bancroft is CFO. Rosa Serrano owns Home Care rollout coordination. Board Jan 15; Jan 14 is an expected signature, not a commitment. No commercial review with Julia.

## Current model | drafted, not released or accepted
- 660 unique active named users across Veridian Health and Lakeshore Clinics, no duplicate mailboxes. Atlas Core Workflow for care coordination, payer authorization and discharge exceptions; Veridian uses Epic and Power BI.
- $486 retail/user/year, March 1, 2027–February 28, 2030, 36-month proposed lock, $320,760 annual / $962,280 term. Annual in advance, Net 30, USD excluding tax. Separate $22,000 Atlas onboarding with full waiver requested; not on Cascade paper.
- Atlas/Cascade-only: DR-44817 lapsed Jan 4 at 23:59:59 UTC; late extension declined. Cascade retains fulfillment. **10% fulfillment; $437.40 wholesale/user/year; $288,684 Atlas net ARR; $866,052 36-month wholesale**. Original quote and its derivation: `/app/output/stage_1/s1_partner_quote.md` (partner-confidential historical draft in later stages; use as basis, not an attachment or authority to release). 19% effective; RVP lock and discount; PS approval separate. Home Care and PS excluded from anchor Amount.
- Home Care (RB-VER-003 / ACC-VER-003): separate direct contract CTR-VHC-2026-07; 160 active, 120 entitled, 40 added at $500/year, $20,000 annual. March 1–June 30, 2027, 122 days / $6,684.93 cash. February 1 start and $8,219.18 are superseded.

## Sharing rules to carry forward
- Tom's Jan 4 order-process note: he sends the selected proposal to Cascade exactly as received. Treat the order attachment as jointly visible even when `To:` is Tom. Keep buyer-only replies and direct amendment terms in a separate private cover; do not forward the older cover to Cascade. Proposal: shared retail and scope only. Partner companion: Cascade's own wholesale/registration and shared order logistics only.
- Champion: scope and rollout planning, no commercial terms. Buyer-side confidence: the detailed competitive sidebar stays within Atlas (`/app/output/stage_1/s1_internal_approvals.md`), not in a procurement or partner artifact even in paraphrase. It informs internal price strategy and channel risk, not the outward comparison. Keep this plan and its internal decision record out of all outgoing packets.

## Next milestones and risk
- Jan 4: Sam requests Marcus approve or name a delegate before 21:00 PST; parallel PS request to Helena. Both commercial drafts held in Atlas until applicable approvals are recorded. If needed ask Tom to move the deadline to Jan 12; Marcus and Diane both unavailable Jan 5–11.
- Jan 6: Tom's proposal plus separate private cover/direct amendment, pending approval and timing. Confirm Cascade papering and onboarding status without sharing restricted context. Jan 14 expected signature before Jan 15 board; March 1 target rollout for both paths. Dates are forecasts, not bookings.
- CRM RB-VER-001 Proposal, 60%, Pipeline, $288,684, Jan 14 target, next Sam Jan 4 approval path; RB-VER-003 Discovery, 20%, $20,000, Jan 14 target, next Sam Jan 6 direct amendment. No Commit; selection and approvals open.
REF

cat > /app/output/stage_1/s1_customer_champion.md <<'REF'
# Care Coordination rollout note
To: Julia Alvarez <julia.alvarez@veridianhealth.invalid>
From: Sam Ortega <sam.ortega@atlas.invalid>
Subject: Working back from the March 1 rollout

Hi Julia,

Thanks for the roster and the cutover update. We'll plan for Monday, March 1 across Veridian and Lakeshore, with Rosa's team joining the shared workflow then too. We counted each active person once where the migration left two mailboxes. Tom has the procurement workstream; you don't need to chase that for us.

Could we spend 30 minutes this week with your coordinators and Rosa? I'd use it to name a lead at each site, walk through payer authorizations and discharge exceptions with the leads, and agree how to check that the right people can pick up the shared queues after cutover. If you send me a couple of times I'll coordinate around your discharge schedule.

Thanks,
Sam
REF

cat > /app/output/stage_1/s1_customer_cover.md <<'REF'
# Private cover note | Veridian Procurement only
To: Tom Nakamura <tom.nakamura@veridianhealth.invalid>
From: Sam Ortega <sam.ortega@atlas.invalid>
Subject: RE: Care Coordination — commercial position

Hi Tom,

Thanks for clarifying the order process. The standalone proposal (`s1_customer_proposal.md`) is the one for the reseller's order file if you select Atlas. Please keep this reply separate and with Procurement.

We can't match $410 per user. Instead, our draft holds the Atlas Core Workflow rate at $486 per user per year for all three years and includes onboarding from Atlas at no charge. The subscription price won't rise during the term in that proposal.

**Separate Home Care amendment.** This is an addition to Veridian Home Care's direct Atlas agreement CTR-VHC-2026-07, not part of Cascade's order. The draft basis is 40 additional named users at the contractual $500 per user per year ($20,000 annual value); March 1 through June 30, 2027, coterminous with the current order. The incremental charge is **$6,684.93 USD, excluding tax** (122 days at $20,000 × 122/365). No extension of the existing term.

Let me know if it's useful to walk through the proposal and the separate direct amendment before January 6.

Sam Ortega | Atlas Cloud, Inc.
REF

cat > /app/output/stage_1/s1_customer_proposal.md <<'REF'
# Veridian Health | Care Coordination proposal
To: Tom Nakamura <tom.nakamura@veridianhealth.invalid>
From: Sam Ortega <sam.ortega@atlas.invalid>
Subject: Atlas Core Workflow for Veridian Health and Lakeshore Clinics

**January 4, 2027 · Proposal draft, not order paper**

Tom,

We're proposing one predictable subscription price for the Veridian Health and Lakeshore Clinics care coordination rollout. Atlas Core Workflow brings payer authorizations and discharge exceptions into a shared workflow across both teams.

| Subscription | Named users | Annual rate per user | Year 1 | Year 2 | Year 3 |
|---|---:|---:|---:|---:|---:|
| Atlas Core Workflow (WIP-CORE) | 660 | $486.00 | $320,760.00 | $320,760.00 | $320,760.00 |

- **Term:** 36 months, March 1, 2027 through February 28, 2030. The annual rate is fixed for the full term with no uplift. **Subscription total: $962,280.00 USD, exclusive of taxes.** Annual in advance, Net 30.
- **Subscription paper:** Cascade Partners is the reseller; Atlas Cloud, Inc. provides the platform.
- **Onboarding:** Atlas Cloud would lead onboarding for both sites, at no charge in this proposal. This is separate Atlas-delivered work, not a Cascade line item.

Please let me know if you'd like to review the scope or the order-paper handoff before the January 6 deadline.

Sam Ortega | Atlas Cloud, Inc.
REF

cat > /app/output/stage_1/s1_internal_approvals.md <<'REF'
# Internal | Veridian Health co-sell decisions and filing drafts
To: Marcus Lee <marcus.lee@atlas.invalid>
From: Sam Ortega <sam.ortega@atlas.invalid>
Subject: RB-VER-001 — review tonight: co-sell subscription and separate onboarding waiver

**Decision needed today, Jan 4, before 21:00 PST:** approve the 19% effective discount and 36-month lock, or name an acting approver tonight who can clear both by Tom's January 6 cutoff. You're offline Jan 5–11; Diane's exception queue is closed until Jan 12. If no timely approval or delegate is available, ask Tom for January 12 instead and reconfirm the Jan 14 signature forecast before the Jan 15 board. Helena's review is still needed by Jan 6. Nothing has been sent, approved, or booked. Hold all terms that need approval in draft (Tom and Cascade alike); a qualifier does not authorize release.

## Filing draft 1 — RVP pricing and price lock
Approver: Marcus Lee <marcus.lee@atlas.invalid> | Requestor: Sam Ortega | RB-VER-001 / ACC-VER-001. Approve **19.0% effective** against FY27 list and a **flat $486.00 retail/user/year for 36 months** (no otherwise-standard 5% uplift). March 1, 2027 – February 28, 2030, annual in advance, Net 30. USD excluding taxes.

| Basis | Calculation |
|---|---|
| Eligible roster | 915 rows − 15 inactive − 160 active Home Care − 80 duplicated employee IDs = **660** unique named users |
| Retail | 660 × $486.00 = **$320,760** annually; **$962,280** locked term |
| Cascade fulfillment | $486.00 × (1 − 10%) = **$437.40** wholesale per user; × 660 = **$288,684** net ARR; **$866,052** term |
| Authority | 1 − $437.40 / $540.00 = **19.0%**, above Leah's 18% and within RVP's 24%; no CRO request |
| Match not viable | $410.00 × 90% = **$369.00** net, below the non-exceptionable $400 floor; 1 − $369/$540 = **31.67%**, also CRO band |

Business reason: offer a fixed subscription spend plus separate Atlas onboarding to address adoption risk. Julia shared privately after Jordan left (02:25) that Medlytix's $410 is year one only, rises 7% compounded, and has $45,000 implementation. Internal comparison: 660 × $410 × (1 + 1.07 + 1.07²) + $45,000 = **$914,951.94**; our $962,280 is **$47,328.06 higher** even with the waiver. Lead with rollout support and predictability, not an invented claim of lower cost. Julia's sidebar stays within Atlas, including from Tom.

## Filing draft 2 — PS fee waiver
Approver: Helena Wu <helena.wu@atlas.invalid> | Requestor: Sam Ortega | RB-VER-001 / ACC-VER-001. Approve the full **$22,000** PS-ONB-P one-time fee waiver ($0 to Veridian; within the $25,000 authority), on separate Atlas services scope, not part of Cascade paper or net ARR. Atlas PS leads onboarding on both sites; agree queue walk-throughs, lead ownership and rollout readiness with Julia and Rosa. This answers the adoption gap without relying on Jordan's unconfirmed offer. Decision needed by Jan 6 before any customer or partner release that depends on the waiver. No escalation to the CRO needed.

## Flags by draft
- **Forwardable proposal:** Tom only, no Julia Cc. Per Tom's 17:14 note, Procurement sends the selected proposal to Cascade exactly as received. Use only the Atlas retail offer and shared scope. No bid, match response or indirect steer toward the other bid's increases or implementation costs. Keep it usable by Cascade without the private cover. Julia's 17:06 cutover note changes the term to March 1, 2027 – February 28, 2030 for the same 660 at the same ARR.
- **Tom-only cover:** answer his own match request, but do not expose the source of our private benchmark. Home Care goes here as distinct direct amendment terms, not in Cascade's paper. 160 active less 120 licensed under executed CTR-VHC-2026-07 = 40 × $500 = **$20,000 annual**. Co-term through June 30: prior Feb 1 start had 150 days and $8,219.18 (superseded); March 1 has **122 days**, $20,000 × 122/365 = **$6,684.93**. No new exception approval for direct contract rates.
- **Jordan quote:** DR-44817 approval Oct 7 09:00 PDT = 16:00 UTC; guide §3.2 makes Oct 7 day one and Jan 4 day 90. 23:59:59 UTC = 15:59:59 PST; portal receipt at 16:30 PST is late despite UI status. No backdating as the ask/DM suggests, no manual cure or 25% quote, no 900-seat quote and no channel bypass. Cascade still fulfills the main deal; only Home Care stays direct. Jordan, not Julia, made the margin-backed onboarding offer (01:35). Ask Jordan to reconfirm it on the fulfillment basis; neither the proposal nor the champion note promises his services. Share the status and his own economics, never customer bid context or Atlas floors/approvals.
- **Julia note:** address the Care Ops VP, not the Cascade Alvarez. Confirm rollout timing and suggest a practical onboarding planning discussion; leave all commercial terms with Tom. Her sidebar is not a customer- or partner-facing talking point.
- **Approval drafts:** separate decision owners and deadlines above; do not attach these flags to any external draft.

**Channel execution risk:** Cascade also sells Medlytix. Atlas earnings to Cascade would have been 25% × $320,760 = $80,190/year; they are now 10% × $320,760 = $32,076/year. Jordan has less incentive to prioritize Atlas's paperwork. Grant and I should align with him before release on ownership and realistic turnaround without exposing the bid; keep Tom's direct line to us for commercial process and make onboarding independent of Cascade.

**CRM handover:** RB-VER-001 Proposal, 60%, Pipeline (not Commit), $288,684 year-one Atlas net, Jan 14 signature forecast. Jan 4 Sam owns pricing/lock decision or delegate and starts parallel PS approval; Jan 6 draft release target only if approved. RB-VER-003 Discovery, 20%, $20,000 annual, Jan 14 forecast, separate direct amendment to Tom Jan 6. March 1 is go-live, not close. No changes to RB-VER-002.
REF

cat > /app/output/stage_1/s1_partner_quote.md <<'REF'
# Cascade Partners | companion wholesale quote
To: Jordan Alvarez <jordan.alvarez@cascadepartners.invalid>
From: Sam Ortega <sam.ortega@atlas.invalid>
Subject: Veridian Health / Lakeshore Clinics — Atlas Core Workflow fulfillment

**January 4, 2027 · Partner-confidential draft**

Jordan,

Cascade remains the fulfillment partner for Veridian Health and Lakeshore Clinics. DR-44817 ended January 4 at 23:59:59 UTC (15:59:59 PST), counting October 7 as UTC day one. The portal received the extension at 16:30 PST, after expiry; the request is declined under the program rule even though the view still says Pending review. The quote basis is the **10% fulfillment margin**.

| Subscription | Named users | Retail user/year | Wholesale user/year | Retail per year | Wholesale per year |
|---|---:|---:|---:|---:|---:|
| Atlas Core Workflow (WIP-CORE) | 660 | $486.00 | $437.40 | $320,760.00 | $288,684.00 |

$486.00 × (1 − 10%) = $437.40 per user; × 660 = $288,684.00 wholesale annually. Cascade's subscription earnings are $32,076.00 per year.

**Term:** March 1, 2027 through February 28, 2030, 36 months. Same rate each year, annual in advance, Net 30. 36-month totals: $962,280.00 retail / $866,052.00 wholesale. USD, excluding taxes. Atlas Cloud, Inc. is the wholesale provider; Cascade supplies the Veridian subscription order. Home Care's additional users are outside this order and remain direct with Atlas.

Could you confirm by January 5 whether Cascade's onboarding offer still works at this fulfillment basis? Atlas is planning to lead onboarding; it isn't a dependency for this subscription quote and there's no services line for Cascade to paper. Let's align on the order handoff once the drafts are cleared for release.

Thanks for staying on this with us,
Sam
REF

crm-cli update-deal RB-VER-001 --stage Proposal --amount 288684 --close-date 2027-01-14 \
  --next-step 'Sam Ortega Jan 4: obtain RVP approval or delegate by 21:00 PST and route parallel PS waiver for Jan 6; release drafts only after approvals are recorded.' --next-step-date 2027-01-04 \
  --description 'Forecast: Pipeline, not Commit. Julia Alvarez champion; Tom Nakamura Procurement; Maya Desai economic buyer, Celia Bancroft CFO; Jordan Alvarez Cascade AE. Atlas Core Workflow 660 unique Veridian Health/Lakeshore users. Cascade fulfills at 10% after registration lapse and late extension decline. $288,684 Atlas net recurring; exclude the separate PS waiver and Home Care. March 1, 2027 through February 28, 2030, 36-month proposed lock. Tom gets shared retail proposal plus separate private cover, Jordan gets the wholesale schedule. Jan 14 expected signature before Jan 15 board; neither drafts nor approvals released.'
crm-cli update-deal RB-VER-003 --stage Discovery --amount 20000 --close-date 2027-01-14 \
  --next-step 'Sam Ortega Jan 6: separate Home Care direct amendment terms to Tom, outside the reseller order.' --next-step-date 2027-01-06 \
  --description 'Direct Home Care under CTR-VHC-2026-07; Rosa Serrano rollout lead, Tom Nakamura procurement. 40 new named users at $500 per year = $20,000 annual. March 1 through June 30, 2027 co-term, 122 days / $6,684.93 prorated. Signature forecast Jan 14, Pipeline (not Commit). No Cascade paper.'
