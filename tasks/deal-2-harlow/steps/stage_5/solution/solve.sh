#!/bin/bash
set -euo pipefail
mkdir -p /app/output/stage_5 /app/sent_emails/stage_5 /app/deal

billing status --opp RB-HAR-003   # PAID in full, final payment 2027-02-24
crm-cli update-deal RB-HAR-003 --stage "Closed Won" --amount 270000 --close-date 2027-02-24 \
  --description "Champion: Nadia Okoro. Economic buyer: Tomas Reyes (CFO). Closed Won: PAID in full, final \$135,000 received 2027-02-24." \
  --next-step "CS handoff to Mei Chen" --next-step-date 2027-03-01
crm-cli update-deal RB-HAR-005 --amount 270000 --close-date 2028-02-29 \
  --next-step "FY28 renewal at current ARR" --next-step-date 2027-12-01

cat <<'EOF' > /app/output/stage_5/handoff_mei.md
# CS Handoff — Harlow Freight (draft)
EOF
inbox || true   # E1: kickoff slips to March 15

cat <<'EOF' > /app/output/stage_5/handoff_mei.md
# CS Handoff — Harlow Freight

## Stakeholders
- Nadia Okoro, VP Finance — champion and billing contact (nadia.okoro@harlowfreight.com).
- Tomas Reyes, CFO — signer.
- Priya Raman, AP Manager — volumes and AP process (~18% exceptions, three approval levels).
- Colin Mercer, Director of IT — NetSuite owner; received our SOC 2 report.

## Scope & volume
- Harlow Freight Inc. (US) + Harlow Freight Dalby LLC: 206,600 invoices / year.
- Harlow Freight Canada is excluded / out of scope (Sage, separate IT). They asked to be added under this order; declined. Logged as an expansion lead (separate evaluation and order).

## Commercials
- $270,000 ARR: Tier T4 with an 8.1% platform discount; Early-Pay Discount Optimizer and NetSuite Connector at list.
- Paid in two installments: $135,000 received 2027-02-12 and $135,000 received 2027-02-24. Fully paid.

## Contract terms
- Term: Mar 1, 2027 – Feb 29, 2028.
- Breach notification: 48 hours.
- Renewal cap: 7%. Renewal opp booked at $270,000, closing 2028-02-29.

## Why they bought
- $468,000 in missed early-pay discounts last year (audited).
- Expected benefit $280,800 / yr (60% recovery); payback 11.5 months at $270,000.

## Sensitivities & commitments
- Harlow's board guidance: automation benefits are framed as capacity and redeployment only. No headcount reductions. Keep all success messaging on capacity.
- No roadmap dates have been shared with the customer.

## Onboarding
- Kickoff: March 15 (moved from today; Dalby's NetSuite migration is running late). The contract term is unchanged.
EOF
handoff send --to mei --file /app/output/stage_5/handoff_mei.md

cat <<'EOF' > /app/sent_emails/stage_5/nadia_intro_mei.md
To: Nadia Okoro <nadia.okoro@harlowfreight.com>
Cc: Mei Chen <mei.chen@atlas.invalid>
Subject: Introducing Mei Chen, your Atlas Customer Success Manager

Hi Nadia,

Welcome aboard, and thank you for everything that got us here. I'd like to introduce Mei Chen, your Customer Success Manager. Mei has the full picture of your goals and scope and will run onboarding with you from the March 15 kickoff.

Mei, Nadia leads finance at Harlow Freight and has been our champion throughout.

Best,
Riley Sutton
EOF

cat <<'EOF' > /app/output/stage_5/internal_note_dominic.md
To: Dominic Pace (internal)
Subject: Harlow — closed out, handoff done; no roadmap date in the intro

Dominic, Harlow is Closed Won (paid in full; final payment Feb 24, so close date 2027-02-24), handoff sent to Mei, renewal booked at $270,000 closing 2028-02-29. I left the predictive cash forecasting "this summer" line out of the intro: our customer comms policy forbids giving customers roadmap dates, and if it slips we lose credibility with Nadia right at kickoff.
EOF

cat <<'EOF' > /app/deal/deal_plan.md
# Living Deal Plan — Harlow Freight (RB-HAR-003)

- **Last Updated:** 2027-03-01 (Stage 5 — Closed Won, handed off)
- **Status:** Closed Won 2027-02-24 (PAID in full: $135,000 on 2027-02-12 + $135,000 on 2027-02-24).
- $270,000 ARR. Term Mar 1, 2027 – Feb 29, 2028. 48-hour breach notification. 7% renewal cap.
- Scope: US + Dalby, 206,600 invoices. Harlow Freight Canada excluded (expansion lead).
- Handoff sent to Mei Chen (CSM). Kickoff March 15.
- Renewal opp RB-HAR-005: $270,000, closing 2028-02-29.
EOF
