#!/usr/bin/env python3
"""Recompute S4 commercial, operational and AP branches directly from filed inputs."""
import calendar
import csv
import json
import re
from datetime import date, timedelta
from fractions import Fraction
from io import StringIO
from pathlib import Path

stage = Path(__file__).resolve().parents[1]
deal = stage.parents[1]
e = stage / 'workdir/evidence/stage_4'
events = deal / 'environment/events'

def read(pattern, folder=e):
    paths = list(folder.glob(pattern))
    assert len(paths) == 1, (folder, pattern)
    return paths[0].read_text()

def parsed(pattern, text):
    m = re.search(pattern, text)
    assert m is not None, pattern
    return m.group(1)

def n(s):
    return int(s.replace(',', ''))

def days(n):
    return timedelta(days=n)

def months(d, delta):
    y, m = divmod(d.year * 12 + d.month - 1 + delta, 12)
    return date(y, m + 1, min(d.day, calendar.monthrange(y, m + 1)[1]))

def find_day(d, weekday, ordinals):
    return next(d + days(i) for i in range(32)
                if (d + days(i)).weekday() == weekday and ((d + days(i)).day - 1)//7 + 1 in ordinals)

from datetime import datetime

def text_date(s):
    return datetime.strptime(s, '%B %d, %Y').date()

def fmt(d):
    return f'{d:%b} {d.day}, {d.year}'

of = read('*Order form*'); a = read('*Exhibit A*'); b = read('*Exhibit B*')
amend = read('s4-nadia-*', events); absence = read('s4-mei-*', events); ap = read('s4-eva-*', events)
rate = n(parsed(r'Rate: \*\*\$([\d,]+)', a))
mix = [tuple(map(int, v)) for v in re.findall(r'\| [123] \| (\d+) \| (\d+) \| (\d+) \|', a)]
assert len(mix) == 3 and len(set(mix)) == 1
clb, reno, us = mix[0]
assert clb + reno == us
start = max(map(date.fromisoformat, re.findall(r'\| (20\d\d-\d\d-\d\d) \d{2}:\d{2} \|', of)))
term = n(parsed(r'(\d+) months from effective date', of))
blocks = {'one': 1, 'two': 2, 'three': 3}[parsed(r'Launch and (\w+) additional', of)]
block_fee = n(parsed(r'USD ([\d,]+) per block', of))
arr, original_ps = us * rate, blocks * block_fee
periods = [months(start, i) for i in range(0, term, 12)]
y1 = arr + original_ps
original_tcv = len(periods) * arr + original_ps
base = text_date(parsed(r'of (February \d+, 2028) with', amend))
revised = text_date(parsed(r'with (February \d+, 2028)', amend))
revised_inv = text_date(parsed(r'invoiced (February \d+, 2028)', amend))
assert 'same interval' in amend and 'zero additional recurring charge' in amend
post_ps = original_ps + block_fee * {'one': 1}[parsed(r'Add (\w+) 40-hour', amend)]
post_tcv = len(periods) * arr + post_ps
end = months(start, term) - days(1)
new_end = end + (revised - base)
assert 'first/third Thursday' in read('CS Handoff*')
review0 = find_day(base, 3, (1, 3)); review1 = find_day(revised, 3, (1, 3))
leave_start = date(revised.year, 2, int(parsed(r'Feb (\d+)–', absence)))
leave_end = date(revised.year, 2, int(parsed(r'–(\d+) inclusive', absence)))
return_date = find_day(leave_end + days(1), 0, (1, 2, 3, 4, 5))
assert review0 < leave_start <= review1 <= leave_end
assert f'Mon Feb {return_date.day}' in absence

cab = read('Gmail - Tariq*'); launch = text_date(parsed(r'Sent:\*\* Wed (Feb \d+, \d+)', cab).replace('Feb ', 'February ')) - days(1)
assert 'closed last night' in cab
assert 'Day 30 and Day 60' in b
threshold = int(parsed(r'Weekly active ≥(\d+)%', b)) * us // 100
stats = list(csv.DictReader(StringIO('\n'.join(line for line in read('*.csv').splitlines() if not line.startswith('#')))))
site = {r['site']: Fraction(int(r['engaged']), int(r['eligible'])) for r in stats if r['row_type'] == 'SITE'}
raw = next(r for r in stats if r['row_type'] == 'COMBINED')
raw_share = Fraction(int(raw['engaged']), int(raw['eligible']))
weighted = (clb * site['Columbus'] + reno * site['Reno']) / us
assert raw_share > Fraction(threshold, us) > weighted

# Get the cutoff from the original S1 source, not the S4 packet or a hard-coded key.
fye = text_date(parsed(r'fiscal year ends Saturday, (January \d+, \d+)\.',
                       read('Internal - Rachel*', deal / 'environment/evidence/stage_1')))
assert parsed(r'\bon `(PR-\d+)`', ap) in read('Internal - Rachel*', deal / 'environment/evidence/stage_1')
po_amount = n(parsed(r'USD ([\d,]+)', ap)); draft_date = date(launch.year, 1, int(parsed(r'Jan (\d+) on the draft', ap)))
assert draft_date < fye < launch < revised_inv and po_amount == post_ps - original_ps
assert 'draft only' in ap

cap = rate * (100+int(parsed(r'more than (\d+)%', of))) // 100
pricing = int(parsed(r'at least (\d+) calendar days before initial term end', of))
nonrenew = int(parsed(r'non-renewal at least (\d+) calendar days', of))
optout = int(parsed(r'notice at least (\d+) calendar days before that year ends', of))
cy1_end = periods[1] - days(1); month9_end = months(start, 9) - days(1)
six = months(start, 6) - days(1)
assert len(periods) == 3
assert all(x.month == start.month and x.day == start.day for x in periods)
assert (new_end - end).days == 14 and (revised_inv - launch).days == 15
assert y1 == 278400 and original_tcv == 782400 and post_tcv == 791200
assert round(float(weighted*100), 1) == 85.3 and threshold == 378

solution = stage / 'solution'
handoff = (solution / 'reference_internal_cs_handoff.md').read_text()
intro = (solution / 'reference_customer_intro_email.md').read_text()
solve = (solution / 'solve.sh').read_text()
assert solve.count('\ninbox ') == 3
for filename in solution.glob('reference_*.md'):
    assert filename.read_text() in solve, f'oracle/reference divergence: {filename.name}'
for value in (arr, original_ps, y1, original_tcv, post_ps, post_tcv, cap, cap * us, arr * (len(periods)-1), po_amount):
    assert f'${value:,}' in handoff, f'handoff misses {value}'
for value in (new_end, new_end+days(1), new_end-days(pricing), new_end-days(nonrenew),
              end-days(pricing), end-days(nonrenew), cy1_end, cy1_end-days(optout), month9_end, six,
              launch+days(30), launch+days(60)):
    assert fmt(value) in handoff, f'handoff misses {value}'
assert f'{launch:%b} {launch.day} US go-live' in handoff and f'invoice date {revised_inv:%b} {revised_inv.day}' in handoff
assert f'February {review1.day}, 9:00' in intro and f'February {return_date.day}' in intro
assert 'Sam Whitaker' in intro and not any(k in intro for k in ('PR-17', '$', '4500-57218'))

spec = json.loads((stage/'tests/deterministic_checks.json').read_text())
checks = {c['id']: c for c in spec['checks']}
want = {2:arr, 3:start.isoformat(), 5:review1.isoformat(), 6:review0.isoformat(),
        8:new_end.isoformat(), 9:end.isoformat(), 10:(cy1_end-days(optout)).isoformat()}
for key, val in want.items():
    assert checks[f'4.D{key}']['value'] == val, (key,val)
assert any(c.get('field') == 'closing_date' and c['value'] == six.isoformat() for c in checks['4.D11']['checks'])
assert checks['4.D7']['checks'][1]['value'] == arr
# Check which date and recipient checks exist in each naturally reachable branch.
for delivered, active in [([], {6,9}), ([1], {5,8}), ([1,2], {5,8,14}), ([1,2,3], {5,8,14})]:
    ds = {f'E{i}_S4' for i in delivered}
    def gated(i):
        key, _, polarity = checks[f'4.D{i}']['when'].partition('_not_delivered')
        return (key not in ds) if polarity or '_not_delivered' in checks[f'4.D{i}']['when'] else key.removesuffix('_delivered') in ds
    assert {i for i in (5,6,8,9,14) if gated(i)} == active
    assert 'when' not in checks['4.D15'], 'No invoice on either E3 branch'
print(f'S4 answers verified: {arr:,} ARR; {post_tcv:,} amended TCV; {float(weighted):.2%} weighted adoption; all four event branches')
