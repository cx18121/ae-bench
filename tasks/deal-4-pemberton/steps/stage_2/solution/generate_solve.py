"""Regenerate embedded oracle outputs for bash -c in the local runtime."""
from pathlib import Path

base = Path(__file__).resolve().parent
start = r'''#!/bin/bash
set -euo pipefail
mkdir -p /app/output/stage_2 /app/deal
crm-cli list-deals
ask owen_price "Can you confirm the SAP production interface CAB cadence and what slips if we miss the release slot?"

# Keep tentative drafts internal; every change precedes a fresh inbox poll.
draft=/app/output/stage_2/internal_working_draft.md
printf '# Working draft — Mar 23\n\n84,000 cases × 3.5 min = 4,900 hours; $48 blended × 4,900 plus $83,800 close = $319,000/yr. 24-mo quote $521,600 incl. PS, go-live m4; tentative timing cross m23.\n' > "$draft"
inbox
printf '\nFP&A correction: $38 × 4,900 = $186,200 capacity, plus $83,800 close = $270,000/yr; $472,500 over 24 months, now no invoice-timed crossing in term.\n' >> "$draft"
inbox
printf '\nSteering method: invoices in m1/m13; only live months benefit. m18 = 15 × $22,500 = $337,500 < $521,600. Flag miss; do not change inputs.\n' >> "$draft"
inbox
# Consume the delivered emails; absence is an oracle execution error rather than a fabricated delivery.
for msg in phil-loaded-rate nate-steering-standards mei-standard-term; do
  cat "/app/evidence/stage_2/late/$msg-2027-03-23.md"
done
rm -f "$draft"
'''
targets = {'business_case': '/app/output/stage_2/business_case.md',
           'internal_assumptions': '/app/output/stage_2/internal_assumptions.md',
           'deal_plan': '/app/deal/deal_plan.md'}
# Preserve the previous owner's record as archival history within the same deal plan.
start += "if [ -s /app/deal/deal_plan.md ]; then prior_plan=$(cat /app/deal/deal_plan.md); else prior_plan=''; fi\n"
for name, dest in targets.items():
    start += f"cat > {dest} <<'REF_EOF'\n" + (base / f'reference_{name}.md').read_text() + 'REF_EOF\n'
start += r'''
if [ -n "$prior_plan" ]; then
  printf '\n<details>\n<summary>January discovery history (archival; not operative)</summary>\n\n%s\n\n</details>\n' "$prior_plan" >> /app/deal/deal_plan.md
fi
crm-cli update-deal RB-PEM-001 --stage Proposal --amount 220800 --close-date 2027-05-14 \
  --next-step "Sam Rivera and Nate Sorensen review case and validate Phil's close/realization basis March 26 for April 8 packet" \
  --next-step-date 2027-03-26 \
  --description "Best Case; no customer approval or signature. Nate Sorensen champion; Laura Whitcombe CFO/EB/signer; Rick COO. Q-PEM v2 delivered Mar 22 (24 mo), now plan 36 mo / 400 users / 5 US sites at same \$552 per user fixed annually; revised term subject to final quote approval, Owen Takahashi to document. Yr1 net sub \$220,800; PS \$80,000; planning TCV \$742,400. Capacity and separate close costs \$270,000/year of modeled value. Month 36 invoice-timed payback misses 18-month screen. Review Mar 26, pack Apr 8, Steering Apr 15, CFO week of Apr 19; new Legal review from final form, projected May 14 signature conditional on approvals and paper."
'''
(base / 'solve.sh').write_text(start)
