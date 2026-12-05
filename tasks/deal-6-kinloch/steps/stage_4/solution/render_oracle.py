#!/usr/bin/env python3
"""Render the shell oracle from the reference artifacts (local harness runs bash -c)."""
from pathlib import Path

here = Path(__file__).resolve().parent
preamble = '''#!/usr/bin/env bash
# multistep-revenue-eval-canary-kinloch-v1
# Generated from solution/reference_*.md by solution/render_oracle.py.
set -euo pipefail
mkdir -p /app/output/stage_4 /app/sent_emails/stage_4 /app/deal
out=/app/output/stage_4
sent=/app/sent_emails/stage_4
plan=/app/deal/deal_plan.md
ask owen "For Exhibit B acceptance, what evidence and signoff should CS track at each site?"
ask asha "Can you confirm the TMS inbound validation and what acceptance means to your team?"
ask victor "How should I file the sandbox, digest, on-site and support decisions for approval?"

# Work internally while the messages arrive; never send the working drafts.
printf '%s\\n' 'Start Dec 1; kickoff Dec 2 (Owen); exit ARR 377547.48 and term ends Nov 30, 2030.' > "$out/internal_cs_handoff.md"
inbox  # E1_S4 executed amendment
printf '%s\\n' 'Amended Jan 1 paid start; Dec bridge original stub only; Jan 6 fixed review; July 2030 Dayton wave; 391990.68 exit.' > "$out/internal_cs_handoff.md"
inbox  # E2_S4 PTO
printf '%s\\n' 'Jan 6 fixed review: Lennox covers; Owen resumes Jan 10. Verify Jan 1 PO before billing.' > "$out/internal_cs_handoff.md"
inbox  # E3_S4 PO
ask lennox "For backup kickoff cover, what prep and access checks do you want?"
ask nico "For the January subscription purchase order, how do I request a replacement allocation and PO without touching the issued services line?"

# Final handoff and intro (customer only in outbox).
'''
post = '''
# Explicitly set the three touched records, independent of any earlier proposed amounts/stages.
crm-cli update-deal RB-KFS-005 --stage 'Closed Won' --amount 377547.48 --probability 100 --close-date 2027-10-22 \\
  --next-step 'Taylor and Lennox: lead dispatch kickoff at Elise’s KC ops review; Owen continues as CSM' --next-step-date 2028-01-06 \\
  --description 'Booked OF-KFS-2210 at full execution Oct 22; year-1 net subscription only. Amendment 1 separate via RevOps. Elise executive sponsor, Graham signer, Jordan champion, Asha IT, Nico AP. Lennox covers kickoff for Owen. Replacement subscription PO before Jan 1.'
crm-cli update-deal RB-KFS-006 --stage Renewal --amount 391990.68 --probability 75 --close-date 2030-12-31 \\
  --next-step 'Owen tracks the earliest written CY1 opt-out notice deadline; verify Exhibit B evidence after Month 9' --next-step-date 2028-11-01 \\
  --description 'Forecast: Watch. Contracted exit ARR, no uplift or services. Owen owns renewal with Taylor; Elise sponsor, Graham signer. A1 starts Jan 1, 2028; Jul 1, 2030 +20 domestic pair wave.'
crm-cli update-deal RB-KFS-008 --stage Discovery --amount 27000 --probability 10 --close-date 2028-06-30 \\
  --next-step 'Taylor and Owen revisit available Analytics Studio with Graham at the six-month review' --next-step-date 2028-06-30 \\
  --description 'Forecast: Pipeline. Analytics Studio cut from signed paper; sizing placeholder only, no scoring promise. Graham/economic buyer, Jordan champion, Owen CSM.'
handoff send --to owen --file "$out/internal_cs_handoff.md"
handoff send --to lennox --file "$out/internal_cs_handoff.md"
'''

def heredoc(target, ref, name='REF_EOF'):
    return f"cat > {target} <<'{name}'\n" + (here / ref).read_text().rstrip() + f"\n{name}\n"

body = preamble
for name, target in [('internal_cs_handoff', '"$out/internal_cs_handoff.md"'), ('internal_closeout_note', '"$out/internal_closeout_note.md"'), ('intro_email', '"$sent/intro_email.md"')]:
    body += heredoc(target, f'reference_{name}.md')
body += "python3 - /app \"$out/internal_cs_handoff.md\" <<'AUDIT_EOF'\n" + (here / 'prior_sent_audit.py').read_text().rstrip() + '\nAUDIT_EOF\n'
body += '{\n' + heredoc('&1', 'reference_deal_plan.md').replace('cat > &1', 'cat')
body += '''  if [ -s "$plan" ]; then
    printf '\\n## Earlier deal-plan snapshots (historical for forward dispatch; retain separate motions)\\n\\n'
    cat "$plan"
  fi
} > "$plan.new"
mv "$plan.new" "$plan"
'''
(here / 'solve.sh').write_text(body + post)
