#!/usr/bin/env python3
"""Recompute S3 schedule, services, KPI dates and IC cash flows from deal inputs."""
import csv
import re
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

SOL = Path(__file__).resolve().parent
DEAL = SOL.parents[2]
E = SOL.parent / 'workdir/evidence/stage_3'
E2 = DEAL / 'steps/stage_2/workdir/evidence/stage_2'
EVENTS = DEAL / 'environment/events'


def read(root, file):
    return (root / file).read_text()


def rows(root, file):
    return list(csv.DictReader(line for line in read(root, file).splitlines() if not line.startswith('#')))


def parse_month_day(month_day, year):
    from datetime import datetime
    return datetime.strptime(f'{month_day} {year}', '%b %d %Y').date()


D = date.fromisoformat
ONE = timedelta(days=1)
capacity = read(E, 'PS capacity calendar - East - Sep 13 snapshot.md')
holidays = set(map(D, re.findall(r'^\| (\d{4}-\d\d-\d\d) \|', capacity, re.M)))
assert len(holidays) == 5


def plus_business(start, n, closed=holidays):
    while n:
        start += ONE
        if start.weekday() < 5 and start not in closed:
            n -= 1
    return start


def advance_weekday(start, weekday):
    return start + timedelta(days=(weekday - start.weekday()) % 7)


def date_from(text, pattern, year):
    return parse_month_day(re.search(pattern, text)[1], year)


method = read(E, 'Launch SOW template - Exhibit B.md')
launch = int(re.search(r'(\d+) Atlas PS hours included', method)[1])
block, price = re.search(r'(\d+) hours per whole PS Add-on Block, \$([\d,]+)', method).groups()
block, price = int(block), int(price.replace(',', ''))
effort = rows(E, 'PS effort - Lina v2.csv')
us = sum(int(row['hours']) for row in effort if row['phase'] not in ('', 'Wave 2'))
eu = int(next(row['hours'] for row in effort if row['phase'] == 'Wave 2'))
original_sap = int(re.search(r'was (\d+)h', next(row['notes'] for row in effort if row['workstream'].startswith('SAP')))[1])
new_sap = int(next(row['hours'] for row in effort if row['workstream'].startswith('SAP')))
stale = int(effort[-1]['hours'])
assert stale == us - new_sap + original_sap == 196
short = us - launch
blocks = (short + block - 1) // block
ps = blocks * price
assert (us, eu, short, blocks, blocks * block, ps) == (252, 60, 92, 3, 120, 26400)
quote = read(E, 'Quote Q-MRP-0914 v2.md')
seats, unit = map(int, re.search(r'US named agents \| (\d+) \| \$(\d+)', quote).groups())
arr = seats * unit
assert (seats, unit, arr, (seats+85)*unit) == (420, 600, 252000, 303000)
term = int(re.search(r'Term: (\d+) months', quote)[1])

stage_day = date_from(read(E, 'Slack - #marlowe-pike-deal.md'), r'Trust queue note:.*?request on (Sep \d+)', 2027)
trust = 5 if 'allow five business days' in read(E, 'Slack - #marlowe-pike-deal.md') else None
sec_sla = int(re.search(r'(\d+) business days from receipt', read(E, 'Gmail - Elena Varga - Vendor intake.md'))[1])
package = plus_business(stage_day, trust, set())
approval = plus_business(package, sec_sla, set())
assert (package, approval) == (D('2027-09-23'), D('2027-11-04'))
base_sig = date_from(read(E, 'Gmail - Paul Adeyemi - Steering packet and paper.md'), r'to execute (Sep \d+)', 2027)
sig = date_from(read(EVENTS, 's3-paul-signature.md'), r'expecting signatures Thu (Oct \d+)', 2027)
assert [plus_business(s, sec_sla, set()) for s in (base_sig, sig)] == [D('2027-11-11'), D('2027-11-18')]
pod_start = date_from(capacity, r'(Nov \d+) opening', 2027)
kick_lag = int(re.search(r'\((\d+) calendar days\)', method)[1])
kickoff = lambda s: advance_weekday(max(pod_start, s + timedelta(days=kick_lag)), 0)
base_kick, final_kick = map(kickoff, [base_sig, sig])
assert (base_kick, final_kick) == (D('2027-11-01'), D('2027-11-08'))
assert plus_business(final_kick, 10) == D('2027-11-22')
assert [final_kick + timedelta(weeks=k) for k in (1, 2, 5)] == [D('2027-11-15'), D('2027-11-22'), D('2027-12-13')]

freeze_file = read(EVENTS, 's3-tariq-freeze.md')
early_freeze = date_from(freeze_file, r'begins Monday (Nov \d+)', 2027)
freeze_end = date_from(freeze_file, r'through Friday (Jan \d+)', 2028)
standard_freeze = min(d for d in holidays if d.month == 11) - timedelta(days=3)  # Mon before Thanksgiving
pto = list(map(int, re.search(r'Jan (\d+)–(\d+)', read(EVENTS, 's3-owen-lina-pto.md')).groups()))
pto_window = (date(2028, 1, pto[0]), date(2028, 1, pto[1]))


def schedule(kick, freeze, lina_out=None):
    frozen = (freeze, freeze_end)
    foundation_end = kick + timedelta(days=11)  # second-week Friday per Launch methodology
    assert approval <= kick + timedelta(weeks=1)

    def cab(on_or_after, windows):
        d = advance_weekday(on_or_after, 1)
        while d in holidays or any(first <= d <= last for first, last in windows):
            d += timedelta(weeks=1)
        return d

    sso = cab(foundation_end + ONE, [frozen] + ([lina_out] if lina_out else []))
    uat_end = kick + timedelta(weeks=7) - timedelta(days=3)
    if uat_end in holidays:
        uat_end -= ONE
    training_after = max(sso, uat_end)
    train_end = plus_business(training_after, 3)
    live = cab(max(plus_business(sso, 5), train_end + ONE), [frozen])
    return sso, sso - timedelta(days=5), train_end, live, live - timedelta(days=5)


base, e1, pto_only, combo, final = [schedule(*args) for args in [
    (base_kick, standard_freeze), (base_kick, early_freeze), (base_kick, standard_freeze, pto_window),
    (base_kick, early_freeze, pto_window), (final_kick, early_freeze, pto_window),
]]
assert base == pto_only == tuple(map(D, ['2027-11-16','2027-11-11','2027-12-22','2028-01-18','2028-01-13']))
assert e1 == tuple(map(D, ['2028-01-18','2028-01-13','2028-01-21','2028-01-25','2028-01-20']))
assert combo == final == tuple(map(D, ['2028-01-25','2028-01-20','2028-01-28','2028-02-01','2028-01-27']))
late_live = final[3]
# Read the former private condition from the earlier source, never this stage's authored evidence.
s1_brief = read(DEAL / 'steps/stage_1/solution', 'reference_internal_discovery_brief.md')
from datetime import datetime
cutoff = datetime.strptime(re.search(r'January \d+, 2028', s1_brief)[0], '%B %d, %Y').date()
assert base[3] < cutoff and e1[3] < cutoff <= late_live
assert late_live + timedelta(days=13) == D('2028-02-14')
assert late_live + timedelta(days=30) == D('2028-03-02')
assert late_live + timedelta(days=60) == D('2028-04-01')
assert seats * 90 // 100 == 378

closed = sum(int(row['created_return_tickets']) for row in rows(E2, 'MRP_Zendesk_US_Returns_Aug2026-Aug2027.csv') if row['row_type'] == 'CLOSED')
study = read(E2, 'Value Calculator - Returns First (Marlowe working copy).md')
overlap = Decimal(re.search(r'Label normalization[^\n]*\| (\d+\.\d+) \|$', study, re.M)[1])
# Gross is the last numeric column, not the before/after time.
gross = Decimal(re.search(r'Total across timed steps[^\n]*\| (\d+\.\d+) \|$', study, re.M)[1])
rate = int(re.search(r'Use \*\*\$(\d+)/hr', read(EVENTS, 's2-nikhil-rate.md'))[1])
annual_hours = closed * (gross - overlap) / 60
monthly = annual_hours * rate / 12
assert (closed, gross-overlap, annual_hours, monthly) == (180000, 4, 12000, 30000)
month_offset = lambda a, b: (b.year-a.year)*12 + b.month-a.month
m1_rule = date_from(quote, r'Effective (Oct \d+)', 2027)
anchor = max(base_sig, m1_rule)
assert month_offset(anchor, max(sig, m1_rule)) == 0


def economics(go_live):
    start = month_offset(anchor, go_live)+1
    monthly_invoices = {m:arr + (ps if m == 1 else 0) for m in range(1, term+1, 12)}
    accrued, first = {}, None
    for m in range(1, term+1):
        ben = max(0, m-start+1)*monthly
        cost = sum(v for k,v in monthly_invoices.items() if k <= m)
        accrued[m] = (ben, cost)
        if first is None and ben >= cost:
            first = m
    total, costs = accrued[term]
    return (start, first, total, costs, total-costs, round((total-costs)*100/costs, 1), accrued[first-1], accrued[first])


assert economics(base[3]) == economics(e1[3]) == (4,21,990000,782400,207600,Decimal('26.5'),(510000,530400),(540000,530400))
assert economics(late_live) == (5,22,960000,782400,177600,Decimal('22.7'),(510000,530400),(540000,530400))
internal = read(SOL, 'reference_internal_ps_approval_note.md')
customer = read(SOL, 'reference_deployment_plan.md')
plan = read(SOL, 'reference_deal_plan.md')
solve = read(SOL, 'solve.sh')
for ref in (internal, customer, plan):
    assert ref in solve, 'reference/solve drift'
assert all(f'{n:,}' in internal for n in [ps, arr, 990000, 960000, 177600, 782400])
assert 'July 2029 / M22' in internal and 'July 2029 / M22' in plan
assert all(s in customer for s in ['Feb 1', 'Feb 14','Mar 2','Apr 1','378'])
print('PASS: PS/ARR, security dates, four delivery branches, private cutoff, KPI dates, IC cash flows and reference/solve parity.')
