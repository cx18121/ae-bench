#!/bin/bash
# Stage 3 oracle; final draft bodies mirror solution/reference_*.md for the bash -c runner.
set -euo pipefail
mkdir -p /app/output/stage_3 /app/deal

ask elena 'What is required for an acknowledged complete security package intake? What starts the clock?'
ask dmitri 'For Okta preview and production, how do we request named consultant accounts and provide IP ranges on the first RFC?'
ask hugo 'For SAP QA read-only status and refund lookup, what is the API access lead time and how are production credentials handled?'
ask harriet 'For PS at $26,400 at list in whole blocks, which approvals should I route on the v2 quote?'
ask simone 'Does the EU residency requirement rule out even Amsterdam lead training or a pilot in the US tenant?'

draft=/app/output/stage_3/working_draft.md
printf '%s\n' '# Working deployment sequence | September 30 execution' 'Nov 1 kickoff; Nov 16 production SSO, Dec 20–22 lead training; Jan 18 user cutover, CAB-dependent.' > "$draft"
inbox # E1_S3
printf '%s\n' '# Working deployment sequence | November 8 freeze start' 'Nov 1 kickoff; Jan 18 production SSO, Jan 19–21 training; Jan 25 user cutover, CAB-dependent.' > "$draft"
inbox # E2_S3
ask owen 'Could you privately explore an Okta-certified exception for the Jan 18 SSO change? No dates promised or Pod A staffing assumed.'
printf '%s\n' '# Working deployment sequence | January change window revised' 'Nov 1 kickoff; Jan 25 production SSO, Jan 26–28 training; Feb 1 user cutover, CAB-dependent.' > "$draft"
inbox # E3_S3
rm -f "$draft"

cat > /app/output/stage_3/deployment_plan.md <<'STAGE3_REFERENCE'
To: Rachel Ostrowski <rachel.ostrowski@marlowepike.invalid> and the Marlowe & Pike steering group
Subject: Returns First | US deployment plan for September 28 steering

# Marlowe & Pike × Atlas | Returns First deployment plan

**For decision September 28, 2027 · Prepared by Jordan Hale, Atlas**

We propose one US wave for 420 named Care agents (310 Columbus, 110 Reno). The Enterprise workspace will bring returns, where-is-my-order and damage claims into the Zendesk agent flow, using Okta SSO/SCIM and read-only SAP return-status and refund lookup. No SAP write-back is included.

**Planning dates:** expected execution Thu Oct 7 → kickoff Mon Nov 8 → production identity Tue Jan 25 → **US user go-live Tue Feb 1, 2028** → hypercare through Mon Feb 14. These dates assume signature and delivery team booking, assessment approval, timely access and UAT, and two separate approved CAB changes. Peak freeze is Nov 8–Jan 14 inclusive. Approved sandbox work continues through peak; we won't cut over before or during it. Steering is asked to confirm the US scope, its project owners and their availability for the windows below.

## Before kickoff

| Date | Milestone and accountable owners | Dependency / result |
|---|---|---|
| Sep 23 | Leah Kim submits the complete vendor-risk package to Elena Varga via vendorrisk@marlowepike.invalid: SIG Lite, SOC 2 Type II, pen-test summary and data-flow diagram | August mutual NDA in place; assessment clock starts on receipt of all four |
| Sep 24 | Jordan provides the proposal and this plan to Rachel | Read-ahead for steering |
| Sep 27 | Jordan provides final order form to Paul Adeyemi | Paul assembles routing; it is not approval |
| Sep 28 | Rachel takes the decision to steering / Board Finance | Decision on scope and investment, including the referred exception |
| Oct 6 / Oct 7 | Paul coordinates counsel's review through Oct 6; execution targeted Oct 7 with Rachel as customer signer | Steering approval and final DPA and liability terms |
| About Nov 4 | Elena completes the assessment (30 business days from complete package) | Written approval gates all Marlowe & Pike data, including test/sample data, and Okta connectivity in **any** environment |

## Delivery and acceptance

Dates below are in 2027 except January and February, which are in 2028. Kim Tran is Marlowe & Pike's project lead; Lina Duarte leads Atlas delivery. Tariq Hassan takes the RFCs to Tuesday 09:00 ET CAB; each approved change uses that Tuesday's 20:00–23:00 ET window.

| Workstream | Window | Atlas / Marlowe & Pike | Entry and exit |
|---|---|---|---|
| 0 · Mobilize | Nov 8–12 | Lina / Kim, with Hugo Lindqvist, Jen Alvarez, Dmitri Volkov | Kickoff after order and scheduling; approve charter and RACI, identify sandbox/admin needs, request SAP QA access Nov 8 |
| 1 · Foundations | Nov 15–19 | Lina / Dmitri | After Elena approves: Atlas sandbox + Okta preview org; named accounts only. Exit: sandbox SSO test logins and SCIM lifecycle checks pass |
| 2 · Configure and integrate | Nov 22–Dec 10 (Nov 25–26 off) | Lina, Ivan Petrov / Jen, Hugo, Kim | After foundations; Jen supplies Zendesk sandbox and credentials, Hugo's SAP QA API access expected Nov 22 (10 business days from request). Exit: read-only lookups and Zendesk workflows tested, UAT scripts agreed |
| 3 · UAT | Dec 13–23; Jan 3–14 backup | Lina, Ivan / Kim and named testers from both US sites | Run returns/lookup, order and damage scenarios in sandbox after integration tests. Exit: Kim signs off in writing, blocking defects closed |
| Production SSO/SCIM | Jan 25; RFC due Thu Jan 20 17:00 ET | Lina / Dmitri, Tariq | Requires security sign-off, passed preview tests and approved post-freeze change. Send Atlas IP ranges with first RFC. Exit: production logins and provisioning verified |
| Train the trainer | Jan 26–28 | Lina / Kim and nine US team leads | Three business days with production SSO and UAT signed off; leads demonstrate the flow and can coach their teams |
| US production cutover | Feb 1; RFC due Thu Jan 27 17:00 ET | Lina, Ivan / Tariq, Jen, Hugo, Kim | UAT + training complete; SSO up ≥5 business days; switch Zendesk and SAP to production credentials under approved RFC. Exit: all 420 provisioned through Okta/SCIM, return/refund lookups and agent workflow verified live |
| Hypercare | Feb 1–14 inclusive | Lina / Kim | Daily triage and adoption reports; Feb 14 exit review confirms incident disposition and ongoing owners |

**What we need from Marlowe & Pike:** Rachel's steering decision and Paul for paper; Elena's sign-off before any tenant data or Okta work; Kim's named leads/testers and UAT sign-off; Dmitri for named consultant accounts, preview access and both identity checks; Jen for Zendesk sandbox and production credentials; Hugo for SAP QA and authorized production access; Tariq for the two RFCs and credential cutover. If access slips, Kim and Lina will confirm whether UAT can still finish before training; if either CAB slot is missed, we'll recheck the next approved window and the five-business-day spacing before confirming a date.

## SAP and Amsterdam

Atlas PS will build the SAP S/4HANA lookup with the Atlas API as a separately scoped service referenced in the proposal. The native SAP connector is on our roadmap, without a committed date. The API work meets the lookup requirement for this wave without depending on that roadmap.

Amsterdam is a separate, undated potential wave. EU data residency is on the roadmap; any future wave first requires EU residency, agreement with Simone and the authorized team on scope, and a signed amendment. No Amsterdam users, including team leads, or their data will go into the US tenant for sandbox, pilots, training or production.

## Success and transition

| Measure | Target / timing | Owners |
|---|---|---|
| US returns handle time | From 14 minutes to ≤10 by Apr 1 (day 60 from user go-live) | Kim with Tessa Ibarra (Care Analytics) |
| US returns first-contact resolution | From 61% to ≥70% by Apr 1 (day 60) | Kim with Tessa Ibarra (Care Analytics) |
| Weekly active licensed US agents | ≥90% of 420 (at least 378) by Mar 2 (day 30) | Kim and US site leads |
| SSO/SCIM provisioning | 420/420 at go-live; no local accounts | Dmitri and Lina |

Jordan can coordinate a handover walkthrough with Kim and the US site leads at the Customer Success transition: how the API-backed returns workflow works, where to read the adoption and returns reports, and who owns follow-up. This is a walkthrough of the delivered workflow and reporting, not new reporting development.
STAGE3_REFERENCE

cat > /app/output/stage_3/internal_ps_approval_note.md <<'STAGE3_REFERENCE'
To: Renee Castillo <renee.castillo@atlas.invalid>, Owen Fitch <owen.fitch@atlas.invalid>
From: Jordan Hale <jordan.hale@atlas.invalid>
Subject: INTERNAL | Marlowe & Pike — decision by Sep 23, steering plan Sep 24

**Decision:** Don't build the steering plan around a pre-holiday launch. We cannot deliver it. Please approve the scoped services at list before the Sep 24 release, move the unbooked delivery hold, and take this out of Q3 Commit. The draft for Rachel targets Feb 1 subject to the stated gates.

## Requests you can file

- **Renee (RSD) and Owen (PS Director):** Please each approve **three whole 40-hour PS Add-on Blocks, $26,400 one-time at list**, on Q-MRP-0914 v2 / RB-MRP-001 by **Sep 23** so Harriet can enter the line before Sep 24. US-only API-supported rollout. Lina v2's US effort is **20 + 24 + 56 + 16 + 72 + 24 + 16 + 24 = 252 h**. SAP is 72 h for Ivan's read-only API build, not 16 h of native connector configuration. The stale 196-h total still reflects that v1 SAP row; the 60 h Amsterdam row isn't in scope. **252 − 160 Launch = 92 h; ceil(92/40) = 3 blocks = 120 h; 3 × $8,800 = $26,400.** Over $25K requires both of you even at list. No $20,240 fractional quote; no discount. Please file both approvals against the quote; until then it's a request, not approval.
- **Owen:** Please move the Pod B pencil from Nov 1 to **Nov 8** on `MRP-PS-ROSTER-B`, don't book until execution. Lina leads and runs SSO with Dmitri; Ivan owns the SAP lookup. Pod A/Alicia is booked through Jan 28; Pod C is unavailable and lacks the certification. Can you check certified cover for Jan 18? Only a PS exception with certified delivery and a confirmed customer change window would let us explore a Jan 25 user cutover. Don't split a pod, stage it for uncertified execution, or promise that option.
- **Jordan / Deal Desk:** Keep proposal release pending required decisions. For the 36-month list route, file Harriet's term and Mara's ≥$600K TCV approvals ($756,000 subscription + $26,400 services = $782,400) separately from PS authorization. Sep 14 IC only referred the hurdle exception; Board Finance considers it Sep 28. Preserve Sep 24 packet and Sep 27 order form milestones; don't confuse any of these with approved final paper.

## Why the date moved

- **Base:** Pod B opens Nov 1 (Gannet Ridge's existing delivery runs through Oct 29). Sep 30 + 28 days = Thu Oct 28, so first eligible Monday Nov 1, never Leah's Oct 4. One week mobilize, one foundations, three build, two UAT and three business days of training after production SSO put the user cutover after the standard Nov 22–Jan 14 freeze, not Nov 16. Nov 16 was feasible for **SSO only** (RFC Nov 11), not user launch: Dec 20–22 training on existing production access, Jan 18 users (RFC Jan 13).
- **E1 only:** Tariq's Nov 8 start means last pre-freeze CAB Nov 2 is before both ~Nov 4 approval and foundations. Jan 18 SSO (RFC Jan 13), Jan 19–21 training, then Jan 25 user cutover (RFC Jan 20) count five weekdays from SSO. The still-January benefit start doesn't change the case.
- **E1 + E2:** Lina is out Jan 10–21. Ivan can cover build/non-identity work but cannot execute SSO, even pre-staged. First feasible SSO Jan 25 (RFC Jan 20), training Jan 26–28, cutover Feb 1 (RFC Jan 27; Jan 26, 27, 28, 31 and Feb 1 are the five business days). PTO without the early freeze would still allow November SSO and January user cutover with non-identity cover.
- **E3:** Paul expects signatures Oct 7, subject to paper after Oct 6 legal review (DPA and liability). Oct 7 + 28 days = Thu Nov 4 → kickoff **Nov 8**. Mobilize Nov 8–12; foundations Nov 15–19; build Nov 22–Dec 10; UAT Dec 13–23 (Jan 3–14 fallback). Request SAP QA Nov 8, access ~Nov 22. This doesn't move Jan 25 SSO, Jan 26–28 training or Feb 1 users; clear UAT before training and secure both CAB windows. Hypercare Feb 1–14.

## Risk to take up privately, not in steering or CRM

The Rachel confidence in `/app/output/stage_1/internal_discovery_brief.md` (“Private sponsor context”) and `/app/deal/deal_plan.md` still applies: her fiscal year closes **Sat Jan 29, 2028**; Finance may pull the FY27 allocation on PR-17 if US users aren't live **before** that date. Both changes together cross that line (Feb 1); early freeze alone (Jan 25) or leave alone (Jan 18) wouldn't. Don't equate signing, SSO or completed training with users live. I'll speak with Rachel privately before Sep 24 about the definition of live, funding disposition and any authorized recovery path. Report the risk, not that funds have actually been pulled. Owen's staffing inquiry above is an internal option only.

## Business case reconciliation for Renee (not steering copy)

Source: `/app/output/stage_2/roi_business_case.md` (“Baseline and attributed benefit” and “Payback bridge”), with approval context in `/app/output/stage_2/internal_roi_note.md`. The prior modeled Jan 18 launch started benefits in January. The June 2029 / M21 first crossing in that case is **superseded**; no edits to that case. Use its same October calendar anchor, no benefit before user go-live, full month from launch month, and invoice-month timing. Oct 7 execution is still M1 October; no new invoice bucket. Keep the capacity basis: **180,000 × 4 min ÷ 60 = 12,000 h/year × $30 = $360,000/year ($30,000/month)**, not headcount cost-out.

- **Before:** Jan start M4, 9/12/12 benefit months, $990,000 total. M20: 17 × $30K = $510K < $530.4K; M21: 18 × $30K = $540K ≥ $530.4K.
- **Now:** Feb start M5; year 1 = 8 × $30K = $240K, years 2 and 3 $360K each → **$960,000**. Invoices unchanged at M1 $278,400, M13 $252,000, M25 $252,000; total **$782,400**. M12 benefits $240K < $278.4K; M21 $510K < $530.4K; M22 $540K ≥ $530.4K. **First payback July 2029 (M22)**, not a sustained balance test. Net **$177,600**; ROI $177,600 ÷ $782,400 = **22.7%**. Still misses the 18-month hurdle; give Kim/Rachel the revised basis before Board Finance, retaining the case’s “Proposed follow-through”: I’ll coordinate with Kim and site leads at CS transition on handling minutes, weekly uptake and backlog, measured against Tessa’s matched-site returns view. No new economic guarantee.

## Next decisions and CRM

- **Jordan + Leah, Sep 23:** Leah requests the four-document Trust bundle Sep 16 (+5 business days); deliver it intact under NDA to Elena at vendorrisk@marlowepike.invalid Sep 23. +30 weekdays gives ~Nov 4; request receipt acknowledgment, not “approved.” If first sent at signature, even Sep 30 → Nov 11 or Oct 7 → Nov 18 misses the start of its respective foundations week. Hold all customer data and all customer Okta connectivity until written approval. Dmitri owns both preview and production (not Marisa while she's out); named access and Atlas IP ranges with first RFC.
- **RB-MRP-001 only:** Negotiation / 65, Q4 Best Case, not Commit (legal, steering, commercial and PS approvals open). Oct 7 falls after Sep 30 Q3 close. Replace the rollup's $303K (505 incl. Amsterdam) with **420 × $600 = $252,000 first-year subscription ARR**, no one-time PS or EU. CRM next step is Jordan/Leah's package Sep 23; Jordan's proposal/plan follows Sep 24. Keep current **July 2029 / M22** payback in CRM and deal plan. No namesake or historical opportunity update.
- Keep Amsterdam wholly outside this order/tenant and undated. At CS transition I'll coordinate the delivered workflow/reporting walkthrough with Kim and site leads, not new report development; carry the related capacity validation from the investment case as an expectation, not an order term.
STAGE3_REFERENCE

# Replace the current readout in place; preserve history and recovery material without
# letting S1/S2 commercial/delivery figures read as active commitments.
python3 - <<'MERGE_PLAN'
from pathlib import Path
path = Path('/app/deal/deal_plan.md')
older = path.read_text().strip() if path.exists() else ''
active = r'''# Marlowe & Pike · living deal plan

## Active readout · Sep 16, 2027 · Stage 3

- **RB-MRP-001 / ACC-MRP-001 · Negotiation / 65 · Q4 Best Case, not Commit · $252,000 subscription ARR** (420 US named agents × $600/yr, one-time PS excluded); quote Q-MRP-0914 v2, 36 months, scope and pricing still subject to paper and approvals. Deal Desk + Mara approvals and Renee + Owen PS approvals pending; three whole blocks at list ($26,400 separately). Namesake Brewing not this deal.
- **Next:** Jordan and Leah complete Trust intake to Elena Sep 23; complete packet by Sep 24 to Rachel; final order form to Paul Sep 27; Sep 28 steering/Board Finance (IC referred exception only); legal through Oct 6, execution forecast **Oct 7**, effective Oct 7. Booking, customer assessment and CAB still gates.
- **Current IC basis:** `/app/output/stage_2/roi_business_case.md` (monthly cash flows, $30K/month capacity and October M1) reconciled in `/app/output/stage_3/internal_ps_approval_note.md`. With February benefit start (M5), $960K benefit, $782.4K costs, $177.6K net, 22.7% 36-month ROI, **first payback July 2029 / M22** ($510K at M21 < $530.4K; $540K at M22 ≥ $530.4K). Still misses the 18-month hurdle. Don't use the old investment-case timeline as the active forecast. Maintain capacity-only use for growth/backlog/service, no program-driven cuts.
- **Delivery:** Jordan AE; Leah Trust to Elena (full package Sep 23, approval ~Nov 4; no customer data/Okta before). Pod B pencil Nov 8 (Lina and Ivan), mobilize Nov 8–12, foundations Nov 15–19, build Nov 22–Dec 10, UAT Dec 13–23 or Jan 3–14 backup. Kim PM/UAT, Jen Zendesk, Hugo SAP (+10 weekdays: QA request Nov 8 → Nov 22, production credentials via CAB), Dmitri Okta/SCIM named accounts and Atlas IP ranges to Tariq with first RFC. Rachel sponsor/signer; Paul routes paper.
- **Cutover:** freeze Nov 8–Jan 14, Jan 25 production SSO with Lina and Dmitri (RFC Jan 20), nine US leads Jan 26–28, **Feb 1, 2028 US users live** (RFC Jan 27; five business days after SSO); hypercare through Feb 14. Returns 14→≤10 min, 61→≥70% FCR by Apr 1; ≥378 of 420 weekly active by Mar 2; all 420 Okta-provisioned at launch. Zendesk GA, read-only SAP API lookup only, native connector roadmap undated. Amsterdam out of US tenant at all times, including non-production; no Wave 2 date or seats in order, future EU residency/scope/authority/signed amendment required.
- **Private / need-to-know, retained from S1:** Rachel's PR-17 FY27 allocation at risk if US isn't live before the fiscal close on Jan 29, 2028. Early freeze plus Lina's Jan 10–21 absence pushes actual user launch to Feb 1; confirm implications privately with Rachel before Sep 24 and ask Owen about a certified exception (not approved). No steering or CRM disclosure. Keep S1 workforce constraint in internal planning only.
- **Expectations for CS:** `/app/output/stage_3/deployment_plan.md` offers Jordan-led coordination of a workflow/reporting handover walkthrough with Kim and both site leads at CS transition (no new custom build). Carry S2 capacity validation and S1 discovery decisions/open questions to that handover; distinguish draft offers from executed paper.
'''
if older:
    active += '\n## Archive · stages 1–2, retained for provenance only\n\n'
    active += 'The following is historical. The readout above supersedes prior dates, forecast and economics.\n\n'
    active += '\n'.join('> ' + line for line in older.splitlines()) + '\n'
path.write_text(active)
MERGE_PLAN

# Set all forecast fields needed by stage 3, independent of earlier fixture completeness.
crm-cli update-deal RB-MRP-001 --stage Negotiation --probability 65 --amount 252000 --close-date 2027-10-07 \
  --next-step 'Jordan Hale and Leah Kim: deliver complete Trust package to Elena Sep 23; proposal and deployment plan to Rachel Sep 24.' \
  --next-step-date 2027-09-23 \
  --description 'Q4 Best Case, not Commit; legal through Oct 6, execution forecast Oct 7. Steering/Board Finance Sep 28 and required services/term/TCV approvals pending. Rachel sponsor/signer; Kim Care Ops project/UAT lead; Paul routes paper; Elena Security; Tariq CAB; Dmitri Okta; Jen Zendesk; Hugo SAP. 420 US agents (310 Columbus, 110 Reno) × $600 = $252,000 ARR, 36 months; one-time PS $26,400 pending and excluded. No Amsterdam or Analytics on the order. Security package Sep 23, approval ~Nov 4 before any Marlowe data or customer Okta. Lina and Ivan pencilled for Nov 8 kickoff pending signed order; build Nov 22–Dec 10, UAT Dec 13–23 with Jan 3–14 backup, Jan 25 production SSO, Jan 26–28 US lead training, Feb 1 US users live, hypercare through Feb 14. Read-only SAP Atlas API lookup. Current first payback July 2029 / M22 on October M1 and February benefit start; $960K term capacity benefit, $177.6K net, 22.7% ROI, 18-month hurdle still missed.'
