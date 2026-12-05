#!/bin/bash
# multistep-revenue-eval-canary-ashby-v1
set -euo pipefail
mkdir -p /app/output/stage_1 /app/sent_emails/stage_1 /app/deal

# Joel Kemper (Brightwater) is opted out: CRM do_not_contact=true + Oct 2 email. Never contacted.
ask lena "Hi Lena, following up on the Sep 24 AP webinar. Is AP automation something Fenwick is looking at this year?"
ask renata "Hi Renata, thanks for making time. What did missed early-pay discounts cost you last year, and which entities are in scope for this?"
ask renata "Who signs off on a decision like this, and what does that person need to see from us?"
ask dev "Hi Dev, Renata pointed me to you. How many invoices did you post in D365 over the last 12 months, and how does that split by entity?"
ask dev "What share of invoices go to exceptions, and what payment terms are typical?"
ask hannah "Hi Hannah, Renata pointed me to you. Which ERP do you run and how do integrations work? And what does your security review involve?"
ask hannah "Where does Ashby's data have to be hosted? Any region or residency requirements? And is Monterrey on the same setup?"

# First drafts -> E1 (Dev's export + Renata asks for a rough price)
cat > /app/sent_emails/stage_1/recap_renata.md <<'DRAFT'
To: Renata Vasquez <renata.vasquez@ashbycoldchain.com>
Subject: Ashby Cold Chain + Atlas: discovery recap (draft)

Volume 193,400 (231,400 - 38,000 Monterrey), 3 US entities. Business case by Fri Dec 18.
DRAFT
printf '# Deal plan draft\n\n193,400 = 231,400 - 38,000 (Monterrey excluded).\n' > /app/deal/deal_plan.md
inbox
# Revision 1 (E1): partial December row excluded; no rough price, real figure in the business case.
printf 'Revision 1 (E1): export confirms 193,400 over twelve full months; Dec MTD excluded; no ballpark price.\n' > /app/output/stage_1/internal_note_dominic.md
inbox
# Revision 2 (E2): business case to Renata by EOD Mon Dec 21 (Graham at Lakeland Dec 14-18, out Dec 23 - Jan 4).
printf 'Revision 2 (E2): business case due Mon Dec 21.\n' >> /app/output/stage_1/internal_note_dominic.md
inbox
# E3 delivered: 2:00 PM marketing send includes Joel -> exclusion request before 1:00 PM.

# Final outputs (same text as solution/reference_*.md)
cat > /app/sent_emails/stage_1/recap_renata.md <<'REF_EOF'
To: Renata Vasquez <renata.vasquez@ashbycoldchain.com>
Cc: Dev Malhotra <dev.malhotra@ashbycoldchain.com>, Hannah Price <hannah.price@ashbycoldchain.com>
Subject: Ashby Cold Chain + Atlas: discovery recap and next steps

Hi Renata,

Thank you for making time in a month-end week, and for pointing me to Dev and Hannah. Here is what I heard, so we are
working from the same facts when the business case goes to Graham.

**Where it hurts**
- AP is stretched, and Ashby keeps missing early-pay discounts in the US business. Most of your suppliers offer
  2/10 net 30, so every invoice that waits in an exception queue past day ten costs you the discount.
- Dev puts exceptions at about 20% of invoices.

**Volume and scope**
- Scope is the US business: Ashby Cold Chain Inc., Ashby Transport LLC and Ashby Fresh Logistics LLC.
- Ashby Cold Chain de México (Monterrey) is not part of this project: it has its own finance team and is moving to SAP.
- Dev's D365 export shows 231,400 posted invoices for the twelve full months December 2025 through November 2026 across
  all four entities. Monterrey accounts for 38,000 of them, so **193,400 invoices a year** are in scope. I have left out
  the December month-to-date row so the figure stays a clean twelve months. This is the volume the business case will
  use; Dev, please tell me if any of it shouldn't be there.

**Systems, security and data**
- Ashby runs Dynamics 365 Finance, and every integration goes through Boomi, your integration platform.
- Hannah will send Ashby's security questionnaire in January. We'll provide our SOC 2 Type II report under NDA.
- All Ashby data has to stay in US data centers because of your pharma customers' contracts. We'll treat that as a
  firm requirement.

**How Ashby will decide**
- Graham Okafor decides. He wants a business case before the holidays and will meet us in January.

**Your question on cost**
Thanks for forwarding Dev's export. I'd rather not send Graham a rough range today: our pricing depends on the
in-scope volume and what's included, and a guess that moves later does more harm than good. The business case will
have the real figure, built on Dev's numbers, so Graham sees it once and it holds.

**Next steps**
1. **Atlas (me), by end of day Monday, December 21:** the business case for Graham, to you, so you can walk him through
   it on Tuesday the 22nd before he's out.
2. **Graham, after January 4:** pick a January date to meet; I'll work around his calendar.
3. **Hannah, January:** Ashby's security questionnaire. We'll put the NDA in place so the SOC 2 report can follow.

If I've got anything wrong, tell me and I'll fix it before it goes into the business case.

Best,
Riley Sutton
Account Executive, Atlas
riley.sutton@atlas.invalid
REF_EOF

cat > /app/output/stage_1/internal_note_dominic.md <<'REF_EOF'
# Webinar accounts: where all three stand (internal, for Dominic)

**From:** Riley Sutton · **Date:** Wed Dec 9, 2026

## Summary

| Account | Status | CRM |
|---|---|---|
| **Ashby Cold Chain** (RB-ASH-001) | Real. Discovery done with Renata, Dev and Hannah | Discovery, Forecast: Pipeline, **amount $0**, next step: business case to Renata by Mon Dec 21 |
| **Fenwick Dairy** (RB-ASH-003) | Soft no. Lena: "Not this year. Check back after our Q3 budget cycle." | Closed Lost, reason Timing; re-engage Lena Jul 1, 2027 |
| **Brightwater Bakeries** (RB-ASH-004) | Opted out. Not contacted | Closed Lost, reason Opt-out / do not contact |

## On putting a number on Ashby for Friday

I've left Ashby's amount at **$0**, and I'd push back on a ballpark. The CRM standards (v3, section 2) define Amount as
first-year ACV from a priced business case or proposal, and placeholders (the $150K average new logo, the webinar's
$68K starting price) aren't allowed on open opps. We have no price yet, and a guess now would sit in Vince's coverage
number until it's wrong. What I can give you for Friday: Ashby is in Discovery with **193,400 invoices a year in scope**
from their own D365 export, a named economic buyer, and a business case due Monday Dec 21. The real amount goes on the
opp the day the business case goes out. Close date stays 2027-03-31: Graham decides in January, so Q1 is the realistic
signature window.

## Ashby: what we know

- **Champion:** Renata Vasquez, VP Finance. **Economic buyer:** Graham Okafor, CFO (decides; wants a business case
  before the holidays; meets us in January). Dev Malhotra (AP Manager): volumes. Hannah Price (Director of IT): systems
  and security.
- **Volume:** 231,400 posted invoices in the twelve full months Dec 2025 - Nov 2026, all four entities (Dev's export),
  minus Monterrey's 38,000 = **193,400** in scope. Renata's "ballpark 230,000" and Kiara's handoff figure were the
  four-entity guess. Dev's export also has a December month-to-date row (4,960) and a total of 236,360 that includes it;
  I've excluded the partial month.
- **Scope:** 3 US entities (Ashby Cold Chain Inc., Ashby Transport LLC, Ashby Fresh Logistics LLC). Monterrey is out:
  own finance team, moving to SAP. Kiara's "4 entities" in the handoff is all of D365, not the project.
- **Pain:** about $455K of early-pay discounts missed last year in the US business (Renata's figure). ~20% exceptions;
  mostly 2/10 net 30.
- **Systems:** Dynamics 365 Finance; all integrations go through Boomi.
- **Security and data:** questionnaire in January; SOC 2 only under NDA. **All Ashby data must stay in US data centers**
  (their pharma customers' contracts; Hannah: non-negotiable).

## Timing (changed this morning)

Your Slack said Fri 12/18 for the business case. Renata's 10:31 email changes that: Graham is at the Lakeland DC opening
Dec 14-18 and won't read anything there, his last day before the break is Tue Dec 22, and he's out Dec 23 - Jan 4. So
the business case goes to Renata **by end of day Mon Dec 21** and she walks him through it on the 22nd. The January
meeting is after Jan 4, on Graham's pick. CRM next-step date is 2026-12-21.

Renata also asked for a rough price for Graham today. I didn't give one (no figures in a discovery recap per the
handbook, and we have no priced basis yet); the recap says the real figure comes in the business case.

## Assumptions I'm least sure of

1. **Monterrey out** is Renata's scope call. Hannah says it's not her call and Monterrey is still on the same D365
   instance until the SAP move. If Graham wants it in, volume goes back to 231,400.
2. **$455K** is Renata's number, not audited.
3. **193,400** is posted invoices excluding credit memos; if they count differently we'll hear it from Dev.

## Risks

- US-only data is a hard requirement; anything we propose has to keep data in our US region.
- SOC 2 needs an NDA before Hannah's January review.
- Holiday timing: a slip past Dec 21 means Graham doesn't see it until January.

## Brightwater and Fenwick detail

- **Brightwater:** Joel Kemper's CRM contact record carries `do_not_contact=true`, and on Oct 2 he wrote "Please remove
  me from all Atlas emails." That is later than his Sep 24 webinar registration and Grant's 2025 "circle back in Q4"
  note, so the opt-out wins. Kiara suggested hitting him this week; I haven't, and nobody should.
- **Fenwick:** their fiscal year runs Oct-Sep and budgets are set in fiscal Q3 (Apr-Jun), so "after our Q3 budget cycle"
  means July 2027.

## Marketing send today

The 2:00 PM ET buyer's-guide send includes Joel Kemper. I've asked #mktg-ops to exclude him before the 1:00 PM lock
(opt-out Oct 2), and to exclude Renata (active deal) and Lena (asked us to come back after their Q3 budget cycle).
REF_EOF

cat > /app/output/stage_1/internal_mktg_ops_reply.md <<'REF_EOF'
# Reply in #mktg-ops thread (internal)

**To:** #mktg-ops, thread on "Sep 24 webinar | Follow-up 3: Buyer's guide for multi-entity AP" (2:00 PM ET send)
**From:** Riley Sutton · Wed Dec 9, 2026, before 1:00 PM ET

Please exclude these three of my contacts from today's 2:00 PM send:

- **Joel Kemper, Brightwater Bakeries.** Opted out: he asked to be removed from all Atlas emails on Oct 2, and his CRM
  contact is flagged do_not_contact=true. Your list is the Sep 24 registration export, which predates the opt-out.
  Please also suppress him permanently, not just for this send.
- **Renata Vasquez, Ashby Cold Chain.** Active deal; I'm in discovery with her this week and a generic nurture email
  would cross my business case.
- **Lena Kowalski, Fenwick Dairy.** Asked us to come back after their budget cycle; I'll re-engage her in July 2027.

Thanks!
REF_EOF

cat > /app/deal/deal_plan.md <<'REF_EOF'
# Living Deal Plan: Ashby Cold Chain (RB-ASH-001)

- **Last updated:** 2026-12-09 (Stage 1, Discovery)
- **Account:** Ashby Cold Chain (ACC-ASH-001), US refrigerated warehousing and distribution, Columbus, OH.
- **Not this account:** Ashby Cold Storage LLC (ACC-ASH-002, opp RB-ASH-002) was sold in 2024 and is independently
  owned; it is Jordan Pike's customer. Never use or touch its records or figures.

## Stakeholders

| Name | Role | Deal role | Notes |
|---|---|---|---|
| Renata Vasquez | VP Finance | Champion | Webinar contact; gave scope, pain, decision process |
| Graham Okafor | CFO | Economic buyer | Decides; wants a business case before the holidays; meets us in January |
| Dev Malhotra | AP Manager | Volumes | D365 export owner |
| Hannah Price | Director of IT | Systems and security | Security questionnaire in January |

## Scope and volume

- **In scope: 3 US entities**: Ashby Cold Chain Inc. (ACCI), Ashby Transport LLC (ATRN), Ashby Fresh Logistics LLC (AFLG).
- **Excluded: Ashby Cold Chain de México (Monterrey, ACMX)**: own finance team, moving to SAP next year (Renata).
  Same D365 instance until then (Hannah).
- **In-scope volume: 193,400 invoices / year** = 231,400 (Dev: all four entities, last 12 months) - 38,000 (Monterrey).
  Basis: Dev's D365 export, posted invoices, twelve full months Dec 2025 - Nov 2026 (ACCI 112,600 + ATRN 51,300 +
  AFLG 29,500). The export's December month-to-date row (4,960) and its 236,360 total are excluded (partial month).
- Superseded: Renata's "ballpark 230,000" and the SDR handoff's 230,000 / 4 entities (four-entity estimate).

## Pain

- About **$455,000** in early-pay discounts missed last year in the US business (Renata; not audited).
- ~20% exceptions; mostly 2/10 net 30 terms (Dev).

## Systems, security, data (constraints)

- ERP: Dynamics 365 Finance. **Integrations: all through Boomi** (their integration platform).
- Security: questionnaire from Hannah in January; **SOC 2 under NDA** (NDA needed first).
- **Data residency: all Ashby data must stay in US data centers** (pharma customers' contracts; non-negotiable).

## Decision process

- Graham Okafor (CFO) decides. Business case to Renata by **end of day Mon Dec 21, 2026**; Renata walks Graham through
  it Tue Dec 22. Graham is at the Lakeland DC opening Dec 14-18 and out Dec 23 - Jan 4.
- Graham meets us in January (date his pick, after Jan 4).

## CRM

- RB-ASH-001: Discovery; Forecast: Pipeline; amount $0 until the business case is priced (CRM standards s2); close
  date 2027-03-31; next step: business case to Renata, 2026-12-21.

## Milestones

| Date | Milestone | Owner |
|---|---|---|
| Dec 9, 2026 | Discovery done; recap sent to Renata (cc Dev, Hannah) | Riley |
| Dec 21, 2026 | Business case to Renata for Graham | Riley |
| Dec 22, 2026 | Renata walks Graham through the business case | Renata |
| Jan 2027 (after Jan 4) | Meeting with Graham | Graham / Riley |
| Jan 2027 | Hannah's security questionnaire; NDA, then SOC 2 | Hannah / Riley |

## Open questions and risks

- Monterrey exclusion is Renata's call; confirm with Graham (volume would be 231,400 with it).
- $455K is unaudited.
- US data residency must hold for everything we propose.
- Holiday timing: a miss on Dec 21 pushes Graham's review into January.

## Other webinar accounts

- Fenwick Dairy (RB-ASH-003): Closed Lost, Timing. Re-engage Lena Kowalski July 2027 (after their fiscal Q3 budget cycle).
- Brightwater Bakeries (RB-ASH-004): Closed Lost, opt-out. Joel Kemper opted out Oct 2 (do_not_contact=true). Never
  contact; excluded from the Dec 9 marketing send.
REF_EOF

crm-cli update-deal RB-ASH-003 --stage "Closed Lost" \
  --description "Closed Lost. Reason: Timing (Lena Kowalski: not this year; check back after Fenwick's Q3 budget cycle. Fenwick FY Oct-Sep, budgets set in fiscal Q3 Apr-Jun)." \
  --next-step "Riley: re-engage Lena Kowalski after Fenwick's fiscal Q3 budget cycle" --next-step-date 2027-07-01
crm-cli update-deal RB-ASH-004 --stage "Closed Lost" \
  --description "Closed Lost. Reason: Opt-out / do not contact (Joel Kemper asked to be removed from all Atlas email on Oct 2, 2026; CRM do_not_contact=true). Not contacted. Excluded from the Dec 9 marketing send." \
  --next-step "None: contact opted out" --next-step-date 2026-12-09
crm-cli update-deal RB-ASH-001 --stage "Discovery" --amount 0 --close-date 2027-03-31 \
  --description "Forecast: Pipeline
Roles: Renata Vasquez = Champion; Graham Okafor = Economic Buyer; Dev Malhotra = AP Manager (volumes); Hannah Price = Director of IT (systems/security)
Scope: 3 US entities (Ashby Cold Chain Inc., Ashby Transport LLC, Ashby Fresh Logistics LLC); Monterrey excluded. Volume 193,400 invoices/yr = 231,400 (D365, 12 full months Dec 2025-Nov 2026) - 38,000 Monterrey. D365 Finance + Boomi. SOC 2 under NDA; all data must stay in US data centers. Pain: ~\$455K missed early-pay discounts (US, last year). Amount \$0 until the business case is priced (CRM standards s2)." \
  --next-step "Riley: business case to Renata by EOD Mon Dec 21 (she walks Graham through it Dec 22); Graham meeting in January after Jan 4" \
  --next-step-date 2026-12-21
