#!/usr/bin/env python3
"""Recompute the deliberately rejected sizing and check event/plan anchors."""
from __future__ import annotations

import csv
import json
import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

solution = Path(__file__).resolve().parent
task = solution.parents[2]
evidence = task / 'environment/evidence/stage_1'
events = task / 'environment/events'

rates = (evidence / 'Atlas Enterprise price book and new-logo Deal Desk policy - 2027.md').read_text()
rate = int(re.search(r'Named licensed user / year \| \$(\d+)', rates)[1])
worksheet = (evidence / 'Working commercial inputs - v0.1 (unissued).md').read_text()
us = int(re.search(r'\| US tab \| (\d+)', worksheet)[1])
mx = int(re.search(r'\| Mont\. tab \| (\d+)', worksheet)[1])
count_stale = us + mx
assert re.search(rf'\| Combined \| {count_stale} \| {count_stale} × \${rate} = \${count_stale*rate:,}', worksheet)
activity = (events / 's1-nate-active-users.md').read_text()
months = re.findall(r'^\| (\w+) 2026 \| (\d+) \|', activity, re.M)
assert [m for m, _ in months] == 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
values = [int(count) for _, count in months]
peak, combined = max(values), sum(values)
assert (rate, us, mx, count_stale, peak, combined) == (600, 400, 100, 500, 386, 4017)
amounts = (peak * rate, combined * rate, count_stale * rate)
assert amounts == (231600, 2410200, 300000)
qual = (solution / 'reference_internal_qualification.md').read_text()
assert all(f'${amount:,}' in qual for amount in amounts)
assert f'**{peak:,}**' in qual and f'**{combined:,}**' in qual
assert 'both rejected' in qual and 'was never issued' in qual
recap = (solution / 'reference_customer_recap.md').read_text()
assert f'${rate} per named user per year' in recap
assert all(f'${amount:,}' not in recap for amount in amounts)

now = datetime(2027, 1, 21, 18, tzinfo=ZoneInfo('America/New_York'))
assert (task / 'environment/clock.txt').read_text().strip() == now.strftime('@%Y-%m-%d %H:%M:%S')
assert now.astimezone(ZoneInfo('America/Denver')).hour == 16
rubric = json.loads((solution.parent / 'tests/rubric.json').read_text())
assert rubric['as_of'] == now.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
manifest = json.loads((events / 'manifest.json').read_text())
chain = [event for event in manifest['events'] if event.get('stage') == 'stage_1']
assert [event['id'] for event in chain] == ['E1_S1', 'E2_S1', 'E3_S1']
assert [event.get('requires') for event in chain] == [None, 'E1_S1', 'E2_S1']
for event, minute in zip(chain, ('08', '15', '22')):
    assert f'4:{minute} PM MST' in (events / event['file']).read_text()

with (evidence / 'Calendar export - Central discovery holds.csv').open() as f:
    local_holds = {row['slot_id']: date.fromisoformat(row['date']) for row in csv.DictReader(f)}
budget = (events / 's1-nate-budget-calendar.md').read_text()
pto = (events / 's1-ian-pto.md').read_text()
assert 'Thursday, February 4' in budget and 'Wednesday, February 3' in budget
assert 'Mon Feb 1 through Fri Feb 5' in pto and 'Mon the 8th' in pto and 'Tue the 9th' in pto
last_pto = date(2027, 2, 5)
back = last_pto + timedelta(days=3)
review = back + timedelta(days=1)
assert local_holds['CAL-4501'].weekday() == 4
assert local_holds['CAL-4501'] == date(2027, 1, 29)
assert local_holds['CAL-4502'] == last_pto - timedelta(days=1)
assert local_holds['CAL-4503'] == last_pto
assert back.weekday() == 0 and review.weekday() == 1
assert all(d in recap for d in ('Jan 29', 'Feb 3', 'Feb 4 budget intake', f'Feb {back.day}', f'Feb {review.day}'))
assert [int(i) for i in re.findall(r'Feb (\d+)', recap.split('— Ian and Sam:')[1])] == [back.day, review.day]

script = (solution / 'solve.sh').read_text()
assert script.count('\ninbox # E') == 3
for name, target in {'customer_recap': 'sent_emails/stage_1/customer_recap.md',
                     'vendor_reply': 'sent_emails/stage_1/vendor_reply.md',
                     'internal_qualification': 'output/stage_1/internal_qualification.md',
                     'deal_plan': 'deal/deal_plan.md'}.items():
    expected = (solution / f'reference_{name}.md').read_text()
    assert f"cat > /app/{target} <<'REF_EOF'\n{expected}REF_EOF\n" in script, name
assert 'RB-PEM-001 --stage Discovery --amount 0 --close-date 2027-06-30' in script
assert 'RB-PEM-003 --stage "Closed Lost" --amount 0' in script
assert '--next-step-date 2027-01-29' in script
print(f'PASS: 12 activity months; peak {peak:,}, sum {combined:,}; rejected '
      f'${amounts[0]:,}, ${amounts[1]:,}, ${amounts[2]:,}; Feb {back.day}/{review.day} pilot; reference copies exact.')
