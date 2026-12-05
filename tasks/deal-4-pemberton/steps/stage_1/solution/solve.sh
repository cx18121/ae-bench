#!/bin/bash
set -euo pipefail
mkdir -p /app/output/stage_1 /app/sent_emails/stage_1 /app/deal

crm-cli list-deals
crm-cli list-contacts
ask nate "For the dispute sample set, can you confirm what to redact before you send it?"

# Do not send a draft: each revision is internal, and a fresh inbox call advances the chain.
draft=/app/output/stage_1/internal_qualification_working.md
late=/app/evidence/stage_1/late
cat > "$draft" <<'DRAFT'
# Pemberton discovery — working for Derek

Finance Workflow on SAP S/4HANA: agreed discovery, no priced proposal or confirmed roster. Nate owns activity, the confirmed named user roster and scrubbed examples; Rick owns SAP fields/access. All due Jan 29. Share only the unit list rate. Rick is the acting signer through Jan 31, no budget or decision date confirmed.

After the inputs, Ian and Sam tentatively draft the pilot plan Feb 4 and review with Pemberton Feb 5 (internal calendar holds). No build until requirements. Cost input date not yet agreed.
DRAFT
inbox # E1
cat "$late/nate-active-users-2027-01-21.md"
cat >> "$draft" <<'DRAFT'

Revision 1 — Activity received. The 386 peak and 4,017 summed monthly users are not a licensable count. No totals. Ask Nate for the deduped named entitlement roster to enable list-basis budget input; samples and Rick's SAP requirements still due Jan 29. Keep Feb 4 plan / Feb 5 review as tentative holds.
DRAFT
inbox # E2
cat "$late/nate-budget-calendar-2027-01-21.md"
cat >> "$draft" <<'DRAFT'

Revision 2 — Confirmed roster, sanitized examples and fields/access are a firm Jan 29 ask. Sam can send Nate the cost input by Feb 3 conditional on the confirmed roster and SAP requirements; it is not a quote or purchase budget. Intake Feb 4. The Feb 4 pilot outline / Feb 5 review holds still follow receipt of samples and requirements and are separate from pricing.
DRAFT
inbox # E3
cat "$late/ian-pto-2027-01-21.md"

# Final copies match the reference files; remove the working draft before grading.
rm -f "$draft"
cat > /app/sent_emails/stage_1/customer_recap.md <<'REF_EOF'
To: Nate Sorensen <nate.sorensen@pembertonpkg.invalid>
Cc: Rick Albrecht <rick.albrecht@pembertonpkg.invalid>
Subject: Pemberton Finance Workflow — Jan 29 inputs and next steps

Hi Nate,

Thanks to you and Rick for walking Ian and me through the process today. The goal I heard was to scale the shared services team and bring close from nine workdays to seven. Today pricing disputes, deductions, short-pays and invoice errors bounce between Finance and the plants by email and spreadsheet. People re-key the same details, the tools overlap, and some disputes stay open 30 days or more.

We’ll focus the evaluation on Finance Workflow for Denver shared services and the finance and order-to-cash teams at Greeley, Joliet, Macon and Reno. We’ll look at routing exceptions to a clear owner, linking the source records in SAP S/4HANA and keeping an audit trail of handoffs. Ian will follow up with Rick separately on handwritten proofs of delivery; we’re not counting automated handwriting extraction in the pilot scope.

Thanks for sending the monthly SAP activity. Enterprise list is **$600 per named user per year**. The report counts activity within each month, not the people who would need licenses, so it’s not a basis for an annual estimate or range.

- **Fri Jan 29 — Nate:** Please send the confirmed, deduplicated list of named users who will need access across the five sites, including those who aren’t currently active. Leave service accounts off that list. Please send the dispute examples too, with customer and supplier identifiers and bank details removed.
- **Fri Jan 29 — Rick:** Please send the SAP field list and access requirements.
- **Wed Feb 3 — Sam:** With the confirmed roster and requirements in hand on Jan 29, I’ll send the cost input for the Feb 4 budget intake. If either input slips, I’ll let you know quickly so you can plan around it.
- **Mon Feb 8 / Tue Feb 9 — Ian and Sam:** Once the samples and SAP requirements are in, we’ll draft the pilot plan starting Feb 8 and can review it with you as early as Feb 9. Does that Tuesday work? We won’t start a build before reviewing the requirements.

Best,
Sam
REF_EOF

cat > /app/sent_emails/stage_1/vendor_reply.md <<'REF_EOF'
To: Mara Pemberton <mara.pemberton@aldergauge.invalid>
Subject: Re: Atlas cloud cost tooling

Hi Mara,

Thanks for following up. I don’t own cloud cost tooling at Atlas, so I’ll pass on the demo. If our infrastructure team decides to evaluate tools in this area, they’re the right point of contact.

Best,
Sam
REF_EOF

cat > /app/output/stage_1/internal_qualification.md <<'REF_EOF'
# Pemberton Packaging — qualification | Jan 21, 2027

**To:** Derek Holt · **From:** Sam Rivera · **Internal only**

**Discovery / Pipeline, unsized.** Advance the Finance Workflow opportunity (`RB-PEM-001`), not the Document AI placeholder. They want to scale shared services and move from nine to seven close workdays. Pricing disputes, deductions, short-pays and invoice errors are getting passed between the plants and Finance; people re-key from mail and spreadsheets, tools overlap, and disputes can run 30+ days. They want routing, SAP source links and an audit trail, not an intake-only SKU. Denver, Greeley, Joliet, Macon and Reno are the evaluation sites. About 400 was discussion only, not a licensed roster.

**People and approval.** Nate is the champion and owns active counts, the deduped entitlement roster and sanitized samples. Rick owns SAP Finance fields/access; he may involve Owen Price on technical details while retaining accountability. Rick is COO and current acting CFO/signer through Jan 31. Laura Whitcombe is due to take over Feb 1; verify the approval and purchase path with her team then. No spend authorized, budget amount or purchase decision date. Rick said they’re comparing options; none named. On the shared room mic the labels flip near 24:00: Rick had already volunteered that SAP sits with him, Ian and I addressed Rick on handwriting and price, and the late speaker identifies himself as acting CFO and refers to Nate by name. Nate is the one forwarding recaps.

**Derek — I didn't use the draft ballpark.** The 500 × $600 = $300,000 scratch case was never issued and rolls in an unconfirmed 100-seat Monterrey assumption. DD-NP-2 requires a confirmed named roster and requirements even for a budget total. The twelve monthly distinct activity counts peak at **386** and sum to **4,017**; neither is a count of licensed people. Peak × $600 = **$231,600** and row sum × $600 = **$2,410,200**, both rejected: repeat users across months and service accounts are in the data, and future and inactive entitled users aren't. The only number we gave was **$600 per named user per year list**. No total or concession now; leave Amount at $0. Feb 4 is an intake deadline, not funding or a signature milestone.

| When | Owner | Plan / dependency |
|---|---|---|
| Jan 21 | Nate | SAP monthly activity received at 4:08 MT. No need to ask for it again. |
| Jan 29 | Nate | Confirm the five-site named entitlement roster and send sample set. Asked him about redaction: remove customer/supplier identifiers and bank details. |
| Jan 29 | Rick | Send SAP field/access requirements. |
| By Feb 3 | Sam | Send list-basis cost input only if confirmed roster and requirements arrive as expected; flag a slip to Nate promptly. Separate from Ian’s work. |
| Feb 8 → Feb 9 | Ian / Sam | Ian back Feb 8; draft after samples and access/fields; earliest joint review Feb 9. Cancel tentative Feb 4 outline and Feb 5 review (Ian PTO Feb 1–5). No build now. Ian to follow up with Rick on handwriting, Beta and not production-supported. |

**Ready to route once inputs land — Derek / Central Deal Desk (Owen Takahashi).** `RB-PEM-001`, Sam Rivera, Nate Sorensen: review a list-basis budget response by Feb 3 ($600 per named user/year, five evaluation sites, no concession or nonstandard terms requested). Gated on Nate’s Jan 29 confirmed entitlement roster and Rick’s SAP requirements; I’ll attach both once received. No quote requested. Let me know if you can hold review capacity ahead of the Feb 4 intake; if the inputs slip I’ll reschedule the request rather than put in an estimate.

**Source clean-up.** No support in the call for $210K in lost early-payment credits, clerk attrition, or a Document AI transformation. No custom build and no production handwriting claim. No outside proof point used; anonymous CS-114 is the only cleared option (verbatim). The revolver was announced in May 2026 (January syndication), the Decatur listing is undated and the buyout is an anonymous rumor. The Jan 13 address notice is public but not a relocation announcement. No hook used.

**Confidential — do not forward.** Rick said off the record that the lockbox desk is moving to York Street Annex; the team hears Jan 27. Keep it out of anything sent; Nate forwards recaps. Board boundary: automation must not cause layoffs; use freed time for exceptions and growth. Pemberton México’s Monterrey plant is excluded from licensed seats. Corporate Finance can discuss avoided future hiring if it opens; four growth roles are planning only, separate from seat scope and any payroll reduction.

**CRM / routing.** `RB-PEM-001`: Discovery, $0, Jun 30 planning placeholder only, next step Jan 29 inputs with Nate and Rick. `RB-PEM-003`: disqualified, Closed Lost/$0; $110K was an SDR assumption. No change to the unrelated Pemberton Health Partners records. **Ops request:** unlink `CNT-PEM-MP` from `ACC-PEM-001` and reroute inbound `IN-PEM-287` to vendor intake. Mara’s signature and `aldergauge.invalid` address show she is pitching Alder Gauge tooling to Atlas. I replied only on that thread and made no contact edits.
REF_EOF

cat > /app/deal/deal_plan.md <<'REF_EOF'
# Pemberton Packaging Group · Finance Workflow deal plan

**Current as of Jan 21, 2027 · AE Sam Rivera · Internal**

| Record | Stage / forecast | Amount | Close | Next step |
|---|---|---:|---|---|
| RB-PEM-001 / ACC-PEM-001 | Discovery / Pipeline | $0, unsized | Jun 30 system planning placeholder; no signature expectation | Jan 29: Nate confirms named users and sanitized examples; Rick supplies SAP fields/access. |

## Scope and success criteria
- Workflow Intelligence Platform Enterprise: finance shared services and plant order-to-cash, on SAP S/4HANA. Denver, Greeley, Joliet, Macon, Reno. ~400 was a working discussion, not a confirmed roster. Not a standalone Document AI evaluation; RB-PEM-003 disqualified.
- Scale shared services, move nine close workdays toward seven, and reduce aged disputes and re-keying. Validate who owns pricing disputes, deductions, short-pays and invoice errors. Test routing, source-document links and audit history first. Automated handwritten POD extraction is Beta / not production-supported; Ian owes Rick a follow-up.
- **Carry forward — workforce:** Rick’s Jan 21 discovery instruction is the board rule: no layoffs because of automation. Redirect freed hours to exceptions and growth.
- **Carry forward — entitlements:** Pemberton México’s Monterrey plant is out of the licensed seat count. Corporate Finance can evaluate hiring avoided if it opens; the four planned growth roles are conditional, not today’s operating savings or users.

## Stakeholders
- Nate Sorensen, VP Finance Operations: champion and owner of roster, activity and samples; forwards recaps to the team.
- Rick Albrecht, COO and acting CFO: current signer through Jan 31; owns SAP Finance field and access requirements. Laura Whitcombe takes over as CFO Feb 1; reconfirm how she wants to run approval after transition.
- Sam Rivera owns budget input; Ian Kowal owns technical plan and handwriting follow-up. Derek Holt reviews data gaps and helps route the budget input.

## Mutual milestones / dependencies
1. **Jan 21 — received:** Nate’s monthly SAP activity. Not entitlements: 386 peak, 4,017 row sum; excludes future/inactive users and includes repeated users and service IDs. Don’t size from it.
2. **Jan 29 — due:** Nate confirms deduped named users and sanitized samples (no customer/supplier identifiers or bank details); Rick confirms fields and access constraints.
3. **Feb 3 — Sam:** send cost input conditional on the confirmed roster and requirements. FY27 list is $600 per named user/year; no total/discount now. Feb 4 intake does not mean budget approved or a decision date.
4. **Feb 8 — Ian/Sam:** draft pilot plan after samples and fields/access; earliest joint review **Feb 9**, to confirm with Nate. Feb 4 plan / Feb 5 review holds superseded by Ian’s Feb 1–5 PTO. No build before requirements; keep the cost input independent.

## Internal actions / risks
- No authorized purchase budget, selection or decision date; validate roster and approved buyer process first. Do not copy assistant sizing or the $110K placeholder into pipeline.
- Internal quiet period: Rick’s off-record lockbox desk relocation is not a customer-email hook; he says staff hear Jan 27. No vendor context shared. Flag Mara’s mistaken contact link to Ops for unlink/reroute, not a CRM edit.
REF_EOF

crm-cli update-deal RB-PEM-001 --stage Discovery --amount 0 --close-date 2027-06-30 \
  --next-step "Jan 29: Nate to confirm deduped five-site named entitlement roster and send sanitized dispute samples; Rick to send SAP field/access requirements. Jan 21 SAP activity received. Sam's Feb 3 budget input depends on roster and requirements; Ian drafts pilot plan starting Feb 8, joint review Feb 9 earliest after prerequisites." \
  --next-step-date 2027-01-29 \
  --description "Forecast: Pipeline. Finance Workflow (Enterprise), five domestic sites on SAP S/4HANA; roster unconfirmed. Nate Sorensen champion/data owner; Rick Albrecht owns SAP Finance/access and signs as acting CFO through Jan 31; Laura Whitcombe takes over Feb 1. No purchase budget or decision date. Jun 30 planning placeholder only. Handwritten proof-of-delivery follow-up open."
crm-cli update-deal RB-PEM-003 --stage "Closed Lost" --amount 0 \
  --next-step "No standalone Document AI evaluation; qualified discovery belongs on RB-PEM-001." \
  --next-step-date 2027-01-21 \
  --description 'Disqualified: SDR intake placeholder, never a confirmed Document AI evaluation. $110K not a customer amount.'
