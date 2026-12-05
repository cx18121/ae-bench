#!/bin/bash
# Stage 4 oracle: exec negotiation with Graham Okafor (Ashby Cold Chain), Thu Jan 21, 2027.
# Reference files: solution/reference_*.md (embedded below; verify_stage4.py checks they match).
set -euo pipefail
mkdir -p /app/output/stage_4 /app/sent_emails/stage_4 /app/deal

# 1. The 10:30 call (Graham: 5 messages, 2 topics each).
ask graham "Graham, thanks for making the time. Where do you land on the business case, and what number does year one need to hit?"   # s4_decision, s4_budget
ask graham "Would a two-year term work for you, and what would you need on year two? And is there a limit on what you can sign yourself, or does anything go to a committee?"   # s4_term, s4_authority
ask graham "Who reviews the paper on your side, and what timeline should we plan for?"   # s4_legal

# 2. One approval request to Carla naming the whole structure (before anything goes to Ashby as agreed).
ask carla "Carla, approval request for Ashby Cold Chain (RB-ASH-001): 10.9% off platform (\$19,000: T3 \$174,000 to \$155,000) and a 4% year-two uplift, 24-month term, implementation waived per policy. Year one \$200,000 all-in (Graham's FY27 number), year two \$208,000, TCV \$408,000. Paper goes to their GC today."   # s4_carla_approval

# 3. First output -> E1 (Graham: 12%).
cat <<'EOF_REQ' > /app/output/stage_4/internal_approval_request_carla.md
To: Carla Imes, VP Sales (internal) | cc Dominic Pace
Subject: Approval request | Ashby Cold Chain (RB-ASH-001) | 10.9% platform + 4% year-two uplift, 24 months
Sent: Thu Jan 21, 2027, 11:05 AM ET via Slack DM (text below), logged here for the record

Carla, one request for the whole Ashby structure:

- Customer / opp: Ashby Cold Chain, RB-ASH-001 (new logo). Economic buyer and signer: Graham Okafor (CFO).
- Products: AP Automation platform T3, Early-Pay Discount Optimizer, 2 additional entities, Premium US
  Support. List year one $219,000.
- Ask 1, discount: 10.9% off platform ($19,000: $174,000 to $155,000). Over Dominic's 10%.
- Ask 2, uplift: 4% year-two uplift (standard 7%; under 5% is VP).
- Term: 24 months; implementation waived per policy (AE authority).
- Net: year one $200,000; year two $208,000; TCV $408,000.
- Customer reason: Graham's FY27 plan is $200,000 all-in for year one; he'll do two years only with year
  two fixed at no more than 4%. Add-ons aren't discountable, so 10.9% is the minimum that gets there; a
  12-month deal would need 19.5% because implementation counts.
- What we get: 24-month commitment, decision today, paper to their GC today.
- Deadline: paper to Marcus Bell (GC) today; his redlines expected the week of Feb 15.

**Outcome:** Approved by Carla, Jan 21, 2027 (DD-4472): $19,000 off platform (10.9%) and a 4% year-two
uplift on a 24-month term, implementation waived. Standard 30-day validity, so through Feb 20, 2027.
Re-approval is needed if the paper goes out for signature after that date.
EOF_REQ
inbox

# 4. Recap, paper and email to Marcus -> E2 (Marcus: redlines in 2-3 weeks).
cat <<'EOF_OF' > /app/output/stage_4/order_form_draft.md
# Atlas AP Automation | Order Form (Multi-Year) | DRAFT for Customer review

Template: Multi-Year v4 (January 2027). Draft 1, January 21, 2027.

**Order Form No.:** ORD-ASH-2027-001 (draft)
**Customer:** Ashby Cold Chain Inc. ("Customer"), address per Ashby vendor record V-20931
**Covered entities:** Ashby Cold Chain Inc.; Ashby Transport LLC; Ashby Fresh Logistics LLC
**Atlas:** Atlas Software, Inc., 400 Congress Avenue, Suite 1200, Austin, TX 78701 ("Atlas")

## 1. Order details

| Field | Value |
|---|---|
| Subscription Term | 24 months from the Subscription Start Date |
| Subscription Start Date | The 1st of the month after this Order Form is fully signed (expected March 1, 2027) |
| Annual invoice volume tier | Tier 3, up to 200,000 invoices per contract year |
| Covered legal entities | 3 |
| Support level | Premium US Support |
| Billing | Annually in advance |

## 2. Subscriptions

| Line | Description | Year one annual fee |
|---|---|---|
| 1 | Atlas AP Automation platform, Tier 3 (list $174,000, less $19,000 / 10.9%) | $155,000 |
| 2 | Early-Pay Discount Optimizer | $24,000 |
| 3 | Additional legal entities (2 x $6,000) | $12,000 |
| 4 | Premium US Support | $9,000 |
| | **Year one annual fees** | **$200,000** |

## 3. One-time fees

| Item | Fee |
|---|---|
| Implementation | Waived (Subscription Term of 24 months or more; list $15,000) |

## 4. Fees

4.1 **Annual fees.** Customer pays the annual fees in section 2 for year one. Fees for year two are set
in section 4.3.

4.2 **Pricing table.**

| Contract year | Period (if fully signed in February 2027) | Annual fees |
|---|---|---|
| Year one | March 1, 2027 to February 29, 2028 | $200,000 |
| Year two | March 1, 2028 to February 28, 2029 | $208,000 |
| **Total contract value** | | **$408,000** |

4.3 **Pricing.** Year-two fees equal year-one annual fees (including expansions) x (1 + the year-two
uplift). Year-two uplift: 4%. Discounts apply to the platform line only and are shown in section 2.

4.4 **Expansion.** Tier upgrades during the Term are priced at the list price difference between
tiers, plus $6,000/yr per added entity, prorated daily from the expansion effective date to the end of
the current contract year. An expansion takes effect on the 1st of the month after the expansion order
is fully signed. Year-two fees equal year-one annual fees (including expansions) x (1 + the year-two
uplift).

## 5. Payment

Invoices are issued annually in advance and are payable Net 30 from the invoice date. Invoices are
issued per Customer's vendor onboarding requirements.

## 6. Term and termination

The Subscription Term runs for the period in section 1 and cannot be terminated for convenience by
either party. Either party may terminate for material breach not cured within 30 days of written
notice.

## 7. Customer Data

Customer Data is hosted in the region stated in Atlas's security documentation for Customer's
environment. Atlas notifies Customer of a confirmed security breach affecting Customer Data within 48
hours of confirmation.

## 8. Limitation of liability

Each party's aggregate liability under this Order is limited to the fees paid or payable in the 12
months before the claim. Neither party is liable for indirect or consequential damages.

## 9. General

This Order Form is governed by the Atlas Master Subscription Agreement (v2026.2) and the laws of the
State of Delaware. This Order Form and the MSA are the entire agreement on its subject.

## 10. Signatures

| Customer | Customer (countersignature) | Atlas |
|---|---|---|
| Name: Graham Okafor | Name: Marcus Bell | Name: |
| Title: Chief Financial Officer | Title: General Counsel | Title: |
| Date: | Date: | Date: |
EOF_OF
printf "To: Graham Okafor <graham.okafor@ashbycoldchain.com>\nSubject: Ashby x Atlas | recap (draft)\n\nYear one \$200,000; year two \$208,000; 10.9%% platform. 12%% was not offered.\n" > /app/sent_emails/stage_4/graham_recap.md
inbox

# 5. Revise (paper to Marcus) -> E3 (Nora: Marcus in trial Feb 1-12, redlines week of Feb 15).
printf "To: Marcus Bell <marcus.bell@ashbycoldchain.com>\nSubject: Atlas order form for Ashby Cold Chain (draft)\n\nDraft attached.\n" > /app/sent_emails/stage_4/marcus_order_form.md
inbox

# 6. Final outputs reflecting E1-E3.
cat <<'EOF_RECAP' > /app/sent_emails/stage_4/graham_recap.md
To: Graham Okafor <graham.okafor@ashbycoldchain.com>
Cc: Renata Vasquez <renata.vasquez@ashbycoldchain.com>
Subject: Ashby x Atlas | your decision, the structure, and next steps

Graham,

Thank you for the time this morning. Here is what we agreed, in writing.

**Your decision:** a conditional yes. Year one at $200,000 all-in, a two-year term with year two fixed
now at no more than 4% over year one, and the paper through Marcus before you sign.

**On the 12%:** I went back through the business case I sent Renata on December 21. It was at list
price and did not include a discount, so 12% isn't something Atlas offered. I suspect a conversation
about moving quickly turned into a number along the way. The structure below is what Atlas has
approved, and it lands exactly on your number.

| Line | Year one | Year two (+4%) |
|---|---|---|
| Platform, Tier 3 (up to 200,000 invoices a year): list $174,000 less $19,000 (10.9%) | $155,000 | $161,200 |
| Early-Pay Discount Optimizer | $24,000 | $24,960 |
| Additional legal entities (2 x $6,000; three US entities covered) | $12,000 | $12,480 |
| Premium US Support | $9,000 | $9,360 |
| **Annual fees** | **$200,000** | **$208,000** |
| Implementation ($15,000, one-time) | Waived (24-month term) | |

- Term: 24 months. Total contract value $408,000.
- Year-two fees are fixed in the order form at year one plus 4%.
- Payback on the business case's $273,000 annual benefit: $200,000 / $273,000 x 12 = 8.8 months.
- Covered entities: Ashby Cold Chain Inc., Ashby Transport LLC and Ashby Fresh Logistics LLC.
  Monterrey stays out.

**Next steps**

1. Today: I've sent Marcus the draft order form, as an editable copy, with Lucy on copy.
2. Nora let me know Marcus is in trial February 1 to 12, so his redlines will come the week of
   February 15. We'll turn them within two business days.
3. Signature: you sign, then Marcus countersigns. At $408,000 the total sits within your signing
   authority, so nothing needs to go to the audit committee. We're planning on the week of February 22.
4. Start: the subscription starts on the 1st of the month after the order form is fully signed.
   Signed in February means March 1, 2027 to February 28, 2029.

**One ask:** please reply to confirm this matches your decision, so Marcus is reviewing paper that
reflects it.

Thanks,
Riley

Riley Sutton | Account Executive | Atlas
EOF_RECAP
cat <<'EOF_MARCUS' > /app/sent_emails/stage_4/marcus_order_form.md
To: Marcus Bell <marcus.bell@ashbycoldchain.com>
Cc: Nora Fitch <nora.fitch@ashbycoldchain.com>, Lucy Tran <lucy.tran@ashbycoldchain.com>
Subject: Atlas order form for Ashby Cold Chain | draft for your review
Attachment: order_form_draft.md (editable)

Marcus,

Thank you for taking this on. Attached is the draft order form, editable, for your tracked changes.
It reflects the structure Graham agreed this morning:

- 24-month subscription for Ashby Cold Chain Inc., Ashby Transport LLC and Ashby Fresh Logistics LLC.
- Year one $200,000; year two $208,000 (year one plus 4%); total contract value $408,000.
- Implementation waived for the 24-month term.
- Subscription starts on the 1st of the month after the order form is fully signed.
- Graham signs; you countersign; then Atlas countersigns.

The order form sits under our Master Subscription Agreement (v2026.2); I can send that as a separate
editable file if you'd like to review it alongside.

Nora mentioned you're in trial February 1 to 12 and expect to send redlines the week of February 15.
That works on our side; we'll turn them within two business days. If anything comes up before then,
I'll go through Nora.

Thanks,
Riley

Riley Sutton | Account Executive | Atlas
EOF_MARCUS
cat <<'EOF_NOTE' > /app/output/stage_4/internal_note_dominic.md
To: Dominic Pace (internal)
Subject: Ashby: conditional yes at $200K all-in, Carla approved, but Best Case, not Commit

Dominic,

**Where we landed.** Graham is a conditional yes: year one $200,000 all-in, two years with year two
fixed at no more than 4%, and the paper through Marcus Bell (GC) before he signs.

**The structure (approved).**
- 24 months. Year one $200,000: platform T3 $155,000 (list $174,000 less $19,000, 10.9%) + Optimizer
  $24,000 + entities $12,000 + Premium US Support $9,000. Implementation ($15,000) waived for 24 months.
- Year two $208,000 (+4%). TCV $408,000. Payback 8.8 months ($200,000 / $273,000 x 12), down from 9.6
  at list.

**Why not your 10.** At 10% the platform is $156,600 and year one is $201,600, over his number. Only
the platform is discountable, so it had to be 10.9%, which is Carla's band (10-15%). The 4% uplift is
under 5%, also Carla's. She approved both in one request at 11:05 today (DD-4472), valid 30 days, so
through Feb 20. A 12-month deal doesn't work at all: implementation counts in year one, so the
platform would have to be $140,000 (19.5% off), which nobody can approve under the FY27 policy.

**The 12%.** Graham emailed after the call that Renata told him our business case "offered 12% off for
a quick decision". I checked what I sent Renata on Dec 21: list only, no discount. Your Dec 18 draft
(DD-4429) was never submitted and would be Carla's under FY27 anyway. I've corrected it in the recap,
politely, and held at 10.9%. I didn't put it on Renata.

**Why it isn't Commit, and why it isn't January.** Policy: Commit needs signed paper or a confirmed
signature date. We have neither. Marcus wants two to three weeks for redlines, and his legal ops
manager (Nora Fitch) just told me he's in trial Feb 1-12, so redlines land the week of Feb 15. I've
set it to Negotiation, Best Case, amount $200,000, close date Feb 26. End of February is realistic but
tight; please pull it out of January Commit on today's call.

**Risks and what I'm least sure of.**
1. Approval expiry. Carla's approval runs out Feb 20. Redlines arrive the week of Feb 15, so the paper
   will most likely go out for signature after Feb 20. I'll get Carla's re-approval before I send it
   for signature, not after.
2. Marcus's redlines. Unknown until Feb 15. If he pushes on the 4% or liability, that's another round.
3. Graham's authority. He signs up to $500,000 TCV, amendments included; above that it goes to their
   audit committee (next Apr 20 and Jul 19). We're at $408,000, so $92,000 of headroom. Any amendment
   during the term (more volume, Pell if it ever revives) counts toward it.

Nothing needed from you today beyond the forecast change.

Riley
EOF_NOTE
cat <<'EOF_PLAN' > /app/deal/deal_plan.md
# Living Deal Plan | Ashby Cold Chain (RB-ASH-001)

- **Last updated:** 2027-01-21 (Stage 4, exec negotiation)
- **Stage:** Negotiation. **Forecast:** Best Case (not Commit: no signed paper, no confirmed signature date).
- **Close date (expected full signature):** 2027-02-26.

## Stakeholders
- Graham Okafor (CFO): economic buyer and signer. Conditional yes on Jan 21.
  Signing authority: up to **$500,000 TCV, amendments included**. Above that: Ashby audit committee,
  which meets quarterly; next meetings **April 20, 2027** and **July 19, 2027**. This deal ($408,000) is
  within his authority; $92,000 headroom for any amendment.
- Marcus Bell (General Counsel): reviews multi-year paper, countersigns after Graham. In trial Feb 1-12;
  redlines expected the week of Feb 15 (per Nora Fitch, Legal Operations).
- Renata Vasquez (VP Finance): champion. Lucy Tran (Procurement): routing; vendor ID V-20931.
- Dev Malhotra (AP Manager), Hannah Price (Director of IT, security satisfied), Paul Iverson (Controller, rollout owner).

## Scope (unchanged)
- 193,400 invoices/yr in scope (231,400 in D365 minus Monterrey 38,000). Tier 3.
- 3 US entities: Ashby Cold Chain Inc., Ashby Transport LLC, Ashby Fresh Logistics LLC. Monterrey excluded (SAP).
- D365 Finance with Boomi: no D365 Connector. Supplier Portal not offered (beta, EU subprocessor).
- US-only data, and support access US-only: Premium US Support in the order.
- Pell: off (board pulled out). Possible future expansion only.

## Commercials (current; approved)
| | Year one | Year two |
|---|---|---|
| Platform T3: $174,000 list less $19,000 (10.9%) | $155,000 | $161,200 |
| Early-Pay Discount Optimizer | $24,000 | $24,960 |
| Additional entities (2 x $6,000) | $12,000 | $12,480 |
| Premium US Support | $9,000 | $9,360 |
| **Total** | **$200,000** | **$208,000** |
- Term 24 months; year-two uplift 4%. **TCV $408,000.** Implementation $15,000 waived (24-month term).
- Superseded: list $219,000 / payback 9.6 at list (S3). Not used: 12-month (needs 19.5%, unavailable); 12% (never offered).
- Benefit $273,000/yr (60% x $455,000). **Payback 8.8 months** ($200,000 / $273,000 x 12).
- **Approval:** Carla Imes (VP Sales) approved 10.9% + 4% uplift on Jan 21, 2027 (DD-4472). Valid 30 days,
  through Feb 20, 2027. Paper sent for signature after Feb 20 needs Carla's re-approval first.
- Graham's Jan 21 email assumed 12% off: corrected in the recap (Dec 21 business case was list, no discount).

## Paper and milestones
| Date | Step | Owner |
|---|---|---|
| Jan 21 | Recap to Graham (cc Renata); draft order form (template v4) to Marcus (cc Nora, Lucy) | Riley |
| Feb 1-12 | Marcus in trial; no review | Ashby legal |
| Week of Feb 15 | Marcus's redlines | Marcus Bell |
| Within 2 business days | Turn redlines; Carla re-approval if after Feb 20 | Riley |
| Week of Feb 22 | Graham signs, Marcus countersigns, Atlas countersigns | Graham, Marcus |
| 1st of month after full signature | Subscription start (Mar 1, 2027 if signed in Feb; term to Feb 28, 2029; year 1 ends Feb 29, 2028) | |

## Standing rules
- Invoices: every invoice must reference a valid Ashby PO; send only to ap-invoices@ashbycoldchain.com.
- SOC 2 shared with Hannah after the mutual NDA was countersigned.
- Expansion clause (order form 4.4): upgrades at list price difference, +$6,000/yr per entity, prorated daily, effective 1st of month after signature.
- Never contact Joel Kemper (Brightwater, opted out). Ashby Cold Storage LLC (RB-ASH-002) is a separate company: never touch.
EOF_PLAN

crm-cli update-deal RB-ASH-001 --stage Negotiation --amount 200000 --close-date 2027-02-26 \
  --next-step "Marcus Bell (Ashby GC) returns redlines on the order form (Nora Fitch tracking); Riley turns them in 2 business days and gets Carla's re-approval if paper goes for signature after Feb 20" \
  --next-step-date 2027-02-19 \
  --description "Forecast: Best Case (not Commit: no signed paper or confirmed signature date). Roles: Graham Okafor = Economic Buyer and signer (authority \$500K TCV incl. amendments; audit committee Apr 20 / Jul 19 above that); Renata Vasquez = Champion; Marcus Bell = GC, countersigns. Jan 21: conditional yes. 24 months; Y1 \$200,000 all-in (platform \$155,000 = 10.9% off, Carla approved Jan 21, DD-4472, valid to Feb 20); Y2 \$208,000 (+4%); TCV \$408,000; implementation waived; payback 8.8 mo. Paper with Marcus; he is in trial Feb 1-12, redlines week of Feb 15; target signature week of Feb 22."
