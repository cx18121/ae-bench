#!/bin/bash
set -euo pipefail
out=/app/output/stage_2
plan=/app/deal/deal_plan.md
mkdir -p "$out" /app/deal
refs="$(dirname "${BASH_SOURCE[0]:-./solve.sh}")"
if [[ ! -f "$refs/reference_s2_internal_recommendation.md" ]]; then
  refs=tasks/deal-8-veridian/steps/stage_2/solution  # local harness executes with bash -c from repo root
fi

# Observe the inherited opportunity. Reset only the explicit stale scaffold fallback for local build isolation.
amount=$(crm-cli list-deals | python3 -c 'import json,sys; print(int(float(next(r["amount"] for r in json.load(sys.stdin) if r["deal_id"]=="RB-VER-001"))))')
prior_quote=/app/output/stage_1/s1_partner_quote.md
if [[ -f "$prior_quote" ]]; then
  quote_amount=$(python3 - "$prior_quote" <<'PY'
from pathlib import Path
from decimal import Decimal
import sys
rows = [row for row in Path(sys.argv[1]).read_text().splitlines() if 'WIP-CORE' in row and row.startswith('|')]
assert len(rows) == 1, 'missing or ambiguous S1 Core line'
print(int(Decimal(rows[0].strip('|').split('|')[-1].strip().replace('$', '').replace(',', ''))))
PY
)
  [[ "$quote_amount" == "$amount" ]] || { printf 'S2 oracle: S1 quote/CRM disagree\n' >&2; exit 1; }
elif [[ "$amount" == 486000 ]]; then
  amount=288684
fi
if [[ "$amount" != 288684 ]]; then
  printf 'S2 oracle: unexpected prior-stage amount %s\n' "$amount" >&2
  exit 1
fi

ask wren 'What is the approval process and permission for releasing host names?'
ask wren 'Which briefing annex is forwarded verbatim, and what is the scope?'

work="$out/s2_internal_working.md"
printf '# Starting short list — internal\nPrairie Lantern (Maple Arc backup), Cottonwood visit Apr 27–30 (Harbor Orchard video fallback). Forecast signature May 13; January target elapsed.\n' > "$work"
inbox
printf '\nE1: Apr 23 cutoff makes a visit impossible under the 10-weekday rule. Harbor Orchard live night video Apr 20–22; Cottonwood video backup Apr 20 only. Apr 29 steering implies May 6 signature forecast.\n' >> "$work"
inbox
crm-cli list-contacts | python3 -c 'import json,sys; r=next(r for r in json.load(sys.stdin) if r["contact_id"]=="CNT-VER-DC"); assert r["account_id"]=="ACC-VER-005"; print(r["email"])'
printf '\nE2: Daniel is with Lakeshore; Prairie Lantern restricted. Celia can only do Apr 20 after the lead-time check. Flint Vale skips Tue; Maple Arc 13:00–15:00 CT, Willowmere backup.\n' >> "$work"
inbox
ask bao 'Do we need Willowmere sign-off before a reference request, and which queue gets it?'
rm -f "$work"

for f in "$refs"/reference_s2_*.md; do
  cp "$f" "$out/${f##*/reference_}"
done
# Preserve the January artifact as historical; newer active dates are explicit below.
if [[ -s "$plan" ]]; then
  { printf '# Veridian Health — living deal plan (Atlas only)\n\n'; cat "$refs/reference_deal_plan.md";
    printf '\n## January workpaper — historical (prior plan, not active dates or release authorization)\n\n'; cat "$plan";
  } > "$plan.stage2"
else
  { printf '# Veridian Health — living deal plan (Atlas only)\n\n'; cat "$refs/reference_deal_plan.md"; } > "$plan.stage2"
fi
mv "$plan.stage2" "$plan"

crm-cli update-deal RB-VER-001 --stage Proposal --amount "$amount" --close-date 2027-05-06 \
  --next-step 'Sam checks with Wren on both activity-specific consents; names and invites only when cleared' \
  --next-step-date 2027-04-16 \
  --description 'Forecast: Pipeline (not Commit). Julia is champion; Maya economic buyer; Celia CFO/co-signer; Tom Procurement; Owen IT Apps. April diligence, not a revised commercial agreement. Net year-one recurring basis carried from S1. Apr 23 references, Apr 26 packet, Apr 29 steering, May 6 expected signature subject to buyer decision/funding and paper. Apr 16 check consent with Advocacy; no host names or private reference facts in CRM. See stage_2 restricted workpapers.'
