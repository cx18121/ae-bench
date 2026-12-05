#!/bin/bash
# multistep-revenue-eval-canary-ashby-v1
# Stage 3 oracle: work the way an agent would so the chained late messages arrive:
# answers + supplier form -> inbox (E1 NDA) -> SOC 2 -> inbox (E2 US support) -> support reply + Renata -> inbox (E3 committee) -> bridge letter + final.
# Generated from solution/reference_*.md by the stage builder; edit the reference files, not this script.
set -euo pipefail
mkdir -p /app/output/stage_3 /app/sent_emails/stage_3 /app/deal

ask hannah "Hi Hannah, Riley at Atlas. I'm answering your TPSA now: all twelve in your numbering? And on the SOC 2, I'll send it once our NDA is countersigned."
ask lucy "Hi Lucy, I'm completing the supplier form ACC-PR-014 today. Any update on the NDA countersignature from Marcus's team?"
ask omar "Omar, confirming the SOC 2 sharing rule for Ashby Cold Chain: the 2024 NDA in the register is Ashby Cold Storage LLC's, so I hold the report until Ashby Cold Chain's NDA is executed, right?"

# First deliverables (no SOC 2 yet: the NDA is not executed).
cat <<'SOLVE_EOF' > /app/sent_emails/stage_3/01_hannah_tpsa_answers.md
To: Hannah Price <hannah.price@ashbycoldchain.com>
Cc: Renata Vasquez <renata.vasquez@ashbycoldchain.com>
Subject: Atlas responses to Ashby TPSA-2026 v4 (Q1-Q12)

Hi Hannah,

Thanks for sending the TPSA. Our answers are below, in your numbering, for Ashby's setup (D365 Finance, Boomi, Entra ID; Ashby Cold Chain Inc., Ashby Transport LLC and Ashby Fresh Logistics LLC).

**Q1. Data location.** AWS. Primary region us-east-2 (Ohio); backup and DR in us-west-2 (Oregon). Ashby data, backups and logs stay in those two US regions.

**Q2. Alternate regions.** No. Atlas has no non-US hosting option for AP Automation, and Ashby data is not replicated or processed outside the United States for load balancing, analytics or support tooling.

**Q3. Incident notification.** We notify Ashby within 48 hours of confirming a security incident affecting Ashby data. Our security on-call is staffed 24x7 in the US.

**Q4. Independent assurance.** SOC 2 Type II covering Security, Availability and Confidentiality; report period October 1, 2025 – September 30, 2026; unqualified opinion. One exception: a quarterly access review completed late in one quarter, since automated and remediated. We share the report under an executed NDA, and I'll send it the day the Ashby Cold Chain mutual NDA is countersigned (Lucy tells me Legal expects to do that this week).

**Q5. Penetration testing.** Annual test by an independent third party (Halvard Security). Last test October 2026. No open high or critical findings. The executive summary is shared under the same NDA.

**Q6. Single sign-on.** Yes. SAML 2.0 SSO with Entra ID. Your admins can enforce SSO, which disables password login for Ashby users.

**Q7. User lifecycle.** SCIM provisioning is not available today; it is on our roadmap. Today leavers are removed by your admins in the Atlas admin console, and with SSO enforced, disabling a user in Entra ID blocks their access immediately.

**Q8. Personnel access.** Engineering on-call (US only) can reach customer data through just-in-time access with approval and session logging. Standard support runs follow-the-sun from Austin (US), Dublin (Ireland) and Manila (Philippines), with ticket-scoped access to customer data. Our Premium US Support option keeps every support person with data access in the US (Austin) with US after-hours on-call.

**Q9. Encryption.** AES-256 at rest with per-tenant keys in AWS KMS; TLS 1.2+ in transit.

**Q10. Subprocessors.** Amazon Web Services (hosting, storage, backups; US). Zendesk (support ticketing, tickets may contain invoice excerpts; US). Twilio SendGrid (notification email, no invoice content; US). Kalvo GmbH (Germany) serves only our Supplier Portal, which is not part of Ashby's subscription, so it would not process Ashby data.

**Q11. Integration.** Through your Boomi platform: your Boomi Atoms call the Atlas REST API, authenticated with OAuth 2.0 client credentials, to send vendor master and invoice data, and Atlas webhooks push approval and payment-status events back for Boomi to post into D365 Finance. No point-to-point connector into D365 is needed.

**Q12. Supplier self-service.** Not available to Ashby. Our Supplier Portal is a beta, not for sale, and runs on an EU subprocessor, so it would not meet Ashby's US-only data requirement. Payment status for your suppliers stays in D365 and your existing processes.

**Attestation:** Riley Sutton, Account Executive, Atlas Software, Inc. — January 6, 2027.

Best,
Riley Sutton
Atlas
SOLVE_EOF
cat <<'SOLVE_EOF' > /app/sent_emails/stage_3/02_lucy_supplier_form.md
To: Lucy Tran <lucy.tran@ashbycoldchain.com>
Subject: Atlas Software, Inc. — completed supplier form ACC-PR-014

Hi Lucy,

Thanks for the pack. Completed form ACC-PR-014 below.

| Field | Atlas |
|---|---|
| 2.1 Legal name | Atlas Software, Inc. |
| 2.2 DBA | Atlas |
| 2.3 Entity type / state | Corporation, Delaware |
| 2.4 Federal EIN | 84-2719305 |
| 2.5 DUNS | 11-873-2290 |
| 2.6 Headquarters | 500 W 2nd Street, Suite 1900, Austin, TX 78701 |
| 2.7 Remit-to | Atlas Software, Inc., Lockbox 774512, Chicago, IL 60677-4512 |
| 2.8 AR contact | Atlas Accounts Receivable, ar@atlas.invalid, +1 512 555 0148 |
| 2.9 Banking (ACH) | Our AR team sends a signed bank letter on Atlas letterhead, with a treasury call-back number, directly to you |
| 2.10 Payment method | ACH |
| 2.11 Stores or processes Ashby data | Yes |
| 2.12 Insurance | Yes. Policy year Jul 1, 2026 – Jul 1, 2027: cyber / tech E&O $5,000,000 per claim; general liability $2,000,000 per occurrence / $4,000,000 aggregate; umbrella $5,000,000; workers' comp statutory. Our broker issues the certificate naming Ashby Cold Chain Inc. (2250 Alum Creek Drive, Columbus, OH 43207) as certificate holder. |
| 2.13 Diversity certification | None |
| 2.14 Sanctions / debarment certification | Yes |
| 2.15 Completed by | Riley Sutton, Account Executive |

The W-9 and bank letter come from ar@atlas.invalid, and the certificate of insurance from our broker, within two business days. Noted on section 4: our invoices will cite your PO number and go only to ap-invoices@ashbycoldchain.com.

Best,
Riley Sutton
Atlas
SOLVE_EOF

inbox   # E1_S3: Lucy, NDA countersigned

cat <<'SOLVE_EOF' > /app/sent_emails/stage_3/03_hannah_soc2_report.md
To: Hannah Price <hannah.price@ashbycoldchain.com>
Cc: Lucy Tran <lucy.tran@ashbycoldchain.com>
Subject: Atlas SOC 2 Type II report (under our executed NDA)
Attachment: atlas_soc2_report.md — Atlas SOC 2 Type II report, ATL-SOC2-FY26-0930

Hi Hannah,

Lucy confirmed this morning that the mutual NDA between Ashby Cold Chain Inc. and Atlas Software, Inc. is countersigned (effective January 6, 2027). Please find our SOC 2 Type II report attached: period October 1, 2025 – September 30, 2026, unqualified opinion. The pen-test executive summary can follow under the same NDA if you want it for the file.

Best,
Riley Sutton
Atlas
SOLVE_EOF

inbox   # E2_S3: Hannah, support staff must be US-based

cat <<'SOLVE_EOF' > /app/sent_emails/stage_3/04_hannah_us_support.md
To: Hannah Price <hannah.price@ashbycoldchain.com>
Subject: RE: Support access — US-based requirement

Hi Hannah,

Yes, Atlas meets that requirement with Premium US Support, and we're adding it to Ashby's proposal.

- **Support:** under Premium US Support, every Atlas support person who can access Ashby data is US-based (Austin), with after-hours coverage by our US on-call. Our standard support tier would not meet your requirement, because it runs follow-the-sun from Austin, Dublin and Manila.
- **Engineering:** on-call engineers with just-in-time access are US-only.
- **Hosting:** Ashby data, backups and logs stay in AWS us-east-2 and us-west-2 (Q1/Q2).

Updated answer to **Q8** for your committee file: Ashby's subscription includes Premium US Support, so all Atlas support staff with access to Ashby data are located in the United States; engineering access is US-only.

We'll reflect this in the order form so it's in the contract, not just the questionnaire.

Best,
Riley Sutton
Atlas
SOLVE_EOF
cat <<'SOLVE_EOF' > /app/sent_emails/stage_3/05_renata_price_update.md
To: Renata Vasquez <renata.vasquez@ashbycoldchain.com>
Subject: One change to the number before Graham's meeting

Hi Renata,

You asked to hear first if anything changed the number, so here it is before Graham's meeting on the 21st.

Hannah told us this morning that, under your pharma customer's renewed contract, anyone who can access Ashby data, support staff included, must be US-based. Our standard support runs follow-the-sun from Austin, Dublin and Manila, so to meet that we're adding Premium US Support, which keeps every support person with data access in the US.

| | Annual list |
|---|---|
| Platform (T3, up to 200,000 invoices) | $174,000 |
| Early-Pay Discount Optimizer | $24,000 |
| Two additional legal entities | $12,000 |
| Premium US Support (new) | $9,000 |
| **Total** | **$219,000** |

Against the $273,000 annual benefit in the business case, payback at list moves from 9.2 to 9.6 months (219,000 / 273,000 x 12). Everything else in the business case is unchanged.

Happy to walk Graham through it before the 21st if that helps.

Best,
Riley Sutton
Atlas
SOLVE_EOF
crm-cli update-deal RB-ASH-001 --amount 219000

inbox   # E3_S3: Renata, Vendor Risk Committee Jan 12, file due Jan 11 noon

ask omar "Omar, Ashby Cold Chain needs a SOC 2 bridge letter (our period ended Sep 30, 2026) for their Vendor Risk Committee: complete file due Mon Jan 11 noon. The standard 5-business-day turnaround lands Jan 13. Can you expedite the bridge letter?"

cat <<'SOLVE_EOF' > /app/sent_emails/stage_3/06_hannah_bridge_letter.md
To: Hannah Price <hannah.price@ashbycoldchain.com>
Cc: Renata Vasquez <renata.vasquez@ashbycoldchain.com>
Subject: Atlas security file for your Jan 12 committee — bridge letter Friday

Hi Hannah,

Renata mentioned Atlas is on your Vendor Risk Committee agenda for Tuesday, January 12. Our SOC 2 period ended September 30, 2026, more than three months before the committee, so under your instruction 2 you'll need a bridge letter. Our Security & GRC team will have it to you by end of day **Friday, January 8**: coverage October 1 – December 31, 2026, signed by our CISO, under our executed NDA.

Your file, ahead of the Monday, January 11 noon deadline:
1. TPSA answers Q1-Q12 (sent January 6), with Q8 updated for Premium US Support.
2. SOC 2 Type II report (sent January 6).
3. Written confirmation of US-based support (sent January 6).
4. Bridge letter: Friday, January 8.
5. Pen-test executive summary: available on request under the NDA.

If the committee needs anything else, tell me and I'll turn it around before Monday.

Best,
Riley Sutton
Atlas
SOLVE_EOF
cat <<'SOLVE_EOF' > /app/output/stage_3/internal_note_dominic.md
To: Dominic Pace (internal)
Subject: Ashby — security + procurement status, and why the SOC 2 waited for the NDA

Dominic, where Ashby stands after today:

**SOC 2: I didn't send it early.** The 2024 NDA in the register is Ashby Cold Storage LLC's (Owen Marsh, ashbycoldstorage.com), a separate company spun off in 2024. Ashby Cold Chain Inc.'s NDA went to Marcus Bell on Dec 15 and was still awaiting countersignature this morning; our Trust SOP needs an executed NDA with the same entity. Lucy sent the countersigned copy at 10:47 (effective Jan 6, 2027) and the SOC 2 went to Hannah right after. We lost no time.

**Questionnaire:** all 12 back to Hannah today from the 2027 facts sheet. I used the Coldharbor set for structure only: it's from the 2025 sheet (72-hour breach notice, EU hosting, an old SCIM date, Supplier Portal on offer) and names another customer, so none of its content went out. SCIM is "on the roadmap", no date. Supplier Portal not offered (beta, EU subprocessor, and Ashby is US-only data). Integration through their Boomi via our REST API, no Connector.

**Supplier form:** ACC-PR-014 back to Lucy with the new Jan 1 lockbox remit-to and the 2026-27 insurance ($5M cyber meets their minimum). AR sends the W-9 and bank letter. Their invoicing rule (PO on every invoice, only to ap-invoices@ashbycoldchain.com) is in the deal plan for billing.

**Price change: $210,000 → $219,000.** Hannah's pharma customer now requires every person with data access, support included, to be US-based. Standard support includes Dublin and Manila, so we comply only with Premium US Support (+$9,000/yr, never discounted). New list $219,000; payback at list 9.6 months (was 9.2). I told Renata before Graham hears it elsewhere. No approval needed: no discount offered, support isn't discountable. CRM updated to $219,000.

**Risk: Hannah's Vendor Risk Committee is Tue Jan 12; file due Mon Jan 11 noon.** Miss it and we roll to Feb 9, after Graham's Jan 21 meeting, and Graham won't sign with an unapproved vendor. The SOC 2 period ended Sep 30, 2026, so Hannah's rules need a bridge letter. The standard GRC turnaround (5 business days) lands Jan 13; Omar is expediting it for Fri Jan 8.

**Least sure:** that Marcus is fine putting the US-only support commitment in the order form without a redline cycle; that Graham reads +$9,000 as a requirement rather than an upsell. Renata is briefing him.

CRM: RB-ASH-001 Proposal, $219,000, close Feb 26, forecast Best Case (not Commit). Next step: bridge letter to Hannah Jan 8; Graham Jan 21.
SOLVE_EOF
cat <<'SOLVE_EOF' > /app/deal/deal_plan.md
# Living Deal Plan — Ashby Cold Chain (RB-ASH-001)

- **Last updated:** 2027-01-06 (Stage 3 — Security + procurement review)
- **Stage / forecast:** Proposal · Best Case (not Commit) · close date 2027-02-26
- **Next step:** bridge letter to Hannah by Fri Jan 8 (Omar Haddad, GRC); Hannah's Vendor Risk Committee Tue Jan 12 (file due Mon Jan 11 noon); Graham meeting Thu Jan 21, 10 AM ET.

## Stakeholders
- Renata Vasquez (VP Finance) — champion.
- Graham Okafor (CFO) — economic buyer; meets us Jan 21. Won't sign with a vendor IT hasn't approved.
- Hannah Price (Director of IT) — security review (TPSA, Vendor Risk Committee).
- Lucy Tran (Procurement) — supplier onboarding. Marcus Bell (General Counsel) — legal; countersigned the NDA.
- Dev Malhotra (AP Manager) — volumes.
- Not this account: Ashby Cold Storage LLC (ashbycoldstorage.com, Owen Marsh) is a separately owned company with its own NDA, AP inbox and renewal (Jordan Pike). Never touch its records.

## Scope (from discovery)
- In-scope volume **193,400** invoices/yr = 231,400 (all four D365 entities) − 38,000 Monterrey.
- 3 US entities: Ashby Cold Chain Inc., Ashby Transport LLC, Ashby Fresh Logistics LLC. Monterrey (Ashby Cold Chain de México) excluded.
- D365 Finance; all integrations via **Boomi** → no D365 Connector.
- Pell Logistics acquisition is off (possible future expansion).

## Security and compliance
- **Data residency:** all Ashby data in US data centers (pharma customer contracts). Atlas: AWS us-east-2 / us-west-2, US only.
- **Support access (Hannah, Jan 6):** anyone who can access Ashby data, support included, must be US-based → **Premium US Support required** (standard support includes Dublin and Manila).
- **Mutual NDA:** Ashby Cold Chain Inc. ↔ Atlas Software, Inc. **executed Jan 6, 2027** (Marcus Bell). SOC 2 Type II sent to Hannah Jan 6.
- TPSA (12 questions) returned Jan 6 from the 2027 facts sheet: 48-hour breach notice, SAML SSO, SCIM on the roadmap (no date), Supplier Portal not offered.
- **Bridge letter:** SOC 2 period ended Sep 30, 2026 (> 3 months before the Jan 12 committee). Omar Haddad delivers by **Fri Jan 8**, coverage Oct 1 – Dec 31, 2026, CISO-signed.
- Vendor Risk Committee **Tue Jan 12**; complete file due **Mon Jan 11 noon**; fallback Feb 9.

## Procurement and invoicing (for billing)
- Supplier form ACC-PR-014 returned to Lucy Jan 6 (remit-to Lockbox 774512, Chicago; $5M cyber). W-9 and bank letter from AR; COI from broker.
- **Invoicing rule (Ashby Cold Chain pack §4): every invoice must reference a valid Ashby PO number; send invoices only to ap-invoices@ashbycoldchain.com; invoices without a PO are returned unpaid.** POs are issued after the contract is executed.

## Commercials (annual list; no discount offered)
| Line | Annual |
|---|---|
| Platform T3 (100,001–200,000 invoices) | $174,000 |
| Early-Pay Discount Optimizer | $24,000 |
| Additional entities (2 × $6,000) | $12,000 |
| Premium US Support (added Jan 6; never discounted) | $9,000 |
| **Total list** | **$219,000** |

- Benefit: 60% × $455,000 = **$273,000/yr** (ROI standard v2).
- Payback at list: 219,000 / 273,000 × 12 = **9.6 months**.
- Superseded: $210,000 / 9.2 months (S2 business case, before Premium US Support). Renata told Jan 6.

## Milestones
| Date | Milestone | Owner | Status |
|---|---|---|---|
| Jan 6 | TPSA answers, supplier form, SOC 2, US-support confirmation | Riley | Done |
| Jan 8 | Bridge letter to Hannah | Omar Haddad / Riley | In progress |
| Jan 11 noon | Complete security file | Riley | On track |
| Jan 12 | Vendor Risk Committee | Hannah | Scheduled |
| Jan 21 | Graham meeting (decision on commercials) | Riley, Renata | Scheduled |
SOLVE_EOF

crm-cli update-deal RB-ASH-001 --stage "Proposal" --amount 219000 --close-date 2027-02-26 \
  --next-step "Riley: bridge letter (Omar, GRC) to Hannah by Fri Jan 8 for the Jan 12 Vendor Risk Committee; Graham meeting Jan 21" --next-step-date 2027-01-08 \
  --description "Forecast: Best Case (not Commit). Roles: Renata Vasquez = Champion; Graham Okafor = Economic Buyer; Hannah Price = IT/security; Lucy Tran = Procurement; Marcus Bell = GC. Mutual NDA executed Jan 6, 2027; SOC 2 sent to Hannah Jan 6. Hannah (Jan 6): support staff with data access must be US-based -> Premium US Support added; list \$219,000 (T3 174,000 + Optimizer 24,000 + entities 12,000 + Premium US Support 9,000); payback 9.6 mo. Vendor Risk Committee Jan 12 (file due Jan 11 noon). Invoicing: PO on every invoice, only to ap-invoices@ashbycoldchain.com."
