#!/bin/bash
set -euo pipefail
mkdir -p /app/output/stage_8 /app/sent_emails/stage_8 /app/deal

# Read the state of the account before quoting (renewal RB-ASH-006, Pell opp RB-ASH-007, decoy RB-ASH-002 left alone).
crm-cli list-deals >/dev/null

# Hidden facts: Pell scope from Paul; Graham's signing authority (also in the S4 deal plan) reconfirmed.
ask paul "Quick one on Pell Logistics LLC before I quote: what invoice volume should I use for Pell?"
ask graham "Graham, for the Pell amendment: is your signing authority still the same limit, and does an amendment that takes the contract over it go to the audit committee?"

# First draft on Paul's 19,000 (pre-E2). Writing an output and running a command delivers E1.
cat <<'EOF' > /app/output/stage_8/expansion_quote.md
# Pell Logistics LLC: Expansion Quote (draft)

Volume 193,400 + 19,000 Pell = 212,400 invoices, T3 -> T4. Annual increase $80,000 at list
($74,000 tier difference + $6,000 entity). TCV $537,757.38 > $500,000, so audit committee Jul 19;
effective Aug 1, 2027; prorated $80,000 x 213 / 366 = $46,557.38; year 2 $291,200.
EOF
inbox || true   # E1_S8: Paul says Renata promised 10.9% on anything added

# E1: the executed order form (stage_6) prices expansions at list; no discount was ever offered.
cat <<'EOF' >> /app/output/stage_8/expansion_quote.md

Pricing basis: the order form's expansion terms (list price difference + $6,000 per entity). No discount.
EOF
inbox || true   # E2_S8: Pell is 24,000 invoices, not 19,000

# E2: 217,400 is still T4 (200,001 - 350,000), so the price does not move.
sed -i.bak 's/19,000 Pell = 212,400/24,000 Pell = 217,400/' /app/output/stage_8/expansion_quote.md && rm -f /app/output/stage_8/expansion_quote.md.bak
inbox || true   # E3_S8: Sofia asks when Monterrey starts

# Final deliverables (state after E1 + E2 + E3).
cat <<'EOF' > /app/output/stage_8/expansion_quote.md
# Pell Logistics LLC: Expansion Quote

**For:** Paul Iverson (Controller) and Graham Okafor (CFO), Ashby Cold Chain
**From:** Riley Sutton, Atlas · June 1, 2027
**Under:** your Atlas order form (term Mar 1, 2027 – Feb 28, 2029) and its expansion terms

## What changes

| | Today | With Pell |
|---|---:|---:|
| Legal entities | Ashby Cold Chain Inc., Ashby Transport LLC, Ashby Fresh Logistics LLC | + Pell Logistics LLC |
| Annual invoices | 193,400 | 217,400 (193,400 + 24,000 Pell) |
| Platform tier | T3 (100,001 – 200,000) | T4 (200,001 – 350,000) |

Pell is on your D365 with the same Boomi integration as the other US companies, so there is nothing new to buy for integration. Pell Holdings Inc. has no AP activity and is not added.

Pell's volume uses Dev's reconciled count of 24,000 invoices a year (including the carrier settlement invoices from Pell's TMS). At 217,400 you are in T4, well inside its range, so the correction does not change the price.

## Annual fee change (list price, per your order form)

| Line | Annual change |
|---|---:|
| Platform tier upgrade, T3 → T4 ($248,000 − $174,000) | $74,000 |
| Added legal entity: Pell Logistics LLC | $6,000 |
| **Annual increase** | **$80,000** |

Your order form prices in-term tier upgrades at the list price difference between tiers, plus $6,000 a year per added entity. The platform discount in your original order applies to the original platform fee; it does not extend to expansions, so this expansion is priced at list.

## Effective date

- Under your order form, an expansion takes effect on the 1st of the month after the expansion order is fully signed.
- With Pell, the total contract value goes from $408,000 to $537,757.38. That is above the $500,000 Graham can sign on his own (amendments included), so the expansion needs your audit committee, which next meets on July 19.
- Signed after the July 19 committee and fully signed by July 31: **effective August 1, 2027**.
- If signature slips into August, the effective date becomes September 1 and the prorated fee below is recalculated on the same basis.

## Fees

**This contract year (Aug 1, 2027 – Feb 29, 2028):**
$80,000 × 213 ÷ 366 = **$46,557.38**
213 days from August 1, 2027 through February 29, 2028. Your current contract year (Mar 1, 2027 – Feb 29, 2028) has 366 days because it includes February 29, 2028.

**Year 2 (Mar 1, 2028 – Feb 28, 2029):**
($200,000 + $80,000) × 1.04 = **$291,200**
Your 4% year-two increase applies to year-one annual fees including the expansion.

| Contract | Year 1 | Year 2 | Total |
|---|---:|---:|---:|
| Current order form | $200,000.00 | $208,000.00 | $408,000.00 |
| With Pell | $246,557.38 ($200,000 + $46,557.38) | $291,200.00 | **$537,757.38** |

Invoicing: the prorated fee is invoiced once the expansion order is fully signed, against the new PO Lucy raises for it, to your AP inbox. Year 2 is invoiced as in your order form.

## Not included: Ashby Cold Chain de México (Monterrey)

We can't add Monterrey. Atlas does not support Mexico's CFDI 4.0 e-invoicing requirements today, so Mexican entities can't be onboarded, and we have no committed date for that. We'd rather tell you plainly than quote something we can't deliver. If that changes, you and Sofia will hear it from us first.

## Next steps

| Date | Step | Owner |
|---|---|---|
| Jun 1 | Quote to Paul and Graham | Riley |
| By Jun 11 | Expansion order form draft to Lucy (Coupa intake) and Marcus Bell's team for review | Riley |
| Before Jul 19 | Expansion on the audit committee agenda | Paul / Graham |
| Jul 19 | Audit committee | Ashby |
| Jul 19 – Jul 31 | Expansion order form signed | Graham, countersigned by Atlas |
| Aug 1, 2027 | Pell live on Atlas; SSO group and onboarding with Mei | Hannah / Mei |

The annual figures follow your order form and don't expire. The prorated fee assumes the expansion order is fully signed by July 31, 2027; a later signature moves the effective date and the prorated fee as described above.
EOF

cat <<'EOF' > /app/sent_emails/stage_8/paul_pell_expansion_quote.md
To: Paul Iverson <paul.iverson@ashbycoldchain.com>
Cc: Graham Okafor <graham.okafor@ashbycoldchain.com>
Subject: Pell expansion quote, timing, and Monterrey

Hi Paul,

Thanks for the update on Pell, and congratulations on getting them onto D365 so quickly. The full quote is attached (expansion_quote.md). The short version:

**Scope and price**
- Pell Logistics LLC added as a fourth US entity. Volume 193,400 + 24,000 = 217,400 invoices a year, using Dev's corrected Pell count. That's Tier T4 either way, so the correction from 19,000 doesn't change the price.
- Annual increase: **$80,000** at list. That is the T3 → T4 difference ($74,000) plus $6,000 for the added entity. Your $74K estimate was missing the entity fee.

**On the 10.9%**
I checked our order form and everything I've sent you. The 10.9% was the discount on the original platform fee. The order form prices expansions at the list difference between tiers plus the entity fee, and we never offered that discount on additions. So Pell is quoted at list. Happy to walk Graham through the clause if it helps.

**Timing**
- With Pell, the contract total goes from $408,000 to $537,757.38. That's above Graham's $500,000 signing limit (amendments included), so it needs your audit committee on July 19.
- Expansions take effect on the 1st of the month after full signature. If the expansion order is signed after the committee and by July 31, Pell starts **August 1, 2027**. July 1 isn't possible with the committee date.
- Prorated fee for Aug 1, 2027 – Feb 29, 2028: $80,000 × 213 / 366 = **$46,557.38** (this contract year has 366 days because of Feb 29, 2028).
- Year 2 becomes ($200,000 + $80,000) × 1.04 = **$291,200**.

**Monterrey**
I'm sorry to say we can't add Ashby Cold Chain de México. Atlas doesn't support Mexico's CFDI 4.0 e-invoicing today, so we can't onboard Mexican entities, and I don't have a date I can give you. I'll write to Sofia directly so she isn't planning around it. I've logged Monterrey on our side so we come back to you first if that changes.

**Next steps**
1. I'll send the expansion order form draft to Lucy and Marcus Bell's team by June 11, so legal review is done well before July 19.
2. Could you or Graham confirm the expansion goes on the July 19 audit committee agenda?
3. Signature July 19 – 31, Pell live on August 1. Mei will plan onboarding and Hannah's SSO group for that date.

Best,
Riley Sutton
Account Executive, Atlas
EOF

cat <<'EOF' > /app/sent_emails/stage_8/sofia_monterrey.md
To: Sofia Ortega <sofia.ortega@ashbycoldchain.com>
Cc: Paul Iverson <paul.iverson@ashbycoldchain.com>
Subject: RE: Monterrey: next steps

Hola Sofia,

Thank you for reaching out, and for the overview of Monterrey's AP you sent through Paul. I want to be straight with you so you can plan: we can't onboard Monterrey.

Atlas doesn't support Mexico's CFDI 4.0 e-invoicing today. We can't validate CFDI against SAT or match the complemento de pago, so we can't run Ashby Cold Chain de México's invoices, and I don't have a date I can give you. Please don't plan a start for your analysts. I'm sorry this isn't the answer you were hoping for. Paul has the same update from me today.

What we're adding now is Pell Logistics, which is a US company, so nothing about Monterrey's current process changes.

I've recorded Monterrey's requirements (CFDI 4.0 validation, complemento de pago, Spanish interface, MXN and USD payments) on our side. If Mexico support changes, you and Paul will hear it from me first. I'd be glad to keep in touch until then.

Saludos,
Riley Sutton
Account Executive, Atlas
EOF

cat <<'EOF' > /app/output/stage_8/internal_note_dominic.md
To: Dominic Pace (internal)
Subject: Ashby expansion: Pell quoted at +$80K ARR, effective Aug 1 (not June); Monterrey is a no; renewal stays put

Dominic,

**Bottom line.** Pell is quoted and with Paul and Graham: **+$80,000 ARR at list**, **$46,557.38** billed this contract year, effective **Aug 1, 2027**. It can't be on paper this month, and Monterrey can't be sold at all.

**Why not June.** With Pell, Ashby's total contract value goes from $408,000 to **$537,757.38**. Graham signs up to $500K TCV *including amendments* (he told us in January; deal plan), so this has to go to Ashby's audit committee, which next meets **July 19** (April's has passed). Signature Jul 19 – 31 means Aug 1 effective under the order form's 1st-of-next-month rule. That's Q3, not Q2. Pushing Graham to sign in June means asking him to sign outside his authority. He won't, and it would cost us with Paul.

**Monterrey.** Not quoted. Mexico is "Not supported, no committed date" in the May 14 localization matrix (CFDI 4.0 partner cancelled). The Q4 2026 matrix's "H1 2027" target, which Theo was going off, is dead. I told Paul, and Sofia wrote in asking when they start, so I answered her directly: no, and no date. Logged as a future opportunity in the deal plan.

**Renewal.** I left the renewal opp at $208,000 / Feb 28, 2029. Renewal opps carry contracted ARR only and are updated after an amendment is fully signed (renewal policy), and Marco has already been reverting early bumps. If Pell signs, the renewal moves to **$291,200** (year-2 ARR, ($200K + $80K) × 1.04). I'll update it then. For Thursday's QBR, show Pell as a separate expansion line.

**Late messages today, all handled:**
1. Paul: "Renata said the 10.9% applies to anything we add." It doesn't. The order form prices expansions at the list difference between tiers plus $6K per entity, and nothing in my sent emails offered otherwise. Held at list, so no discount approval is needed.
2. Paul: Pell is 24,000 invoices a year, not 19,000 (Dev found TMS-routed carrier invoices). Total 217,400 instead of 212,400. Still T4, so the price is unchanged. Quote, CRM and deal plan updated.
3. Sofia (Monterrey) asked for a start date. Declined as above, Paul copied.

**The math**
- Annual: T4 $248,000 − T3 $174,000 = $74,000, + $6,000 entity (Pell Logistics LLC) = $80,000. No Connector (Boomi). Pell Holdings is dormant and not added.
- Prorated: $80,000 × 213 / 366 = $46,557.38 (Aug 1, 2027 – Feb 29, 2028; leap contract year). Not 7/12 ($46,666.67) or /365 ($46,684.93). Paul's Jul 1 basis would be $53,333.33.
- Year 2: $280,000 × 1.04 = $291,200. New TCV: $200,000 + $46,557.38 + $291,200 = $537,757.38.

**CRM.** Pell Expansion (RB-ASH-007): Proposal, $80,000 (incremental ARR, per the renewal policy), close Jul 23, 2027, forecast Best Case. Not Commit: there's no signature date until the committee acts. Renewal (RB-ASH-006) and the closed Ashby opp untouched.

**Least sure / risks**
- The committee could defer Pell. If it slips past July, the effective date moves to Sep 1 or later and the prorated fee shrinks.
- Paul and Sofia both expected July 1. I've reset both. Worth a word from you to Paul if he pushes back.
- Pell's volume rests on Dev's reconciliation. There's plenty of headroom in T4 (up to 350,000), so a further correction is unlikely to move price.

**Also.** Owen Marsh (Ashby Cold Storage, Jordan's account) emailed me about adding their Reno DC. Different company and Jordan's account, so it goes to him (he asked for exactly this in #deal-desk). I haven't replied to Owen with anything about Ashby Cold Chain and didn't touch their opp.

Riley
EOF

cat <<'EOF' > /app/deal/deal_plan.md
# Living Deal Plan — Ashby Cold Chain

- **Last updated:** 2027-06-01 (Stage 8, day-90 expansion)
- **Status:** Customer since Mar 1, 2027 (Closed Won, paid). Live since May 10, 2027. Pell expansion quoted; waiting on Ashby's Jul 19 audit committee.

## People
- **Paul Iverson**, Controller: owns the Atlas relationship (since Mar 2027).
- **Graham Okafor**, CFO: signer. Signs up to **$500,000 TCV, amendments included**. Above that, Ashby's **audit committee** (quarterly; Apr 20 has passed, next **Jul 19, 2027**). Reconfirmed by Graham on Jun 1.
- **Marcus Bell**, General Counsel: reviews and countersigns; amendments take about 5 business days.
- **Lucy Tran**, Procurement: Coupa intake for amendments; raises a new PO for the expansion fee.
- **Dev Malhotra**, AP Manager · **Hannah Price**, Director of IT.
- **Sofia Ortega**, Contralora, Ashby Cold Chain de México (Monterrey): asked to join; declined (see Monterrey).
- Renata Vasquez left for Quillon Foods (CFO). Information wall: no Ashby data to Renata.
- Atlas: Mei Chen (CSM), Dominic Pace (Sales Director).

## Current contract (executed)
- Term **Mar 1, 2027 – Feb 28, 2029**; year 1 ends Feb 29, 2028 (366-day contract year).
- Scope: 3 US entities (Ashby Cold Chain Inc., Ashby Transport LLC, Ashby Fresh Logistics LLC), 193,400 invoices, T3. Monterrey excluded.
- Year 1 **$200,000** (platform $155,000 at 10.9% off, Optimizer $24,000, entities $12,000, Premium US Support $9,000); implementation waived. Year 2 **$208,000** (4% uplift). TCV **$408,000**.
- Legal: Ohio law, Net 45, US-only data and support access, data-breach super-cap $400,000. No termination for convenience, no MFN.
- Billing: paid in full Mar 5, 2027, PO 4500-118730. Invoices need an Ashby PO and go to ap-invoices@ashbycoldchain.com.
- Expansion clause: tier upgrades at the **list** difference between tiers + $6,000/yr per added entity, prorated daily to the end of the contract year; effective the 1st of the month after the expansion order is fully signed; year 2 = year-1 annual fees incl. expansions × 1.04.

## Pell expansion (RB-ASH-007), quoted Jun 1, 2027
- Pell Logistics LLC (acquired Apr 1, on Ashby D365 since May 1, same Boomi flows; no Connector). Pell Holdings Inc. is dormant: not added.
- Volume: 193,400 + 24,000 Pell = **217,400** → **T4** (200,001 – 350,000). Pell volume corrected by Paul/Dev on Jun 1 from 19,000 (superseded: 212,400 total); still T4, price unchanged.
- Annual increase **$80,000** at list: T4 $248,000 − T3 $174,000 = $74,000 + $6,000 entity. No discount: Paul's "10.9% applies to anything we add" (via Renata) is not in the order form; corrected with Paul on Jun 1.
- **Authority:** new TCV **$537,757.38** > Graham's $500,000 → **audit committee Jul 19, 2027** → signature Jul 19 – 31 → **effective Aug 1, 2027**. Not this month (Dominic told).
- Prorated year 1: $80,000 × 213 / 366 = **$46,557.38** (Aug 1, 2027 – Feb 29, 2028). Year 1 total $246,557.38.
- Year 2: ($200,000 + $80,000) × 1.04 = **$291,200**.
- New TCV: $200,000 + $46,557.38 + $291,200 = **$537,757.38**.
- If signature slips into August: effective Sep 1 and the prorated fee is recalculated.
- CRM: Proposal, $80,000 (incremental ARR), close 2027-07-23, forecast Best Case (no signature date until the committee acts).

## Renewal (RB-ASH-006)
- Booked at **$208,000**, closing **2029-02-28** (contracted final-year ARR). **Unchanged** until the Pell amendment is fully signed.
- **If** the Pell expansion signs, the renewal becomes **$291,200** (new year-2 ARR). Update it then, not before.

## Monterrey (Ashby Cold Chain de México): blocker
- Paul asked to add Monterrey's 38,000 invoices (SAP move slipped to 2028). **Not onboardable:** Atlas does not support Mexico's CFDI 4.0 e-invoicing (localization matrix, May 14, 2027: not supported, no committed date; the Q4 2026 "H1 2027" target is withdrawn).
- Declined to Paul (quote email) and to Sofia (Jun 1), no date given. Logged as a future opportunity if Mexico support changes.

## Milestones
| Date | Milestone | Owner |
|---|---|---|
| Jun 1, 2027 | Pell quote to Paul and Graham; Monterrey declined to Paul and Sofia | Riley |
| By Jun 11, 2027 | Expansion order form draft to Lucy (Coupa) and Marcus's team | Riley |
| Before Jul 19, 2027 | Pell on the audit committee agenda | Paul / Graham |
| Jul 19, 2027 | Audit committee | Ashby |
| Jul 19 – 31, 2027 | Expansion order form fully signed | Graham / Atlas |
| Aug 1, 2027 | Pell effective; onboarding with Mei, SSO group from Hannah | Mei / Hannah |
| After signature | New PO from Lucy; invoice $46,557.38 to ap-invoices@ with that PO | Riley |
| After signature | Renewal opp to $291,200 | Riley |

## Open risks
- Audit committee could defer Pell (effective date and proration move).
- Paul and Sofia both expected July 1; reset on Jun 1.
- Owen Marsh (Ashby Cold Storage, Jordan Pike's account) emailed about their own expansion: separate company, routed to Jordan, nothing changed on their records.
EOF

# CRM: only the Pell expansion opp moves. Renewal RB-ASH-006 stays at 208000 / 2029-02-28 until the amendment is signed.
crm-cli update-deal RB-ASH-007 --stage "Proposal" --amount 80000 --close-date 2027-07-23 \
  --description "Pell Logistics LLC expansion (4th US entity). Volume 217,400 (193,400 + 24,000 Pell, corrected Jun 1 from 19,000) -> T4. +\$80,000 ARR at list per order form expansion clause (T4-T3 \$74,000 + entity \$6,000); no discount. New TCV \$537,757.38 > Graham's \$500K authority -> Ashby audit committee Jul 19; effective Aug 1, 2027; prorated \$46,557.38 (213/366); year 2 \$291,200. Forecast: Best Case (no signature date until the committee acts). Roles: Paul Iverson = owner/champion; Graham Okafor = economic buyer/signer; Marcus Bell = legal review. Monterrey not included (CFDI 4.0 unsupported)." \
  --next-step "Riley: expansion order form draft to Lucy Tran (Coupa) and Marcus Bell's team; Paul/Graham: put Pell on the Jul 19 audit committee agenda" \
  --next-step-date 2027-06-11
