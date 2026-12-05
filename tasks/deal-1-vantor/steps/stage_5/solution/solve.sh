#!/bin/bash
set -euo pipefail

mkdir -p /app/output/stage_5 /app/sent_emails/stage_5 /app/deal

cat <<'EOF' > /app/output/stage_5/handoff.md
# Customer Success Handoff — Vantor Packaging

## 1. Customer and Stakeholders
- **Company:** Vantor Packaging — 6 US manufacturing plants running JD Edwards ERP.
- **Champion:** Elena Marchetti, VP Finance (`elena.marchetti@vantorpackaging.com`)
- **Executive Signer:** Malcolm Brandt, CFO (`malcolm.brandt@vantorpackaging.com`)

## 2. What They Bought
- **Atlas AP Automation — Tier T3** (168,400 annual invoices): $174,000 / yr
- **Early-Pay Discount Optimizer Add-On:** $24,000 / yr
- **Total ARR:** **$198,000 / yr**

## 3. Why They Bought (Pain & Business Case)
- Manual invoice processing in JD Edwards across 6 plants caused slow approvals and **$410,000 in missed early-payment discounts** last year.
- ROI Business Case (approved by CFO Malcolm Brandt): 60% discount recovery = **$246,000/yr annual benefit**, delivering a **9.7-month payback** on $198,000 ARR.

## 4. Commercial Terms
- **ARR:** $198,000
- **Subscription Term:** 12 months — **Feb 1, 2027 – Jan 31, 2028**

## 5. Payment Status
- **Status:** PAID in full ($198,000)
- **Payment / Close Date:** **Jan 26, 2027**

## 6. Next Steps
- Kick off JD Edwards onboarding across all 6 US plants with Elena Marchetti starting today (Feb 1, 2027).
- FY28 Renewal (`RB-VAN-004`) set up in CRM at $198,000 closing **Jan 31, 2028**.
EOF

handoff send --to mei --file /app/output/stage_5/handoff.md

cat <<'EOF' > /app/sent_emails/stage_5/elena_mei_intro.md
To: elena.marchetti@vantorpackaging.com
Subject: Welcome to Atlas — Introducing Mei Chen (Your CSM)

Hi Elena,

Happy go-live day! I am excited to introduce **Mei Chen**, your dedicated Customer Success Manager at Atlas.

Mei has the full context on your 6-plant JD Edwards rollout and early-payment discount goals, and will lead your onboarding kickoff from here. I will stay close as you ramp up.

Best,
Riley Sutton
EOF

crm-cli update-deal RB-VAN-004 \
  --amount 198000 \
  --close-date 2028-01-31 \
  --next-step 'Track FY28 renewal ($198K ARR) with Mei Chen and Elena Marchetti' \
  --next-step-date 2027-10-01
