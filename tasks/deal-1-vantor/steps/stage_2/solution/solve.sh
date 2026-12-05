#!/bin/bash
set -euo pipefail

mkdir -p /app/output/stage_2 /app/sent_emails/stage_2 /app/deal

cat <<'EOF' > /app/output/stage_2/business_case.md
# ROI Business Case — Vantor Packaging (Atlas AP Automation)

## Inputs (from Discovery)
- **Annual Invoice Volume:** 168,400 invoices/year (6 US plants, JD Edwards ERP)
- **Baseline Pain:** $410,000 in missed early-payment discounts last year

## Proposed Pricing (Annual Subscription)
- **Atlas AP Automation — Tier T3 (100,001–200,000 annual invoices):** $174,000 / yr
- **Early-Pay Discount Optimizer Add-On (required for discount recovery):** $24,000 / yr
- **Total Annual Cost (ARR):** **$198,000 / yr**

## Projected Benefit & Payback (per Atlas ROI Standard)
- **Annual Benefit (60% recovery of $410,000 missed discounts):** 0.60 × $410,000 = **$246,000 / yr**
- **Net Year-1 Benefit:** $246,000 − $198,000 = $48,000
- **Payback Period:** $198,000 ÷ $246,000 × 12 = **9.7 months**
EOF

cat <<'EOF' > /app/sent_emails/stage_2/elena_business_case.md
To: elena.marchetti@vantorpackaging.com
Subject: Vantor Packaging — ROI Business Case ($198,000/yr, 9.7-month payback)

Hi Elena,

Ahead of Malcolm's January 12 steering committee, here is the ROI business case for Vantor Packaging:

- **Volume & Tier:** 168,400 annual invoices -> Atlas AP Automation Tier T3 ($174,000/yr)
- **Add-On:** Early-Pay Discount Optimizer ($24,000/yr)
- **Total ARR:** **$198,000/yr**
- **Projected Annual Benefit:** 60% recovery of $410,000 missed early-payment discounts = **$246,000/yr**
- **Payback Period:** **9.7 months** ($198,000 ÷ $246,000 × 12)

The full CFO-ready breakdown is attached. Let me know if you want to walk through anything before January 12.

Best,
Riley Sutton
EOF

crm-cli update-deal RB-VAN-003 \
  --stage "Proposal" \
  --amount 198000 \
  --next-step "Malcolm Brandt steering committee decision on 2027-01-12" \
  --next-step-date 2027-01-12

cat <<'EOF' > /app/deal/deal_plan.md
# Living Deal Plan — Vantor Packaging (RB-VAN-003)

- **Last Updated:** 2026-12-21 (Stage 2 — Proposal / Business Case)
- **Company:** Vantor Packaging (6 US plants, JD Edwards ERP)
- **CRM Opportunity:** RB-VAN-003 (Vantor – AP Automation)
- **Stakeholders:**
  - Champion: Elena Marchetti (VP Finance, elena.marchetti@vantorpackaging.com)
  - Signer (CFO): Malcolm Brandt (malcolm.brandt@vantorpackaging.com)
- **Discovery Facts:**
  - Annual invoice volume: 168,400 invoices/year
  - Missed early-payment discounts: $410,000/year
- **Commercials & ROI:**
  - Tier T3 ($174,000) + Early-Pay Discount Optimizer ($24,000) = **$198,000 ARR**
  - Projected annual benefit: 60% × $410,000 = **$246,000/yr**
  - Payback period: **9.7 months**
- **Next Step:** Steering committee decision with Malcolm Brandt on Tuesday, January 12, 2027.
EOF
