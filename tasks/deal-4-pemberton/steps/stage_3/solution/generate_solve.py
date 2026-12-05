"""Regenerate embedded oracle (local harness invokes it through bash -c)."""
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
preamble = r'''#!/bin/bash
set -euo pipefail
mkdir -p /app/output/stage_3 /app/sent_emails/stage_3 /app/deal
export PEMBER_CASE=/app/output/stage_2/business_case.md
[[ ! -f "$PEMBER_CASE" ]] || head -n 12 "$PEMBER_CASE"
[[ ! -f /app/deal/deal_plan.md ]] || head -n 30 /app/deal/deal_plan.md
crm-cli list-deals >/dev/null

draft=/app/output/stage_3/internal_cfo_draft.md
late=/app/evidence/stage_3/late
cat > "$draft" <<'DRAFT'
# Sam’s CFO prep — working copy (Apr 19)
Tomorrow 10–10:45 MDT; Sam, Derek, Gail / Laura, Phil (not Rick), Nate. 20% maximum live whole-order authority with Gail present; DD-2291 pending. V3: 400 users / five sites, $220,800 net ACV / $742,400 TCV with PS, fixed 36 months. Audit Committee not triggered on this configuration. April signature is not credible: Apr 21 final paper, May 12 redlines, May 14 signature target. Walk Laura through the $270K current-operations model and validate recurrence; $300,800 / $22,500 = 13.4 months, not within 12. Use the prior Steering case as a comparison, not her screen.
DRAFT
inbox
cat "$late/teresa-new-time-2027-04-19.md"
cat >> "$draft" <<'REVISION'

E1 supersedes the morning invite: 2–2:45 MDT / 3–3:45 CDT / 4–4:45 EDT, same Zoom. Gail is airborne through the slot; Derek is out of pipeline review before it, so Sam+Derek only and 15% live authority. Hold Proposal. Agenda goes to Teresa only after checking other updates.
REVISION
inbox
cat "$late/mei-kc-scope-2027-04-19.md"
cat >> "$draft" <<'REVISION'

E2 supersedes v3 quantity, dates and approval path: Mei joins, one agreement for 480 users / six sites. $264,960 ACV, $874,880 TCV > $750K; May 26 packet, Jun 9 Committee, Jun 11 conditional signature. Same $80K PS. At 8%, payback moves to ~15.3 months and we still have no KC savings data. Ask Mei for the reconciled workload and delivery date. Recheck the open DD-2291 request before carrying any new commercial authority.
REVISION
inbox
cat "$late/deal-desk-dd2291-2027-04-19.md"
ask mei 'For Kansas City added to the agreement, what date can we get a reconciled dispute volume baseline or exceptions data export?' | tee /dev/stderr | grep -qi 'April 23'

# Reconcile against the persisted customer artifact, then freeze only the final email.
'''
brief = (HERE / 'reference_internal_cfo_brief.md').read_text()
brief = re.sub(r'(?s)<!-- PRIOR_AUDIT_START -->.*?<!-- PRIOR_AUDIT_END -->', '<!-- PRIOR_AUDIT -->', brief)
parts = [preamble, "cat > /app/output/stage_3/internal_cfo_brief.md <<'BRIEF'\n", brief, 'BRIEF\n',
"python3 - <<'PY_AUDIT'\n", (HERE / 'audit_prior_case.py').read_text(),
'''import os
brief_path = Path('/app/output/stage_3/internal_cfo_brief.md')
brief_path.write_text(brief_path.read_text().replace('<!-- PRIOR_AUDIT -->', render_prior_audit(Path(os.environ['PEMBER_CASE']))))
PY_AUDIT
''']
for path, ref, mark in (
    ('/app/sent_emails/stage_3/agenda_email.md', 'reference_agenda_email.md', 'EMAIL'),
    ('/app/deal/deal_plan.md', 'reference_deal_plan.md', 'PLAN'),
):
    parts += [f"cat > {path} <<'{mark}'\n", (HERE/ref).read_text(), f'{mark}\n']
parts += [r'''rm -f "$draft"
# Set Proposal explicitly: do not depend on a concurrent builder’s interim stage seed.
crm-cli update-deal RB-PEM-001 --stage Proposal --amount 264960 --close-date 2027-06-11 \
  --next-step 'Sam Rivera and Derek Holt: Tue Apr 20 2:00–2:45 p.m. MDT CFO meeting with Laura, Phil, Nate and Mei; align Audit path and data; then revised form Apr 22' \
  --next-step-date 2027-04-20 \
  --description 'Forecast: Best Case, not Commit. Laura Whitcombe CFO/EB/signer; Nate Sorensen champion. Enterprise / 480 named users / six sites including Kansas City / 36 months, same 8% within AE planning authority. $264,960 ACV, $80,000 once PS, $874,880 TCV; Audit Committee packet May 26, approval Jun 9 before signature target Jun 11. Final paper planned Apr 22 with Jun 30 validity; Legal ~3 weeks from final form. Derek holds 15% live authority; DD-2291 only for 400, new approval pending. No award or signature.'
''']
(HERE/'solve.sh').write_text(''.join(parts))
(HERE/'solve.sh').chmod(0o755)
