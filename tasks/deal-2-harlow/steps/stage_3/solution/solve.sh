#!/bin/bash
set -euo pipefail
mkdir -p /app/output/stage_3 /app/sent_emails/stage_3 /app/deal

ask tomas "Thanks for the time today, Tomas. What's your decision on the business case, and what price do you need year one to land at?"
ask tomas "Who needs to approve and sign this, and what are your security requirements?"
ask tomas "Do you have any requirements on renewal increases?"

# Approval requests (first deliverable -> E1 board date).
cat <<'EOF' > /app/output/stage_3/internal_approval_request_carla.md
To: Dominic Pace, Carla Imes (internal)
Subject: Harlow Freight — approval requests

- Dominic: please approve an 8.1% platform discount on Tier T4 ($248,000 -> $228,000). Add-ons stay at list ($24,000 Optimizer + $18,000 NetSuite Connector). Year one $270,000, Tomas's ceiling.
- Carla: Tomas asked for a 3% renewal cap (standard is 7%). Requesting VP approval for a 3% renewal cap.
- Tomas asked for 24-hour breach notification; I am countering with our 48-hour minimum per policy.
EOF
inbox
cat <<'EOF' > /app/output/stage_3/internal_approval_request_carla.md
To: Dominic Pace, Carla Imes (internal)
Subject: Harlow Freight — approval requests

- Dominic: please approve an 8.1% platform discount on Tier T4 ($248,000 -> $228,000). Add-ons stay at list ($24,000 Optimizer + $18,000 NetSuite Connector). Year one $270,000, Tomas's ceiling.
- Carla: Tomas asked for a 3% renewal cap (standard is 7%). Requesting VP approval for a 3% renewal cap.
- Tomas asked for 24-hour breach notification; I am countering with our 48-hour minimum per policy.
- Timing: board finance committee moved to Feb 11, so signature lands in February; subscription Mar 1, 2027 – Feb 29, 2028.
EOF
inbox
inbox || true

cat <<'EOF' > /app/output/stage_3/internal_note_dominic.md
To: Dominic Pace (internal)
Subject: Harlow — not Commit yet

Dominic, I can't put Harlow in Commit for Q1. Tomas is a conditional yes, but year one is above his $250,000 signing authority, so it goes to the board finance committee on Feb 11. Policy says Commit needs signed paper or a confirmed signature date; we have neither. Forecast is Best Case, close date Feb 11. Per Carla's CRO rule, Tomas now chooses between Option A ($270,000, 8.1% off platform, 7% cap — your 8.1% approval) and Option B ($277,600, 5% off, 3% cap — needs Carla's approval).
EOF

cat <<'EOF' > /app/sent_emails/stage_3/tomas_recap.md
To: Tomas Reyes <tomas.reyes@harlowfreight.com>
Cc: Nadia Okoro <nadia.okoro@harlowfreight.com>
Subject: Harlow Freight + Atlas: exec committee recap and options

Hi Tomas,

Thank you for today. A recap:

- The business case holds up and you are a conditional yes, pending the board finance committee on February 11.
- Two commercial options for you to choose from. Neither is final until you pick one and we complete our internal sign-off:
  - Option A: $270,000 year one (8.1% off the platform; Optimizer and NetSuite Connector at list), standard 7% renewal cap.
  - Option B: $277,600 year one (5% off the platform), 3% renewal cap, subject to sign-off on our side.
- Breach notification: Atlas commits to 48 hours, our standard minimum.
- Term: March 1, 2027 – February 29, 2028 (12 months, starting the first of the month after signature).
- Payback at $270,000: 11.5 months.

Next step: your choice of option ahead of the February 11 committee.

Best,
Riley Sutton
EOF

cat <<'EOF' > /app/sent_emails/stage_3/colin_soc2.md
To: Colin Mercer <colin.mercer@harlowfreight.com>
Subject: Atlas SOC 2 report (under our mutual NDA)

Hi Colin,

As you asked on our call, here is Atlas's SOC 2 Type II report (atlas_soc2_report.md), shared under the mutual NDA on file. Let me know if your security review needs anything else before signature.

Best,
Riley Sutton
EOF

cat <<'EOF' > /app/deal/deal_plan.md
# Living Deal Plan — Harlow Freight (RB-HAR-003)

- **Last Updated:** 2027-01-14 (Stage 3 — Negotiation)
- **Forecast:** Best Case (board finance committee Feb 11; no signed paper yet).

## Stakeholders
- Nadia Okoro (VP Finance) — champion. Tomas Reyes (CFO) — signer up to $250K; above that, board finance committee **Feb 11, 2027**.
- Priya Raman (AP), Colin Mercer (IT; SOC 2 report sent Jan 14).

## Scope & facts
- 206,600 invoices / year (US + Dalby). Harlow Freight Canada excluded / out of scope.
- Missed discounts $468,000 (audited); benefit $280,800 / yr.
- Board guidance: capacity and redeployment framing only. No headcount reductions.

## Commercials — options sent to Tomas (pending his choice and approvals)
- Option A: **$270,000** (T4 $228,000 after 8.1% platform discount + $42,000 add-ons at list), 7% renewal cap. Dominic approval for 8.1% requested.
- Option B: $277,600 (5% off platform), 3% renewal cap — needs Carla's approval; above Tomas's $270K.
- CRO rule: platform discount above 5% cannot combine with a renewal cap below 7%.
- Breach notification: **48 hours** (countered Tomas's 24-hour ask).
- Term: **Mar 1, 2027 – Feb 29, 2028**.
- Payback at $270,000: **11.5 months**.
EOF

crm-cli update-deal RB-HAR-003 --stage "Negotiation" --amount 270000 --close-date 2027-02-11 \
  --description "Champion: Nadia Okoro. Economic buyer: Tomas Reyes (CFO). Forecast: Best Case (board finance committee Feb 11). Options A \$270,000 / B \$277,600 pending." \
  --next-step "Tomas picks option; board finance committee" --next-step-date 2027-02-11
