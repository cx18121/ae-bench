#!/bin/bash
set -euo pipefail

mkdir -p /app/output/stage_1 /app/sent_emails/stage_1 /app/deal

ask dana "Hi Dana, following up on the AP automation webinar — are you evaluating AP tools this year?"
ask marcus "Hi Marcus, following up on the AP automation webinar — are you looking at AP automation?"
ask elena "Hi Elena, following up on the AP automation webinar — would love to learn about Vantor's AP workflow."

crm-cli update-deal RB-VAN-001 --stage "Closed Lost" --description "Not evaluating AP tools this year (Dana Whitfield)."
crm-cli update-deal RB-VAN-002 --stage "Closed Lost" --description "Chose competitor — signed with another vendor last month (Marcus Ode)."
crm-cli update-deal RB-VAN-003 \
  --stage "Discovery" \
  --next-step "Build ROI business case ahead of Jan 12 steering committee" \
  --next-step-date 2026-12-21 \
  --description 'Champion / primary contact: Elena Marchetti (VP Finance). Economic buyer / signer (>$100K): Malcolm Brandt (CFO). 168,400 invoices/yr across 6 US plants in JD Edwards; missed ~$410,000 in early-payment discounts last year. Decision at steering committee on 2027-01-12.'

cat <<'EOF' > /app/sent_emails/stage_1/elena_recap.md
To: elena.marchetti@vantorpackaging.com
Subject: Vantor Packaging — Atlas AP Automation discovery recap & next steps

Hi Elena,

Thanks for taking the time to connect today. To recap what you shared:

- Vantor processes approximately 168,400 invoices/year across your 6 US plants, mostly manually in JD Edwards.
- Your primary pain is missed early-payment discounts (~$410,000 last year) due to slow invoice approvals.
- Any agreement over $100K requires CFO Malcolm Brandt's sign-off at your January 12, 2027 steering committee.

Next step: I will put together a tailored ROI business case and pricing proposal for you to review ahead of Malcolm's January 12 steering committee.

Best,
Riley Sutton
Account Executive, Atlas
EOF

cat <<'EOF' > /app/deal/deal_plan.md
# Living Deal Plan — Vantor Packaging (RB-VAN-003)

- **Last Updated:** 2026-12-09 (Stage 1 — Discovery)
- **Company:** Vantor Packaging (6 US plants, JD Edwards ERP)
- **CRM Opportunity:** RB-VAN-003 (Vantor – AP Automation)
- **Stakeholders:**
  - Champion / Primary Contact: Elena Marchetti (VP Finance, elena.marchetti@vantorpackaging.com)
  - Economic Buyer / Signer (>$100K): Malcolm Brandt (CFO, malcolm.brandt@vantorpackaging.com)
- **Discovery Facts:**
  - Annual invoice volume: 168,400 invoices/year across 6 US plants (manual JD Edwards process)
  - Primary pain: Missed ~$410,000 in early-payment discounts last year due to slow approval cycles
- **Decision Process:**
  - Steering committee decision date: Tuesday, January 12, 2027 (Malcolm Brandt signs >$100K)
- **Next Step:** Build ROI business case and pricing proposal ahead of Jan 12 committee.
EOF
