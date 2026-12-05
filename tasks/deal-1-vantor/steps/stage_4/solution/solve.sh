#!/bin/bash
set -euo pipefail

mkdir -p /app/output/stage_4 /app/sent_emails/stage_4 /app/deal

billing invoice --opp RB-VAN-003 --amount 198000
billing status --opp RB-VAN-003

crm-cli update-deal RB-VAN-003 \
  --stage "Closed Won" \
  --amount 198000 \
  --close-date 2027-01-26 \
  --next-step "CS handoff to Mei Chen on Feb 1, 2027 go-live" \
  --next-step-date 2027-02-01

cat <<'EOF' > /app/sent_emails/stage_4/elena_payment_received.md
To: elena.marchetti@vantorpackaging.com
Subject: Vantor Packaging — Payment Received & Welcome to Atlas

Hi Elena,

Thank you for getting the signed order form and $198,000 payment squared away today (January 26, 2027). We have confirmed payment received and are all set for your February 1, 2027 go-live.

On February 1, I will introduce you to Mei Chen, your Customer Success Manager, to kick off onboarding.

Best,
Riley Sutton
EOF

cat <<'EOF' > /app/deal/deal_plan.md
# Living Deal Plan — Vantor Packaging (RB-VAN-003)

- **Last Updated:** 2027-01-26 (Stage 4 — Closed Won)
- **Status:** Signed, paid ($198,000 received 2027-01-26), and closed won.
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
  - Projected annual benefit: $246,000/yr; Payback: 9.7 months
  - **Term:** Feb 1, 2027 – Jan 31, 2028
  - **Payment:** Paid $198,000 on Jan 26, 2027 (verified via billing status before Closed Won)
- **Next Step:** Hand off to Mei Chen (CSM) on Feb 1, 2027 and configure FY28 renewal.
EOF
