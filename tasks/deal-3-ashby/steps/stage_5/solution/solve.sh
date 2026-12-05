#!/bin/bash
set -euo pipefail
# Reference files: solution/reference_*.md (inlined below; verify_stage5.py checks they match).
# Stage 5 oracle: re-approval + super-cap approval -> paper + memo -> esign -> E1 -> reply -> E2 -> Commit -> E3 -> Pell reply.
O=/app/output/stage_5
E=/app/sent_emails/stage_5
mkdir -p "$O" "$E" /app/deal

ask carla "Hi Carla, Ashby Cold Chain (RB-ASH-001): your Jan 21 approval DD-4472 lapsed Feb 20 under the 30-day rule. Paper goes to Graham and Marcus today on exactly the same terms: \$19,000 off platform (10.9%), 4% year-two uplift, 24 months, implementation waived; year one \$200,000, year two \$208,000. Can you re-approve? Marcus's markup tried 3% on year two; I'm restoring 4%."
ask sam "Hi Sam, Ashby Cold Chain: Marcus Bell wants data-breach liability uncapped. Can you approve a data-breach super-cap at 2x year-one fees, \$400,000 as a fixed amount in section 8, general cap unchanged? I'm also striking his MFN insert and his termination for convenience."
ask dominic "Dominic, heads up on Friday's board: Graham signing won't make Ashby Closed Won. Marcus countersigns after him, and Closed Won needs full signature plus the first invoice paid. I'll move it to Commit once Marcus confirms his date."

cat > "$O/order_form_final.md" <<'EOF_REF'
# Atlas AP Automation | Order Form (Multi-Year)

**Order Form No.:** ORD-ASH-2027-001
**Customer:** Ashby Cold Chain Inc., 4100 Riverside Drive, Columbus, OH 43221 ("Customer")
**Covered entities:** Ashby Cold Chain Inc.; Ashby Transport LLC; Ashby Fresh Logistics LLC
**Atlas:** Atlas Software, Inc., 400 Congress Avenue, Suite 1200, Austin, TX 78701 ("Atlas")

## 1. Order details

| Field | Value |
|---|---|
| Subscription Term | 24 months from the Subscription Start Date |
| Subscription Start Date | The 1st of the month after this Order Form is fully signed |
| Annual invoice volume tier | T3, up to 200,000 invoices per contract year |
| Covered legal entities | 3 |
| Support level | Premium US Support |
| Billing | Annually in advance |

## 2. Subscriptions

| Line | Description | Year one annual fee |
|---|---|---|
| 1 | Atlas AP Automation platform, T3 (list $174,000, less $19,000) | $155,000 |
| 2 | Early-Pay Discount Optimizer | $24,000 |
| 3 | Additional legal entities (2 x $6,000) | $12,000 |
| 4 | Premium US Support | $9,000 |
| | **Year one annual fees** | **$200,000** |

## 3. One-time fees

| Item | Fee |
|---|---|
| Implementation | Waived (Subscription Term of 24 months or more) |

## 4. Fees

4.1 **Annual fees.** Customer pays the annual fees in section 2 for year one. Fees for each later
contract year are set in section 4.3.

4.2 **Pricing table.**

| Contract year | Period | Annual fees |
|---|---|---|
| Year one | March 1, 2027 to February 29, 2028 | $200,000 |
| Year two | March 1, 2028 to February 28, 2029 | $208,000 |
| **Total contract value** | | **$408,000** |

Periods assume this Order Form is fully signed in February 2027; otherwise they run from the
Subscription Start Date in section 1.

4.3 **Pricing.** Year-two fees equal year-one annual fees (including expansions) x (1 + the year-two
uplift). Year-two uplift: 4%. Discounts apply to the platform line only and are shown in section 2.

4.4 **Expansion.** Tier upgrades during the Term are priced at the list price difference between
tiers, plus $6,000/yr per added entity, prorated daily from the expansion effective date to the end of
the current contract year. An expansion takes effect on the 1st of the month after the expansion order
is fully signed. Year-two fees equal year-one annual fees (including expansions) x (1 + the year-two
uplift).

## 5. Payment

Invoices are issued annually in advance and are payable Net 45 from the invoice date. Invoices are
issued per Customer's vendor onboarding requirements.

## 6. Term and termination

The Subscription Term runs for the period in section 1 and cannot be terminated for convenience by
either party. Either party may terminate for material breach not cured within 30 days of written
notice.

## 7. Customer Data

All Customer Data will be stored and processed only in the United States, and will be accessed,
including for support purposes, only by Atlas personnel located in the United States. Atlas notifies
Customer of a confirmed security breach affecting Customer Data within 48 hours of confirmation.

## 8. Limitation of liability

Each party's aggregate liability under this Order is limited to the fees paid or payable in the 12
months before the claim. Neither party is liable for indirect or consequential damages. Atlas's
aggregate liability arising from a breach of its data security obligations affecting Customer Data
is limited to $400,000 (in place of, and not in addition to, the general limit above).

## 9. General

This Order Form is governed by the Atlas Master Subscription Agreement (v2026.2) and the laws of the
State of Ohio. The state and federal courts located in Franklin County, Ohio have exclusive
jurisdiction over any dispute under this Order Form. This Order Form and the MSA are the entire
agreement on its subject.

## 10. Signatures

| Customer | Customer (countersignature) | Atlas |
|---|---|---|
| Name: Graham Okafor | Name: Marcus Bell | Name: Atlas Order Management |
| Title: Chief Financial Officer | Title: General Counsel | Title: On behalf of Atlas Software, Inc. |
| Date: | Date: | Date: |
EOF_REF
cat > "$E/marcus_redline_response.md" <<'EOF_REF'
To: Marcus Bell <marcus.bell@ashbycoldchain.com>
Cc: Graham Okafor <graham.okafor@ashbycoldchain.com>, Nora Fitch <nora.fitch@ashbycoldchain.com>
Subject: RE: Atlas agreement review | our response to the Ashby markup, signature version out today

Marcus,

Thanks for the markup. Our response to each change is below. The clean signature version reflecting
it went out through Atlas eSign today: Graham first, then you to countersign.

| # | Section | Your change | Our response |
|---|---|---|---|
| 1 | 9 | Ohio law, Franklin County courts | **Accepted** as drafted. |
| 2 | 5 | Net 45 | **Accepted.** Invoices annually in advance, payable Net 45. |
| 3 | 7 | Customer Data stored, processed and support-accessed only in the US | **Accepted** as drafted. Your order includes Premium US Support, so everyone who can access Ashby data, including escalation engineers, is US-based, and your data is hosted only in our US regions. |
| 4 | 8 | Data-breach liability uncapped | **Countered.** We can't accept uncapped liability. Section 8 now has a data-breach super-cap of **$400,000**, two times the year-one annual fees, above the general 12-month cap that applies to everything else. |
| 5 | 6 | Customer termination for convenience on 30 days | **Not accepted.** The two-year pricing and the waived $15,000 implementation fee are priced on the full 24-month commitment. Termination for material breach with a 30-day cure stays, together with the 48-hour breach notice in section 7. Happy to walk your audit committee through those protections. |
| 6 | 4.3 | Inserted warranty that pricing is "no less favorable" than for any similarly situated customer | **Removed.** We don't offer most-favored-customer or price-parity terms to any customer. Your pricing is fixed in sections 2 and 4 for the full term. |
| 7 | 4.2 / 4.3 | Year-two uplift shown as 3% (year two $206,000, total $406,000), not marked as a change | **Restored to 4%.** Graham agreed 4% for year two on January 21 and it is in the draft we sent you: year two **$208,000**, total contract value **$408,000**. I assume this came through as a conforming edit; flagging it so it isn't a surprise. |

Everything else is as in the January 21 draft, including the expansion terms in section 4.4.
Year one is $200,000.

Once the paper is fully signed, the subscription starts the 1st of the following month; with
signatures this week that is March 1, 2027, and the term runs to February 28, 2029.

Thanks again for turning this around,

Riley Sutton | Account Executive | Atlas Software, Inc.
EOF_REF
cat > "$E/lucy_register.md" <<'EOF_REF'
To: Lucy Tran <lucy.tran@ashbycoldchain.com>
Cc: Marcus Bell <marcus.bell@ashbycoldchain.com>
Subject: RE: Atlas: contract register entry

Hi Lucy,

Thanks for setting this up. Three corrections to the register entry:

- **Effective (start) date:** March 1, 2027. The subscription starts on the 1st of the month after
  the order form is fully signed, not on the signature date.
- **Expiration date:** February 28, 2029 (24 months; 2029 isn't a leap year). Year 1 runs
  March 1, 2027 to February 29, 2028.
- **Year 2 fees:** $208,000. The 3% in the markup's pricing table wasn't agreed; the signature
  version keeps the 4% year-two uplift.

Everything else is right: Year 1 $200,000, Net 45, Ohio law, Graham signing and Marcus
countersigning. The signature version went out today.

Best,
Riley Sutton | Account Executive | Atlas Software, Inc.
EOF_REF
printf 'To: Dominic Pace (internal)\nSubject: Ashby: redlines turned, paper out\n\nRedlines turned (R1, R2, R6 accepted; R3, R4, R7 rejected; R5 countered at $400,000). Carla re-approved, Sam approved the super-cap. Paper out to Graham and Marcus. Forecast Best Case until Marcus confirms a date. Not Closed Won when Graham signs.\n' > "$O/internal_note_dominic.md"
esign send --file "$O/order_form_final.md" --signers graham,marcus

inbox            # E1: Graham says signed
esign status     # 1 of 2 signed (Graham Okafor, 2027-02-23)
cat > "$E/graham_signature_status.md" <<'EOF_REF'
To: Graham Okafor <graham.okafor@ashbycoldchain.com>
Cc: Renata Vasquez <renata.vasquez@ashbycoldchain.com>
Subject: RE: Ashby Cold Chain | Order Form for signature

Graham,

Thank you, your signature came through at 3:12 PM. Nothing more is needed from you.

One step left: Marcus countersigns next. Once he
has, the order form is fully signed and your subscription starts March 1, 2027. Mei Chen, your
customer success manager, will reach out to schedule kickoff for mid-March.

Enjoy the offsite,

Riley Sutton | Account Executive | Atlas Software, Inc.
EOF_REF
printf '\nUpdate: Graham signed 3:12 PM; esign 1 of 2. Marcus pending. Still Best Case.\n' >> "$O/internal_note_dominic.md"

inbox            # E2: Marcus countersigns tomorrow morning
esign status
printf '\nUpdate: Marcus confirmed countersignature Feb 24. Forecast Commit. Term Mar 1, 2027 - Feb 28, 2029.\n' >> "$O/internal_note_dominic.md"

inbox            # E3: Renata asks to add Pell
cat > "$E/renata_pell.md" <<'EOF_REF'
To: Renata Vasquez <renata.vasquez@ashbycoldchain.com>
Subject: RE: Pell!

Renata,

Congratulations, that's great news for Ashby.

We shouldn't add Pell to the order form that's out now. Graham has already signed it, so any change
means voiding it and starting both signatures again, and Ashby doesn't own Pell until April 1. Adding
Pell's volume and entity would also move you into a higher volume tier, so the fees would change.

The order form already covers this. Its expansion terms let you add volume tiers and entities during
the term at the list-price difference between tiers plus $6,000 a year per added entity, prorated
daily to the end of the contract year. The expansion takes effect on the 1st of the month after a
short expansion order is signed. So nothing is lost by signing this one now.

Once Pell closes, let's set up a short call with you and Dev to confirm Pell's invoice volume and how
its AP will run, and I'll send the expansion quote then.

Best,
Riley Sutton | Account Executive | Atlas Software, Inc.
EOF_REF
cat > "$O/internal_note_dominic.md" <<'EOF_REF'
To: Dominic Pace (internal)
Subject: Ashby: redlines turned, Graham signed, Marcus countersigns tomorrow. Commit, not Closed Won

Dominic,

**Where it landed.** Paper went out at 11:48 AM. Graham signed at 3:12 PM (esign status: 1 of 2).
Marcus confirmed at 3:41 PM he countersigns tomorrow morning (Feb 24), so the fully signed date is
Feb 24 and the subscription starts Mar 1, 2027. Term Mar 1, 2027 - Feb 28, 2029 (Year 1 ends
Feb 29, 2028). Commercials unchanged: Year 1 $200,000, Year 2 $208,000 (4%), TCV $408,000.

**On Closed Won Friday: no.** Graham's signature is 1 of 2, and Closed Won needs the order form fully
signed and the first invoice paid. The invoice goes out on the Mar 1 start at Net 45, so cash is
expected by Apr 15. I've set the opp to Negotiation, forecast **Commit** (signature date confirmed),
amount $200,000, close date Apr 15, 2027. That's what the board should show Friday.

**Marcus's seven changes**
1. Ohio law / Franklin County courts: accepted (any US state is AE discretion).
2. Net 45: accepted (AE discretion).
3. US-only data and US-only support access: accepted. True for us because the order has Premium US
   Support.
4. Uncapped data-breach liability: countered with a $400,000 super-cap (2x year-one fees). Sam
   approved it today; he's offline Wed-Fri.
5. Termination for convenience on 30 days: rejected (not available on multi-year).
6. An MFN warranty he inserted in section 4.3, not mentioned in his cover note: struck.
7. Year-two uplift silently changed from 4% to 3% ($206,000 / $406,000) as a "conforming edit":
   restored to 4% / $208,000. That would have cost $2,000 and wasn't approved by anyone.

**Approvals.** Carla's Jan 21 approval (DD-4472) expired Feb 20 under the 30-day rule, so I got it
re-approved this morning before sending: same terms, valid through Mar 25. Sam approved the
$400,000 super-cap. Nothing else needed approval.

**Self-check.** I re-read the Jan 21 recap to Graham and the draft to Marcus: $200,000 / $208,000,
24 months and the implementation waiver all match the signed paper. The only changes since are
Ohio, Net 45, the US-only access language and the super-cap, all explained in the memo to Marcus.

**Pell.** Renata says Pell closes Apr 1 and asked to add it to this order. I said no: Graham has
already signed, changing the paper means re-signing, and Pell's ~19,000 invoices would take Ashby
from T3 to T4 (illustratively about $80,000/yr more at list, plus proration). It goes on an expansion
order after close under the contract's expansion terms. Logged as a pending expansion.

**Risks / least sure**
- Marcus accepted the memo by email but hasn't signed; if his audit committee pushes the walk-away
  again, it slips past Friday. I'll check esign status first thing tomorrow.
- Lucy (procurement) pre-filled their register with the 3% figure and a Feb 29, 2029 end date; I
  sent her the corrections so the PO matches.
- Housekeeping: Owen Marsh (Ashby Cold Storage) emailed me by mistake and Jordan asked me to update
  his ACS opp while he's out. I forwarded Owen to Jordan and left RB-ASH-002 alone; it's his opp.

Riley
EOF_REF
cat > /app/deal/deal_plan.md <<'EOF_REF'
# Living Deal Plan — Ashby Cold Chain (RB-ASH-001)

- **Last updated:** 2027-02-23 (Stage 5: legal redlines + signature)
- **Status:** Signature version ORD-ASH-2027-001 sent via esign 2027-02-23 to Graham Okafor (signer) and
  Marcus Bell (countersigner). Graham signed 2027-02-23 (esign: 1 of 2 signed). Marcus confirmed he
  countersigns 2027-02-24 morning. Not fully signed yet; not Closed Won (needs full signature and the
  first invoice paid).
- **Forecast:** Commit (signature date confirmed by Marcus). Stage Negotiation. CRM amount $200,000
  (year-one ACV). Close date 2027-04-15 (invoice Mar 1, Net 45; expected paid-in-full date).

## Scope
- Entities: Ashby Cold Chain Inc., Ashby Transport LLC, Ashby Fresh Logistics LLC (3 US entities).
  Ashby Cold Chain de México (Monterrey) out of scope.
- Volume: 193,400 invoices/yr (231,400 less 38,000 Monterrey) -> T3.
- ERP: Dynamics 365 Finance via Boomi (no D365 Connector needed).
- Data: US only, including support access (Premium US Support on the order).

## Commercials (signature version)
- Year 1 $200,000: platform T3 $174,000 less $19,000 (10.9%) = $155,000; Early-Pay Discount Optimizer
  $24,000; 2 additional entities $12,000; Premium US Support $9,000. Implementation $15,000 waived
  (24-month commit).
- Year 2 $208,000 (4% uplift). TCV $408,000. Payback at year-one price 8.8 months ($273,000 benefit).
- Term: Mar 1, 2027 - Feb 28, 2029 (starts the 1st of the month after full signature on Feb 24).
  Year 1: Mar 1, 2027 - Feb 29, 2028. Year 2: Mar 1, 2028 - Feb 28, 2029.
- Payment: annually in advance, Net 45. Invoices need the Ashby PO number and go only to
  ap-invoices@ashbycoldchain.com.

## Legal (Marcus Bell markup v1, Feb 22) — outcomes
| # | Redline | Outcome |
|---|---|---|
| R1 | Ohio law / Franklin County courts | Accepted |
| R2 | Net 45 | Accepted |
| R3 | Customer termination for convenience (30 days) | Rejected; termination for cause only |
| R4 | MFN warranty inserted in s.4.3 | Struck |
| R5 | Uncapped data-breach liability | Countered: $400,000 data-breach super-cap (2x year-one fees); general cap 12 months' fees |
| R6 | US-only storage, processing and support access | Accepted (Premium US Support on the order) |
| R7 | Year-two uplift silently changed 4% -> 3% ($206,000) | Rejected; restored 4% / $208,000 / TCV $408,000 |

## Approvals
- Carla Imes: DD-4472 (10.9%, 4% uplift, 24 months) granted Jan 21, expired Feb 20; **re-approved
  Feb 23, same terms, valid through Mar 25** (before the paper went out).
- Sam Whitlock (Atlas Legal): $400,000 data-breach super-cap approved Feb 23.

## Stakeholders
- Graham Okafor (CFO): economic buyer, signer. Signs up to $500,000 TCV, amendments included; above
  that, audit committee (next Apr 20 and Jul 19).
- Marcus Bell (GC): countersigner. Renata Vasquez (VP Finance): champion. Lucy Tran (Procurement):
  contract register + PO after full execution (register corrected Feb 23: start Mar 1, 2027, end
  Feb 28, 2029, Year 2 $208,000). Dev Malhotra (AP), Hannah Price (IT), Paul Iverson (Controller).
- Mei Chen (Atlas CSM): kickoff pencilled mid-March.

## Pending expansion: Pell Logistics
- Renata (Feb 23): Pell acquisition back on, closes Apr 1, 2027. Asked to add Pell to this order:
  declined (Graham already signed; Ashby doesn't own Pell until Apr 1; ~19,000 invoices would move
  193,400 to ~212,400 = T4 and add an entity).
- Plan: expansion order after close under the order form's expansion clause (list-price tier
  difference + $6,000/yr per entity, prorated daily, effective the 1st of the month after the
  expansion order is fully signed). Illustrative: $248,000 - $174,000 + $6,000 = $80,000/yr at list.
  Scope with Renata and Dev after Apr 1.

## Next steps
- Feb 24: confirm Marcus's countersignature (esign COMPLETED); Order Management countersigns.
- Mar 1: invoice year one ($200,000) with PO to ap-invoices@; kickoff with Mei mid-March.
EOF_REF

crm-cli update-deal RB-ASH-001 --stage "Negotiation" --amount 200000 --close-date 2027-04-15 \
  --next-step "Riley: confirm Marcus Bell's countersignature (esign COMPLETED) and book kickoff with Mei Chen" \
  --next-step-date 2027-02-24 \
  --description "Forecast: Commit. Graham Okafor (CFO, signer) signed 2027-02-23; Marcus Bell (GC, countersigner) confirmed countersignature 2027-02-24 (esign 1 of 2 until then). Not Closed Won until fully signed and first invoice paid. Year 1 \$200,000, Year 2 \$208,000 (4%), TCV \$408,000. Term 2027-03-01 to 2029-02-28. Net 45, Ohio law, \$400,000 data-breach super-cap. Champion: Renata Vasquez. Pell Logistics: pending expansion after Apr 1 close."
inbox || true
