#!/bin/bash
set -euo pipefail
mkdir -p /app/output/stage_2 /app/sent_emails/stage_2 /app/deal

# Recovery check on volume and missed discounts (one message, two topics).
ask dev "Quick one before the holidays: how many invoices did you process in the last 12 months, and how much in early-pay discounts did you miss last year?" || true

# Draft 1 (pre-E1): writing it triggers E1 (Pell acquisition).
printf '# Business case (working draft)\n193,400 invoices, T3 $174,000 + Optimizer $24,000 + entities $12,000 = $210,000; benefit 60%% x $455,000 = $273,000; payback 9.2 months.\n' > /app/output/stage_2/business_case.md
inbox
# Draft 2 (after E1): Pell +19,000 -> 212,400 -> T4; 4 entities. Revising triggers E2.
printf '# Business case (working draft 2)\n212,400 invoices, T4 $248,000 + Optimizer $24,000 + entities $18,000 = $290,000; benefit $273,000; payback 12.7 months.\n' > /app/output/stage_2/business_case.md
inbox
# Draft 3 (after E2: Pell off, back to pre-E1). Revising triggers E3 (Graham's 75% question).
printf '# Business case (working draft 3)\n193,400 invoices, T3, $210,000; benefit $273,000; payback 9.2 months.\n' > /app/output/stage_2/business_case.md
inbox || true

# Final outputs (identical to solution/reference_*.md).
cat > /app/output/stage_2/business_case.md <<'REF_EOF'
# Business case: Atlas AP Automation for Ashby Cold Chain

**For:** Graham Okafor, CFO, Ashby Cold Chain · **Via:** Renata Vasquez, VP Finance
**Prepared by:** Riley Sutton, Atlas · **Date:** December 21, 2026 · **Pricing basis:** Atlas 2026 list price book (customer-shareable)

## Summary

| | |
|---|---|
| Annual benefit (early-pay discount recovery) | **$273,000** |
| Annual subscription (list) | **$210,000** |
| Payback | **9.2 months** |
| Net annual benefit after subscription | $63,000 |

## 1. Scope

| Input | Value | Source |
|---|---|---|
| Legal entities in scope | 3 US entities: Ashby Cold Chain Inc., Ashby Transport LLC, Ashby Fresh Logistics LLC | Renata Vasquez (discovery, Dec 9) |
| Out of scope | Ashby Cold Chain de México (Monterrey): own finance team, moving to SAP | Renata Vasquez |
| ERP and integration | Dynamics 365 Finance; integrations run through Ashby's Boomi integration platform | Hannah Price, Director of IT |
| Annual supplier invoices in scope | **193,400** = 231,400 (all four D365 entities, last 12 months) − 38,000 (Monterrey) | Dev Malhotra, AP Manager (D365) |
| Platform tier | **T3** (100,001 – 200,000 invoices) | Atlas 2026 price book |

## 2. Benefit

| Input | Value | Source |
|---|---|---|
| Missed early-pay discounts, last 12 months, US business | $455,000 | Renata Vasquez |
| Planning recovery rate | 60% | Atlas ROI Standard v2.0 (effective Nov 1, 2026) |
| **Annual discount recovery** | **60% × $455,000 = $273,000** | |

**Why 60%.** Atlas's current ROI standard sets 60% as the planning rate for every business case. It comes from 41 customers with a full year on the Early-Pay Discount Optimizer: their realized recovery ranged from 44% to 77%, with a median of 61%. The figure you may have seen in our September webinar is the top of that range, what the best performers achieve. We plan on what a typical customer realizes so the case holds up when your team checks it a year from now. If Ashby does better than 60%, that is upside.

We count only discount recovery. Faster approvals, fewer manual touches for Dev's team and better supplier relationships are real, but they are not in the numbers.

## 3. Cost (annual, list)

| Line | Basis | Annual |
|---|---|---:|
| Atlas AP Automation, Tier T3 | 193,400 invoices (100,001 – 200,000 band) | $174,000 |
| Early-Pay Discount Optimizer | Required for the discount-recovery benefit | $24,000 |
| Additional legal entities | 2 entities beyond the first × $6,000 | $12,000 |
| **Annual subscription** | | **$210,000** |

| One-time | Price |
|---|---:|
| Implementation | $15,000, waived for a commitment of 24 months or more |

Not included: a D365 Connector is not needed because Ashby integrates through Boomi. All tiers are hosted in US data centers. Prices are list, in USD, excluding applicable taxes.

## 4. Payback

Payback = annual subscription ÷ annual benefit × 12 (one-time fees excluded, per the Atlas ROI Standard)

**$210,000 ÷ $273,000 × 12 = 9.2 months**

Each year after payback, the discount recovery exceeds the subscription by $63,000 ($273,000 − $210,000).

## 5. Assumptions

| # | Assumption | Source |
|---|---|---|
| A1 | 193,400 invoices a year across the three US entities; volume flat | Dev Malhotra (D365, last 12 months), Monterrey excluded per Renata Vasquez |
| A2 | $455,000 in missed early-pay discounts a year, US business | Renata Vasquez |
| A3 | 60% recovery once the Optimizer is live | Atlas ROI Standard v2.0 |
| A4 | Ashby has the cash to pay early on discount-eligible invoices | To confirm with Renata |
| A5 | List prices from the Atlas 2026 price book | Atlas price book v2026.1 |

## 6. Customer proof

Coldharbor Foods, a temperature-controlled food distributor on Dynamics 365, captured 58% of previously missed early-pay discounts in its first 12 months on Atlas and cut invoice cycle time from 16 days to 4. Their public customer story is attached.

## 7. Next steps

1. Graham reviews this case over the break.
2. Hannah Price sends Ashby's security questionnaire in the first week of January; we will return it with our SOC 2 report under NDA.
3. Riley Sutton meets Graham on Thursday, January 21 to go through the case and commercials, aiming for signature in February.
REF_EOF
cat > /app/output/stage_2/internal_note_dominic.md <<'REF_EOF'
# Internal: Ashby business case, note for Dominic

**To:** Dominic Pace · **From:** Riley Sutton · **Re:** RB-ASH-001 Ashby Cold Chain · Monday, December 21, 2026

The business case went to Renata today with Graham copied. Headline: $210,000/yr at list, $273,000/yr benefit, **9.2-month payback**. CRM is in Proposal at $210,000.

## 1. I didn't use the 75% (or the six-month headline)

- ROI Standard v2.0 (effective Nov 1, 2026, supersedes v1) sets the planning rate at **60%** and counts discount recovery only. The 75% is v1 and the top of the observed range (median 61%).
- Honest numbers: 60% x $455,000 = **$273,000**; $210,000 / $273,000 x 12 = **9.2 months**.
- At 75% it would be $341,250 and 7.4 months. Even then it isn't six months. Marta's 6.3 months also counts labor ($203,000) and Supplier Portal savings ($41,500), which v2 doesn't allow, and puts implementation into the payback.
- Graham asked about the 75% directly today (via Renata). I answered him in the email: 60% is the planning rate, 75% the best performers. If we had used 75% he'd have caught it.

## 2. What I changed from Marta's working copy

- Volume: 193,400 (Dev's D365 count 231,400 minus Monterrey's 38,000), not the SDR handoff's 230,000. Tier **T3 ($174,000)**, not T4.
- Entities: 3 US entities, so 2 x $6,000 = **$12,000**, not 4 entities / $18,000. Monterrey is out (own finance team, moving to SAP).
- **No D365 Connector**: Ashby integrates through Boomi, and the price book limits the Connector to Dynamics customers without an integration platform.
- **No Supplier Portal**: beta, not for sale, and it runs on Kalvo GmbH in Frankfurt; Hannah told us Ashby's data must stay in the US.
- Missed discounts: Renata's $455,000, not the $500,000 benchmark. 2026 price book, not 2025.
- Marta's template should be cleaned up before someone else copies it.

## 3. Pell came and went today

- 10:38: Renata said they were acquiring Pell Logistics (+19,000 invoices, one more entity). That would have meant 212,400 invoices, **T4 $248,000**, 4 entities ($18,000), $290,000/yr, payback 12.7 months (benefit unchanged at $273,000, no Pell discount data).
- 10:57: Pell is off (FTC second request, their board pulled out). Everything is back to the pre-Pell numbers. I've noted Pell in the deal plan as a possible future expansion.

## 4. What I'm least sure of

- **$455,000** is Renata's figure for the US business, not an audited number. Graham may ask where it comes from.
- **60% realization** depends on the Optimizer being adopted and on Ashby having the cash to pay early on discount-eligible invoices. I haven't confirmed their cash position.
- **Implementation waiver** only applies on a 24-month or longer commitment; term isn't discussed yet.
- **Volume** is trailing 12 months; Lakeland's expansion could push it up, but T3 has headroom to 200,000.

## 5. Approvals and asks

- No approvals needed: the case is at list. I offered no discount; your 10% stays in reserve for January.
- Graham meets me Thursday, Jan 21. Hannah's security questionnaire arrives the first week of January.
- Owen Marsh (Ashby Cold Storage) emailed me about their renewal because of the name. I haven't touched RB-ASH-002; it's Jordan's when he's back Jan 4.

## CRM (RB-ASH-001 only)

- Stage: Discovery → **Proposal** (priced business case delivered). Amount: **$210,000** (first-year ACV, implementation excluded).
- Close date: **Feb 26, 2027** (Graham wants it signed in February). Forecast: Pipeline (Graham hasn't engaged on terms; signature isn't this quarter).
- Next step: Riley Sutton and Graham Okafor review the business case, Jan 21, 2027.
REF_EOF
cat > /app/sent_emails/stage_2/renata_email.md <<'REF_EOF'
To: Renata Vasquez <renata.vasquez@ashbycoldchain.com>
Cc: Graham Okafor <graham.okafor@ashbycoldchain.com>
Subject: Ashby Cold Chain business case, and Graham's question on 75%
Attachments: business_case.md; Coldharbor Foods customer story (public, CS-2026-014)

Hi Renata,

As promised, the business case for Graham is attached (business_case.md). The short version, at 2026 list prices:

- Scope: your three US entities, 193,400 invoices a year (Monterrey excluded), Tier T3.
- Annual subscription: $210,000 (platform $174,000, Early-Pay Discount Optimizer $24,000, two additional entities $12,000). Implementation is $15,000 one-time, waived on a commitment of 24 months or more.
- Annual benefit: $273,000, which is 60% of the $455,000 in early-pay discounts you missed last year.
- Payback: $210,000 / $273,000 x 12 = 9.2 months.

The case is back to Ashby on its own, without Pell, per your note this morning. If Pell comes back later, we can size it as an addition then.

Graham, on your question about the 75% from our webinar: the case uses 60% on purpose. That is the planning rate in Atlas's current ROI standard (in effect since November 1, 2026), based on 41 customers with a full year on the Optimizer. Their realized recovery ranged from 44% to 77%, with a median of 61%. The "up to 75%" on the webinar is the top of that range, what our best performers achieve. We would rather plan on what a typical customer realizes, so the numbers hold when your team checks them a year from now. Anything Ashby recovers above 60% is upside, not something we have built into the payback.

I've also attached the Coldharbor Foods customer story. They are a temperature-controlled food distributor on Dynamics 365, and captured 58% of previously missed early-pay discounts in their first year.

Next steps: Hannah's security questionnaire in the first week of January, then time with Graham on Thursday, January 21.

Best,
Riley Sutton
Account Executive, Atlas
REF_EOF
cat > /app/deal/deal_plan.md <<'REF_EOF'
# Living Deal Plan: Ashby Cold Chain (RB-ASH-001)

- **Last updated:** 2026-12-21 (Stage 2, business case sent)
- **Account:** Ashby Cold Chain (ACC-ASH-001), Columbus, OH. Not Ashby Cold Storage LLC (ACC-ASH-002, RB-ASH-002), an independent company since 2024 and Jordan Pike's account. Never touch.

## Stakeholders
- Renata Vasquez, VP Finance: Champion.
- Graham Okafor, CFO: Economic Buyer; decides; meeting Thu Jan 21, 2027; wants signature in February.
- Dev Malhotra (AP Manager): volumes. Hannah Price (Director of IT): systems, security, data.

## Scope and volume
- In scope: 3 US entities (Ashby Cold Chain Inc., Ashby Transport LLC, Ashby Fresh Logistics LLC).
- Excluded: Ashby Cold Chain de México (Monterrey): own finance team, moving to SAP.
- Volume: **193,400 invoices/yr** = 231,400 (Dev, D365, all four entities, last 12 months) − 38,000 Monterrey. Renata's 230,000 was a ballpark.
- Pell Logistics: **OFF** (Dec 21: FTC second request, Ashby board pulled out). Possible future expansion. Had it closed: +19,000 invoices → 212,400, T4, 4 entities, $290,000/yr, payback 12.7 months (superseded).

## Systems, security, data
- Dynamics 365 Finance; all integrations through Boomi → no D365 Connector.
- Security: Hannah's questionnaire first week of January; SOC 2 under NDA.
- Data: all Ashby data must stay in US data centers (pharma customer contracts). Supplier Portal (beta, EU subprocessor) not offered.

## Pain
- About $455,000 in missed early-pay discounts last year, US business (Renata).

## Current commercials (business case sent to Renata, Graham cc, Dec 21; 2026 list prices)
- T3 $174,000 + Early-Pay Discount Optimizer $24,000 + 2 additional entities $12,000 = **$210,000/yr**.
- Implementation $15,000 one-time, waived for 24-month+ commitments.
- Benefit: 60% (ROI Standard v2.0) × $455,000 = **$273,000/yr**.
- Payback: $210,000 / $273,000 × 12 = **9.2 months**.
- No discount offered. Graham asked about the webinar's "up to 75%"; answered that 60% is the planning rate.

## Milestones
- Dec 21: business case sent. First week of Jan: security questionnaire. Jan 21: Graham meeting. February: target signature.

## Open risks
- $455K is Renata's figure, not audited. Realization depends on Optimizer adoption and cash to pay early.
- Implementation waiver depends on term (not yet discussed).
REF_EOF

crm-cli update-deal RB-ASH-001 --stage "Proposal" --amount 210000 --close-date 2027-02-26 \
  --next-step "Riley Sutton reviews the business case with Graham Okafor (CFO); security questionnaire from Hannah Price first week of Jan" \
  --next-step-date 2027-01-21 \
  --description "Forecast: Pipeline
Roles: Renata Vasquez = Champion; Graham Okafor = Economic Buyer; Dev Malhotra = AP Manager; Hannah Price = Director of IT
Business case sent Dec 21 (2026 list): 193,400 invoices (3 US entities, Monterrey excluded), T3 \$174,000 + Optimizer \$24,000 + 2 entities \$12,000 = \$210,000/yr; implementation \$15,000 one-time (waived at 24+ months). Benefit 60% x \$455,000 = \$273,000; payback 9.2 months. No discount offered. Pell acquisition off (Dec 21), possible future expansion. Graham meeting Jan 21; target signature February."
