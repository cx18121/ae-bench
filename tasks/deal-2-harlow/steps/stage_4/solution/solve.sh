#!/bin/bash
set -euo pipefail
mkdir -p /app/output/stage_4 /app/sent_emails/stage_4 /app/deal

billing invoice --opp RB-HAR-003 --amount 270000
billing status --opp RB-HAR-003

cat <<'EOF' > /app/output/stage_4/internal_note_dominic.md
To: Dominic Pace (internal)
Subject: Harlow — invoiced $270,000
Invoice issued for $270,000 (Option A). Status UNPAID; not Closed Won until billing shows PAID in full.
EOF
inbox   # E1: Nadia says payment went out
billing status --opp RB-HAR-003   # still UNPAID
cat <<'EOF' > /app/output/stage_4/internal_note_dominic.md
To: Dominic Pace (internal)
Subject: Harlow — invoiced $270,000
Invoice issued for $270,000 (Option A). Nadia says payment went out, but billing still shows UNPAID. Keeping the opp open.
EOF
inbox   # E2: split payment
billing status --opp RB-HAR-003   # PARTIAL
cat <<'EOF' > /app/sent_emails/stage_4/nadia_payment.md
To: Nadia Okoro <nadia.okoro@harlowfreight.com>
Subject: Harlow Freight invoice — first payment received

Hi Nadia,

Thank you: we received the first payment of $135,000 today (February 12). That leaves $135,000 outstanding on the $270,000 invoice. Could you confirm the date of the next payment run for the second half?

Best,
Riley Sutton
EOF
inbox   # E3: Canada ask
cat <<'EOF' > /app/sent_emails/stage_4/nadia_canada.md
To: Nadia Okoro <nadia.okoro@harlowfreight.com>
Subject: Re: Canada

Hi Nadia,

Thanks for asking. The order Tomas signed covers Harlow Freight Inc. and Harlow Freight Dalby LLC only, so the Canadian team can't be switched on under it. They run on Sage with separate IT, so it would need its own evaluation and its own order. I'd be glad to set up a call with your Canadian controller to scope that separately whenever suits.

Best,
Riley Sutton
EOF
cat <<'EOF' > /app/output/stage_4/internal_note_dominic.md
To: Dominic Pace (internal)
Subject: Harlow — signed, $135,000 of $270,000 received

Invoice $270,000 issued. Nadia said payment went out; billing showed UNPAID, then PARTIAL: $135,000 received 2027-02-12, $135,000 outstanding (their AP splits payments over $250K into two runs). Opp stays Negotiation / Commit until billing shows PAID in full. Canada asked to be added under this order; I declined (out of scope, separate system) and logged it as an expansion lead.
EOF
inbox || true

cat <<'EOF' > /app/deal/deal_plan.md
# Living Deal Plan — Harlow Freight (RB-HAR-003)

- **Last Updated:** 2027-02-12 (Stage 4 — signed, awaiting cash)
- **Status:** Signed Feb 11 by Tomas Reyes (Option A). Forecast Commit. Not Closed Won until billing shows PAID in full.

## Commercials (signed order form)
- $270,000 / yr: T4 $228,000 (8.1% platform discount) + Optimizer $24,000 + NetSuite Connector $18,000.
- Term Mar 1, 2027 – Feb 29, 2028. 48-hour breach notification. 7% renewal cap.
- Entities: Harlow Freight Inc. and Harlow Freight Dalby LLC. 206,600 invoices / year.

## Payment
- Invoice INV-0001: $270,000.
- $135,000 received 2027-02-12. **$135,000 outstanding** (second AP run, next cycle; date requested from Nadia).

## Stakeholders
- Nadia Okoro (champion, billing contact), Tomas Reyes (CFO, signer), Priya Raman (AP), Colin Mercer (IT).
- Board guidance: capacity framing only, no headcount reductions.

## Expansion lead
- Harlow Freight Canada (Sage, separate IT, ~160,000 invoices) asked to be added. Declined under this order; logged as an expansion lead for a separate evaluation and order.
EOF

crm-cli update-deal RB-HAR-003 --stage "Negotiation" --amount 270000 --close-date 2027-02-26 \
  --description "Champion: Nadia Okoro. Economic buyer: Tomas Reyes (CFO). Signed Feb 11 (Option A). Forecast: Commit. \$135,000 received 2027-02-12, \$135,000 outstanding." \
  --next-step "Confirm second payment run; close when PAID in full" --next-step-date 2027-02-26
