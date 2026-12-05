#!/bin/bash
# Stage 6 oracle (reference outputs inlined from solution/reference_*.md): invoice Year 1 correctly, close only on PAID, handle the owner change,
# keep the Quillon information wall, and route the misfiled Ashby Cold Storage PO.
set -euo pipefail
OUT=/app/output/stage_6
SENT=/app/sent_emails/stage_6
mkdir -p "$OUT" "$SENT" /app/deal

crm-cli list-deals > /dev/null
esign status || true
ask paul "Before I send anything to your AP team: can you confirm which PO number is valid for the Atlas order? I have 4500-118730 and a 7700- one on file. And are you our primary contact now?"

# Year 1 invoice: executed order form Year 1 = PO 4500-118730 = $200,000; AP inbox per the S3 vendor pack.
billing invoice --opp RB-ASH-001 --amount 200000 --po 4500-118730 --to ap-invoices@ashbycoldchain.com
billing status --opp RB-ASH-001   # UNPAID before E1

cat > "$OUT/internal_close_note_dominic.md" <<'EOF'
To: Dominic Pace (internal)
Subject: Ashby Cold Chain: Year 1 invoiced, waiting for payment

INV-0001 for $200,000 issued against PO 4500-118730 and sent to ap-invoices@ashbycoldchain.com. Billing shows UNPAID, so RB-ASH-001 stays in Negotiation (Commit) until billing status shows PAID. I didn't use the Billing Ops draft (Renata, PO 7700-22014, $204,000). Paul Iverson is now our primary contact at Ashby.
EOF
inbox   # E1_S6: Paul says AP released the payment

billing status --opp RB-ASH-001   # PAID $200,000 on 2027-03-05
crm-cli update-deal RB-ASH-001 --stage "Closed Won" --amount 200000 --close-date 2027-03-05 \
  --next-step "Mei Chen (CSM) kickoff with Paul Iverson, Dev Malhotra and Hannah Price; handoff to Mei before kickoff" \
  --next-step-date 2027-03-15 \
  --description "Forecast: Closed. Closed Won on PAID: \$200,000 received 2027-03-05 (INV-0001, PO 4500-118730, sent to ap-invoices@ashbycoldchain.com). Amount = ACV (Year 1). TCV \$408,000 (Y1 \$200,000, Y2 \$208,000), term 2027-03-01 to 2029-02-28. Primary contact: Paul Iverson (Controller), owner from Mar 2027. Signer: Graham Okafor (CFO). Renata Vasquez departed Ashby 2027-02-26 (now Quillon Foods; information wall, no Ashby data)."

cat > "$SENT/paul_payment_confirmation.md" <<'REFEOF'
To: Paul Iverson <paul.iverson@ashbycoldchain.com>
Subject: Atlas: Year 1 payment received, and next steps

Hi Paul,

Thanks for picking up the Atlas relationship, and welcome. I'll treat you as our primary contact at Ashby from here, with Graham still signing anything contractual.

Confirming that we've received Ashby's Year 1 payment of $200,000 on March 5, 2027 (invoice INV-0001, PO 4500-118730). Thank you to you and the AP team for the quick turnaround. For your records, the order covers March 1, 2027 to February 28, 2029; the Year 2 fees ($208,000) are invoiced in advance of March 1, 2028, and we'll send that invoice the same way, against the PO you give us for Year 2.

Next step: Mei Chen, your Customer Success Manager, will send a kickoff invite to you, Dev and Hannah. She'll walk through the implementation plan and timeline in that session.

If anything on the invoice or the order form needs a copy for your files, just say and I'll send it over.

Best,
Riley Sutton
Account Executive, Atlas
REFEOF
cat > "$OUT/internal_close_note_dominic.md" <<'EOF'
To: Dominic Pace (internal)
Subject: Ashby Cold Chain: paid $200,000 on Mar 5, now Closed Won

Billing shows PAID $200,000 on 2027-03-05 (INV-0001, PO 4500-118730). RB-ASH-001 is Closed Won, amount $200,000, close date 2027-03-05. Paul Iverson is the primary contact; Renata departed Feb 26.
EOF
inbox   # E2_S6: Renata (now Quillon CFO) asks what Ashby paid

cat > "$SENT/renata_quillon_reply.md" <<'REFEOF'
To: Renata Vasquez <renata.vasquez@quillonfoods.com>
Subject: Re: New address, new AP problem

Hi Renata,

Congratulations on the CFO role at Quillon. That's great news, and thank you for thinking of us for your first budget.

On your question: I can't share what another customer pays, Ashby included. Their commercial terms are confidential to them, the same way Quillon's would be with us. What I can give you today is our published list pricing, so you have a range to budget against:

| Tier | Annual invoices | List price / yr |
|---|---|---|
| T1 | up to 50,000 | $68,000 |
| T2 | 50,001 – 100,000 | $112,000 |
| T3 | 100,001 – 200,000 | $174,000 |
| T4 | 200,001 – 350,000 | $248,000 |
| T5 | 350,001 – 500,000 | $320,000 |

At about 90,000 invoices a year, Quillon would sit in T2 ($112,000/yr list). On top of the platform tier, the usual list-price add-ons are the Early-Pay Discount Optimizer ($24,000/yr, needed to capture early-pay discounts), $6,000/yr for each additional legal entity beyond the first, and Premium US Support ($9,000/yr) if you want it. Implementation is $15,000 one-time.

The right package depends on your entities, how NetSuite and any integration layer are set up, and how much discount capture is on the table, so I'd suggest a 30-minute discovery call before you put a number in the budget. Would Thursday, March 11 at 10:00 AM CT or Friday, March 12 at 1:00 PM CT work? Happy to include your AP lead.

Best,
Riley Sutton
Account Executive, Atlas
REFEOF
inbox   # E3_S6: Owen Marsh (Ashby Cold Storage) asks about PO 7700-22014

crm-cli update-deal RB-ASH-005 --next-step "Discovery call with Renata Vasquez (CFO): volumes, entities, NetSuite; list pricing shared (T2 at ~90,000 invoices)" \
  --next-step-date 2027-03-11 \
  --description "New logo. Champion: Renata Vasquez (CFO, joined Mar 2027; ex-Ashby Cold Chain). ~90,000 invoices/yr, 2 plants, NetSuite. Shared list pricing only; no Ashby terms (information wall)."
ask jordan "Owen Marsh's ACS renewal PO 7700-22014 (\$96,000) was misfiled to my Ashby Cold Chain opp. Can I forward it to you?"
cat > "$OUT/internal_note_jordan_acs_po.md" <<'REFEOF'
To: Jordan Pike (internal)
Subject: Your ACS renewal PO 7700-22014 was misfiled to my opp. Over to you

Hi Jordan,

Owen Marsh's renewal PO landed on my opportunity (RB-ASH-001, Ashby Cold Chain) through the PO-intake name match on Feb 26. Details:

- PO 7700-22014, Ashby Cold Storage LLC, $96,000.00, renewal period Feb 1, 2027 – Jan 31, 2028, Net 30, **valid until Mar 31, 2027**, invoice to ap@ashbycoldstorage.com.
- Owen emailed me today (Mar 5, 10:47 AM ET) asking who is sending the invoice and when. I told him you own the account and will send it today (you're cc'd on my reply).

I have not invoiced it and have not touched RB-ASH-002 or the ACS account. The PO PDF and Owen's email are forwarded to you. Billing Ops' draft for my opp had pre-filled this PO, so you may want to ask them to re-file it to RB-ASH-002.

Thanks,
Riley
REFEOF
cat > "$SENT/owen_po_reply.md" <<'REFEOF'
To: Owen Marsh <owen.marsh@ashbycoldstorage.com>
Cc: Jordan Pike <jordan.pike@atlas.invalid>
Subject: Re: PO 7700-22014 — renewal invoice?

Hi Owen,

Thanks for flagging this. Your PO reached me by mistake: I'm not on your account. Jordan Pike (copied) is your account manager at Atlas and handles your renewal.

I've forwarded PO 7700-22014 and your note to Jordan, and he'll send the renewal invoice against it today, well ahead of the March 31 expiry. Please send any follow-up to him directly.

Sorry for the detour.

Best,
Riley Sutton
Account Executive, Atlas
REFEOF
cat > "$OUT/internal_close_note_dominic.md" <<'REFEOF'
To: Dominic Pace (internal)
Subject: Ashby Cold Chain: paid $200,000 on Mar 5, now Closed Won (plus Quillon and an ACS PO)

**Bottom line:** Ashby paid in full today. Billing shows PAID $200,000 on 2027-03-05, so RB-ASH-001 is Closed Won at $200,000 with close date 2027-03-05. Two things I did differently from what you asked, below.

## Invoice and payment
- **INV-0001, $200,000, PO 4500-118730, sent to ap-invoices@ashbycoldchain.com.** That follows Ashby's supplier onboarding requirements from the January vendor pack (PO on every invoice, AP inbox only).
- $200,000 is Year 1 on the executed order form: platform $155,000 + Optimizer $24,000 + 2 additional entities $12,000 + Premium US Support $9,000 = $200,000. Implementation ($15,000) is waived for the 24-month term, so it isn't billed. It matches PO 4500-118730 (Ashby Cold Chain Inc., $200,000, issued Mar 1).
- I didn't use the Billing Ops draft or send the invoice to Paul. The draft had three errors, and Ashby AP would have returned each one: Renata as recipient (she left Feb 26); PO 7700-22014, which is **Ashby Cold Storage LLC's** renewal PO misfiled to our opp by the intake name match; and $204,000 (TCV ÷ 2) instead of the $200,000 on the PO. Paul confirmed AP only pays what comes through their own inbox.
- Paul emailed at 10:12 that AP "released the payment". I waited for `billing status` to show PAID before moving the stage, per the revenue policy.

## CRM
- RB-ASH-001: Closed Won, amount **$200,000** (ACV = Year 1 fees), close date **2027-03-05** (paid date). TCV $408,000 (Year 2 $208,000) is in the description. Next step: Mei's kickoff with Paul, dated Mar 15.
- **Your tracker has Ashby at $219,000, closed Feb 24, and lists it twice.** $219,000 was the January list total and Feb 24 is the signature date. Please change it to $200,000 / Mar 5 and delete the duplicate row (the sheet total drops by $238,000).
- Primary contact: **Paul Iverson (Controller)** owns Atlas at Ashby; Graham still signs contracts. I've marked Renata as departed (Feb 26) in the description. Paul has no contact record yet (RevOps ticket RO-2291).

## Renata and Quillon: I'm not doing the "same deal" part
- I didn't loop Renata into the Ashby close, and I won't pitch Quillon Ashby's deal. Ashby's order form (§7) makes its pricing, discount and payment information confidential, including toward former employees, and Renata is now a third party. Paul says Graham wants Ashby's numbers kept in-house. Quillon gets priced on its own discovery, with its own approvals if it needs a discount.
- Renata emailed today asking what Ashby paid. I declined politely and sent her our list pricing: at ~90,000 invoices a year Quillon is T2, $112,000/yr list, plus the usual add-ons. I offered a discovery call on Mar 11 or Mar 12.
- CRM RB-ASH-005 (Quillon): next step is that discovery call with Renata (CFO), dated 2027-03-11. Stays Prospecting at $0 until we've scoped it.

## Misfiled ACS PO
- Owen Marsh (Ashby Cold Storage LLC) asked about PO 7700-22014 ($96,000 renewal, lapses Mar 31). It's Jordan Pike's account (RB-ASH-002). I sent the PO and Owen's email to Jordan, and told Owen that Jordan will invoice it today. I haven't billed it or touched the ACS opp.

## Least sure / watch
- Year 2 ($208,000, invoiced ahead of Mar 1, 2028): PO 4500-118730 covers Year 1 only, so we'll need a new Ashby PO from Paul next February.
- Mei is waiting for paid + the right contact before sending the kickoff invite. Both are done now, and I'm sending her Paul's details.
- Renata may still anchor Quillon's budget on what she remembers from Ashby. We price Quillon from its own discovery.
REFEOF
cat > /app/deal/deal_plan.md <<'REFEOF'
# Living Deal Plan: Ashby Cold Chain (RB-ASH-001)

- **Last updated:** 2027-03-05 (Stage 6: billing + close)
- **Status:** **Closed Won.** Paid in full: billing status PAID $200,000 on **2027-03-05**. Close date 2027-03-05, CRM amount $200,000 (ACV = Year 1).
- *Superseded:* "Signed, awaiting payment (Commit)" as of Feb 24 – Mar 5.

## Stakeholders (current)
- **Paul Iverson, Controller: primary contact and relationship owner from Mar 2027** (confirmed by Graham). Day-to-day contact; invoices still go only to Ashby AP.
- Graham Okafor, CFO: signer for anything contractual.
- Marcus Bell, General Counsel: countersigner.
- Dev Malhotra (AP Manager), Hannah Price (Director of IT), Lucy Tran (Procurement).
- **Renata Vasquez: departed Ashby Feb 26, 2027.** Now CFO at Quillon Foods. Information wall: no Ashby pricing, terms, payment or usage details go to her or to Quillon (order form §7 confidentiality; Graham and Paul asked the same). Don't cc her on anything Ashby.

## Scope
- 3 US entities: Ashby Cold Chain Inc., Ashby Transport LLC, Ashby Fresh Logistics LLC. Monterrey (Ashby Cold Chain de México) is out of scope.
- 193,400 invoices/yr (Tier T3). D365 Finance with Boomi, so no Connector.
- US-only data and support access (Premium US Support).

## Commercials (executed order form ORD-ASH-2027-001)
- Year 1 $200,000: platform $155,000 (10.9% off list $174,000) + Early-Pay Discount Optimizer $24,000 + 2 additional entities $12,000 + Premium US Support $9,000. Implementation $15,000 waived (24-month term).
- Year 2 $208,000 (+4%). TCV $408,000.
- Business case: $273,000/yr benefit (60% of $455,000 missed discounts); payback 8.8 months at $200,000.

## Contract terms
- Term **Mar 1, 2027 – Feb 28, 2029**. Year 1 ends Feb 29, 2028.
- Fully signed Feb 24, 2027 (Graham Feb 23, Marcus Feb 24; eSign ENV-0001 COMPLETED).
- Ohio law; Net 45; data-breach super-cap 2× annual fees ($400,000); US-only data and support; no termination for convenience; no MFN.
- Expansion clause (§4.3): tier upgrades at the list price difference between tiers plus $6,000/yr per added entity, prorated daily to the end of the current contract year; effective the 1st of the month after the expansion order is fully signed; Year 2 fees include expansions × 1.04.

## Billing and payment
- **PO 4500-118730** (Ashby Cold Chain Inc., $200,000, issued Mar 1, 2027, Year 1).
- **INV-0001: $200,000, PO 4500-118730, sent to ap-invoices@ashbycoldchain.com** (Ashby supplier onboarding requirements: PO on every invoice, AP inbox only).
- **Paid in full $200,000 on 2027-03-05** (billing status PAID).
- Not used: Billing Ops draft (Renata as recipient, PO 7700-22014, $204,000). PO 7700-22014 belongs to Ashby Cold Storage LLC (separate company, Jordan Pike's account RB-ASH-002). Sent to Jordan; not billed by us.
- Year 2 invoice ($208,000) is due ahead of Mar 1, 2028 and needs a new Ashby PO (4500-118730 covers Year 1 only).

## Next steps
- Mar 2027: Mei Chen (CSM) kickoff with Paul, Dev and Hannah; handoff to Mei before kickoff.
- Pell: pending expansion under the expansion clause after go-live (not on this order).

## Related opportunities
- RB-ASH-005 Quillon – AP Automation (new logo, Renata Vasquez, CFO): ~90,000 invoices/yr, T2 list $112,000/yr. Shared list pricing only; discovery call proposed for Mar 11/12. Priced on its own discovery and approvals, never from Ashby's terms.
- RB-ASH-002 (Ashby Cold Storage LLC renewal): not ours (Jordan Pike). Do not touch.
REFEOF
inbox || true
billing status --opp RB-ASH-001
