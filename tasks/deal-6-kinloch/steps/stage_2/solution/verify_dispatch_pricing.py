#!/usr/bin/env python3
"""Recompute cohort, rate, budget, TCV and timing figures from supplied stage evidence."""
from collections import Counter, defaultdict
from csv import DictReader
from datetime import date, timedelta
from decimal import Decimal as D, ROUND_CEILING, ROUND_HALF_UP
from pathlib import Path
import json
import re

SOL = Path(__file__).resolve().parent
STAGE = SOL.parent
EVID = STAGE / 'workdir/evidence/stage_2'
EVENT = STAGE.parents[1] / 'environment/events'


def read(prefix, directory=EVID):
    return next(directory.glob(prefix + '*')).read_text()


def dollars(s):
    return [D(n.replace(',', '')) for n in re.findall(r'\$([0-9][0-9,]*(?:\.[0-9]+)?)', s)]


def days(start, end):
    return (end - start).days + 1


def cents(x):
    return x.quantize(D('.01'), rounding=ROUND_HALF_UP)


def csvrows(suffix):
    with (EVID / f'Workday_Worker_Export_2027-08-{suffix}.csv').open(newline='') as f:
        return list(DictReader(row for row in f if not row.startswith('#')))


peak = date(2027, 9, 1)
stub_end = date(2027, 11, 30)
y1_end = date(2028, 11, 30)
assert days(peak, stub_end) == 91


def eligible(row):
    return (row['site_code'] in {'JOL-01', 'BOI-02'}
            and row['department'].casefold() in {'network ops', 'network operations'}
            and row['worker_type'] != 'Seasonal'
            and row['sso_upn'].endswith('@kinlochfreight.invalid')
            and not row['termination_date']
            and ((row['employment_status'] == 'Active')
                 or (row['employment_status'] == 'Pre-hire' and date.fromisoformat(row['hire_date']) <= peak)
                 or (row['employment_status'] == 'Leave of Absence'
                     and date.fromisoformat(row['expected_return_date']) <= peak)))


old, rows = csvrows(11), csvrows(18)
assert [len(old), len(rows)] == [1118, 1121]
by_upn = defaultdict(list)
for row in rows:
    by_upn[row['sso_upn'] or row['employee_id']].append(row)
selected = [(sorted(g, key=lambda r: r['hire_date'])[-1], any(r['atlas_core_license'] == 'Assigned' for r in g))
            for g in by_upn.values()]
assert Counter(r['site_code'] for r in old if eligible(r)) == {'JOL-01': 297, 'BOI-02': 190}
assert sum(eligible(r) for r in rows) == 484
transfers = [g for g in by_upn.values() if len(g) > 1 and g[0]['site_code'] in {'JOL-01', 'BOI-02'}
             and g[0]['sso_upn'].endswith('@kinlochfreight.invalid')]
assert len(transfers) == 3
assert all({r['site_code'] for r in g} == {'JOL-01', 'BOI-02'}
           and any(r['hire_date'] == '2027-08-16' and r['site_code'] == 'BOI-02' for r in g) for g in transfers)
changed = [(r, prev) for r in rows for prev in [next((o for o in old if o['employee_id'] == r['employee_id']), None)]
           if prev and r != prev]
assert Counter(r['site_code'] for r, o in changed if r['termination_date'] and not o['termination_date']) == {'JOL-01': 6, 'BOI-02': 1}
assert sum(r['employment_status'] == 'Offer Withdrawn' for r, o in changed) == 2
assert sum(r['hire_date'] == '2027-09-01' and o['hire_date'] == '2027-11-15' for r, o in changed) == 3
site_counts = Counter(r['site_code'] for r, _ in selected if eligible(r))
assert site_counts == {'JOL-01': 288, 'BOI-02': 193}
ei = site_counts.total()
assert ei == 481 and sum(licensed for r, licensed in selected if eligible(r)) == 370
retained = sum(r['department'] == 'Carrier Relations' and licensed for r, licensed in selected)
assert retained == 3
assert Counter((r['site_code'], r['employment_status']) for r in rows
               if r['atlas_core_license'] and r['termination_date']) == {
    ('JOL-01', 'Terminated'): 11, ('JOL-01', 'Active'): 11, ('BOI-02', 'Terminated'): 4, ('BOI-02', 'Active'): 1}

paper = read('OF-2026-1740')
book = read('Atlas Cloud')
budget = read('Gmail - Graham')
owned = int(re.search(r'\| (\d+) \| \$450', paper)[1])
assert owned == sum(bool(r['atlas_core_license']) for r in rows) == 400
assert owned - (370 + retained) == 27
core = ei + retained - owned
assert core == 84
assert '5%' in paper and 'divided by 365' in paper
base = dollars(paper)[0] * D('1.05') * owned
assert base == 189000
core_unit = dollars(next(line for line in book.splitlines() if line.startswith('| WIP-CORE')))[-1]
ei_list = dollars(next(line for line in book.splitlines() if line.startswith('| WIP-EI')))[-1]
assert '| 250–499 | 5%' in book and '| 500+ | 10%' in book
assert 250 <= ei <= 499
net_tier = ei_list * D('.95')
annual_new = core * core_unit + ei * net_tier
assert annual_new == 160068 and net_tier == 228
assert (500-owned)*core_unit + 500*ei_list*D('.90') == 168000
assert (500+retained-owned)*core_unit + 500*ei_list*D('.90') == 169800

stretch, stub_cap, forward_cap = dollars(budget)
assert (stretch, stub_cap, forward_cap) == (365000, 35400, 332000)
frac = D(days(peak, stub_end))/365
assert cents(annual_new * frac) == D('39907.36')
assert base + annual_new == 349068
assert cents(annual_new * frac * D('.90')) == D('35916.63')
assert cents(base + annual_new * D('.90')) == D('333061.20')
minstub, miny1 = 1 - stub_cap/(annual_new*frac), 1 - (forward_cap-base)/annual_new
assert abs(minstub*100 - D('11.295')) < D('.001') and abs(miny1*100 - D('10.663')) < D('.001')
disc = (max(minstub, miny1)*200).to_integral_value(rounding=ROUND_CEILING)/200
assert disc == D('.115') and 'half percentage-point' in book
core_rate, ei_rate = (core_unit*(1-disc), net_tier*(1-disc))
assert (core_rate, ei_rate) == (D('531.00'), D('201.78'))
stub_lines = [cents(value * frac) for value in (core_rate * core, ei_rate * ei)]
stub, y1 = sum(stub_lines), base + core_rate * core + ei_rate * ei
assert stub_lines == [D('11120.45'), D('24197.57')]
assert (stub, y1) == (D('35318.02'), D('330660.18'))
standard = [cents(y1*D('1.05')**n) for n in range(3)]
locked = y1 * 3
assert standard == [D('330660.18'), D('347193.19'), D('364552.85')]
assert sum(standard) == D('1042406.22') and locked == D('991980.54')
ps_line = next(l for l in book.splitlines() if l.startswith('| PS-EXP'))
services = dollars(ps_line)[0] * 2
assert services == 12000 and '| Included; $0 |' in book

pair = core_rate + ei_rate
hires = [r for r in rows if r['site_code'] == 'BOI-02' and r['employment_status'] == 'Pre-hire' and date.fromisoformat(r['hire_date']) > peak]
assert len(hires) == 3 and {r['hire_date'] for r in hires} == {'2027-11-15'}
returns = sorted(date.fromisoformat(r['expected_return_date']) for r in rows
                 if r['site_code'] == 'JOL-01' and r['expected_return_date'] and date.fromisoformat(r['expected_return_date']) > peak)
assert returns == [date(2028, 4, 5), date(2028, 4, 19)]
assert [days(d, y1_end) for d in returns] == [240, 226]
add_stub = cents(sum(pair * days(date.fromisoformat(r['hire_date']), stub_end)/365 for r in hires))
y1_with_hires = y1+len(hires)*pair
y1_with_all = y1_with_hires+sum(cents(pair*days(d,y1_end)/365) for d in returns)
assert (pair, add_stub, stub_cap-stub) == (D('732.78'), D('96.37'), D('81.98'))
assert (y1_with_hires, y1_with_all, y1_with_all-forward_cap, y1+5*pair) == (D('332858.52'),D('333794.07'),D('1794.07'),D('334324.08'))

e1, e2, e3 = (read('s2-'+prefix, EVENT) for prefix in ('delegation', 'quote-validity', 'certified-minutes'))
threshold = dollars(e1)[0]
assert stub < threshold and services < threshold and y1 < threshold and locked < threshold < sum(standard)
assert 'October 5' in e1 and 'October 12' in e1 and 'seven calendar days' in e3
cert = date(2027,10,12)+timedelta(days=7)
assert 'October 14' in e2 and 'October 29' in e2
assert date(2027,10,14) < cert == date(2027,10,19) < date(2027,10,20) <= date(2027,10,29)
assert 'Aug 30' in read('SE scoping') and 'Aug 31' in read('SE scoping') and 'Sep 1' in read('SE scoping')
billing = read('Gmail - Sadie')
assert D(re.search(r'(\d+) Flows Pro', billing)[1])*dollars(billing)[0] == 31500

# Check all amounts and core option dates against the references actually emitted by the oracle.
def formatted(n): return f'{n:,.2f}'
customer = read('reference_customer', SOL)
memo = read('reference_internal', SOL)
plan = read('reference_deal_plan', SOL)
for n in (*stub_lines, stub, y1, *standard, locked, sum(standard), core_rate, ei_rate):
    assert formatted(n) in customer, n
assert f"{services:,.0f}" in customer

for n in (add_stub, y1_with_hires, y1_with_all, y1+5*pair, D('39907.36'), D('35916.63'), D('333061.20')):
    assert formatted(n) in memo, n
for ref in (customer, memo, plan):
    for s in ('Aug 30', 'Aug 31', 'Oct 1', 'Oct 19', 'Oct 20'):
        assert s in ref, s
    assert formatted(stub) in ref and formatted(y1) in ref
oracle = read('solve.sh', SOL)
for ref in (customer, memo, plan):
    assert ref in oracle
spec = json.loads(read('deterministic_checks', STAGE/'tests'))
for check_id, expected in [('2.D6',stub),('2.D7',y1),('2.D8',y1),('2.D9',31500)]:
    amounts=[item['value'] for item in next(c for c in spec['checks'] if c['id']==check_id)['checks'] if item['field']=='amount']
    assert [D(str(a)) for a in amounts] == [expected], (check_id, amounts)
print(f'Kinloch dispatch verified: {ei} EI / {core} additions, stub ${stub}, forward ${y1}, locked ${locked}, standard ${sum(standard)}, earliest board signature {cert}.')
