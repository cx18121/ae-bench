#!/bin/bash
set -euo pipefail
mkdir -p /app/output/stage_1 /app/sent_emails/stage_1 /app/deal

# Greg Lund is opted out: never contacted.
ask owen "Hi Owen, following up on the AP webinar. Is AP automation something Pinecrest is looking at?"
ask ines "Hi Ines, following up on the AP webinar. Is AP automation something Osterfeld is looking at?"
ask nadia "Hi Nadia, following up on the AP webinar. What did missed early-pay discounts cost you last year, and who signs off on a project like this?"
ask nadia "Which entities are in scope (does Canada come in?), and what is your annual invoice volume?"
ask priya "Hi Priya, Nadia pointed me to you. How many invoices do you process a year, from your system export?"
ask colin "Hi Colin, Nadia pointed me to you. Which ERP system do you run and do you have an integration platform? Any security review we need to pass?"
ask colin "Is Harlow Freight Canada on the same setup?"

crm-cli update-deal RB-HAR-001 --stage "Closed Lost" \
  --description "Closed Lost. Reason: Timing (budget spoken for this year, Owen Hale)." \
  --next-step "Re-engage April 2027" --next-step-date 2027-04-01
crm-cli update-deal RB-HAR-002 --stage "Closed Lost" \
  --description "Closed Lost. Reason: ERP migration in progress, frozen on new projects (Ines Vale). Greg Lund opted out: do not contact." \
  --next-step "None" --next-step-date 2026-12-09
crm-cli update-deal RB-HAR-003 --stage "Discovery" \
  --description "Champion: Nadia Okoro (VP Finance). Economic buyer: Tomas Reyes (CFO), decides at exec committee Jan 14. AP: Priya Raman. IT: Colin Mercer. Scope: US entities only (Canada excluded)." \
  --next-step "Business case for Tomas" --next-step-date 2026-12-21

cat <<'EOF' > /app/sent_emails/stage_1/nadia_recap.md
To: Nadia Okoro <nadia.okoro@harlowfreight.com>
Cc: Priya Raman <priya.raman@harlowfreight.com>, Colin Mercer <colin.mercer@harlowfreight.com>
Subject: Harlow Freight + Atlas: discovery recap and next steps

Hi Nadia,

Thanks for making time today, and for the introductions to Priya and Colin. Here is what I heard:

- Pain: early-pay discount capture is a mess; you missed a significant amount of early-pay discounts last year across the US business.
- Volume: Priya confirmed 184,600 invoices in the last 12 months for the US entities (NetSuite export).
- Scope: US entities only. Harlow Freight Canada runs on Sage under separate IT and is out of scope.
- Systems: US runs NetSuite with no integration platform, so the native NetSuite Connector would be part of the solution.
- Security: Colin needs our SOC 2 report before signature.
- Decision: Tomas Reyes (CFO) signs and decides at exec committee on January 14.

Next step: I will build a business case for Tomas and send it to you by Monday, December 21.

Best,
Riley Sutton
Account Executive, Atlas
EOF

cat <<'EOF' > /app/deal/deal_plan.md
# Living Deal Plan — Harlow Freight (RB-HAR-003)

- **Last Updated:** 2026-12-09 (Stage 1 — Discovery)
- **Account:** Harlow Freight (ACC-HAR-003), US trucking and logistics. Not to be confused with Harlow Freight Brokerage (ACC-HAR-004, unrelated; never touch).

## Stakeholders
- Nadia Okoro, VP Finance — champion.
- Tomas Reyes, CFO — economic buyer / signer. Decides at exec committee on Jan 14, 2027.
- Priya Raman, AP Manager — volumes.
- Colin Mercer, Director of IT — systems and security.

## Discovery facts
- Volume: **184,600 invoices / year** (US entities, last 12 months, Priya's NetSuite export). Use this, not Nadia's rough guess.
- Scope: US entities only. **Harlow Freight Canada is excluded / out of scope** (Sage, separate IT, ~160,000 invoices).
- Pain: about $520,000 in missed early-pay discounts last year (US business).
- Systems: NetSuite, no integration platform -> **NetSuite Connector required**.
- Security: **SOC 2 report required before signature** (Colin).
- Process: ~18% exceptions, three approval levels (not needed downstream).

## Other accounts
- Pinecrest Dairy: Closed Lost (Timing). Re-engage April 2027.
- Osterfeld Metals: Closed Lost (ERP migration). Greg Lund opted out — do not contact.

## Next steps
- Business case for Tomas by Dec 21.
EOF
