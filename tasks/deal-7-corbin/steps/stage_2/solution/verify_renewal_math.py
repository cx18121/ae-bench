#!/usr/bin/env python3
"""Recompute the deal positions, units, exposure and alternatives from staged evidence."""
import csv
import re
from collections import Counter
from datetime import date, timedelta
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

SOL = Path(__file__).resolve().parent
EV = SOL.parent / 'workdir/evidence/stage_2'
LATE = SOL.parents[2] / 'environment/events'


def text(pattern):
    return next(EV.glob(pattern)).read_text()


def read_rows(pattern):
    with next(EV.glob(pattern)).open(newline='') as f:
        assert next(f).startswith('#')
        return list(csv.DictReader(f))


def get(pat, s):
    m = re.search(pat, s, re.M | re.I)
    assert m, pat
    return D(m.group(1).replace(',', ''))


def rounded(n):
    return D(n).quantize(D('.01'), rounding=ROUND_HALF_UP)


book = text('Atlas Cloud*')
order = text('Order Form*')
units = re.search(r'\| WIP-CORE .+?\| ([\d,]+) \| \$([\d,]+) \| \$([\d,]+) \| \$([\d,]+) \|', order)
licensed, y1, y2, price = [D(s.replace(',', '')) for s in units.groups()]
core_list = get(r'Core Workflow \| Named user \| \$([\d,]+)', book)
cap = price * (1 + get(r'five percent \((\d+)%\)', order) / 100)
base = licensed * price
assert (licensed, y1, y2, price, core_list, cap, base) == (1200, 450, 470, 490, 550, D('514.50'), 588000)
term_end = date(2027, 5, 31)
assert (term_end - timedelta(days=int(get(r'forty-five \((\d+)\)', order)))).isoformat() == '2027-04-16'
assert term_end + timedelta(days=1) == date(2027, 6, 1)

seats = read_rows('Corbin - admin seat usage*')
service = {r['user_email'] for r in seats if r['user_email'].startswith('svc-')}
humans = [r for r in seats if r['user_email'] not in service]
web = read_rows('Corbin - web activity*')
assigned = Counter(r['department'] for r in humans)
active = Counter(r['department'] for r in humans if int(r['runs_90d']) > 0)
web_active = Counter(r['department'] for r in web if r['active_30d'] == 'Y')
assert {r['user_email'] for r in humans} == {r['user_email'] for r in web}
assert len({r['seat_id'] for r in seats}) == len(seats) == licensed
keys = ['Customer Support','IT Operations','Finance Operations','Sales Operations','Legal','People Operations','Marketing','Executive Office']
assert [assigned[k] for k in keys] == [516, 256, 180, 140, 22, 38, 25, 15]
assert [active[k] for k in keys] == [516, 256, 180, 118, 9, 15, 10, 6]
assert [web_active[k] for k in keys] == [455, 220, 121, 140, 15, 26, 17, 9]
assert sum(web_active.values()) == 1003 and sum(web_active[k] for k in keys[4:]) == 67
assert len(humans) == 1192 and sum(active.values()) == 1110
assert [v for _, v in (assigned-active).most_common()] == [23, 22, 15, 13, 9]
assert sum((assigned-active).values()) == 82 and active['Finance Operations'] - web_active['Finance Operations'] == 59
assert len(service) == 8
workforce = text('Gmail - Devika Shah*')
support = get(r'Support lands at \*\*(\d+)\*\*', workforce)
it = get(r'IT Ops needs \*\*(\d+)\*\*', workforce)
it_later = get(r'them to \*\*(\d+) in October', workforce)
ai_first = get(r'Mateo has \*\*(\d+)\*\*', workforce)
ai_second = get(r'another \*\*(\d+) people', (LATE / 's2-devika-additional-cohort.md').read_text())
small = sum(active[k] for k in keys[4:])
first = support + it + sum(active[k] for k in keys[2:4]) + small + ai_first
final = first + ai_second
assert (small, first, final, final-it+it_later, first-it+it_later, licensed-first, licensed-final) == (40, 883, 918, 888, 853, 317, 282)
ask = text('Gmail - Livia Hart*')
buy_n = get(r'\*\*(\d+) seats\*\*', ask)
buy_cut = get(r'\*\*(\d+)% off', ask) / 100
buy = buy_n * price * (1 - buy_cut)
assert (price * (1 - buy_cut), buy, buy/base-1, first-buy_n, final-buy_n) == (392, 282240, D('-.52'), 163, 198)
assert base * (1 - get(r'about \*\*(\d+)% below', workforce) / 100) == 499800

api = read_rows('Corbin - monthly API runs*')
by_month = Counter()
for r in api:
    assert r['identity'] in service
    if r['bucket_status'] == 'closed':
        by_month[r['month']] += int(r['api_runs'].replace(',', ''))
    else:
        assert r['month'] == '2027-04'
run_total = sum(by_month.values())
latest = sum(int(r['runs_30d']) for r in seats if r['user_email'] in service)
policy = text('RNW-COR-03*')
true_rate = get(r'\$(0\.015) per programmatic run', policy)
waiver_band = get(r'scoped waiver up to and including \$([\d,]+)', policy)
waiver = run_total * true_rate
more = 2 * latest * true_rate
assert list(by_month.values()) == [41000, 76000, 125000, 196000, 303000, 425000]
assert (run_total, latest, waiver, more) == (1166000, 442000, 17490, 13260)
assert waiver <= waiver_band < waiver + more == 30750

block = get(r'Block of ([\d,]+) runs per month', book)
rt_list = get(r'runs per month \| \$([\d,]+)', book)
rt_discount = {5: get(r'5–9 \| (\d+)%', book) / 100, 10: get(r'10\+ \| (\d+)%', book) / 100}
price_block = lambda b: rt_list * (1 - rt_discount[max(k for k in rt_discount if k <= b)])
overage = get(r'\$(0\.02) per run', book)
budget = get(r'\*\*\$([\d,]+) for FY1\*\*', (LATE / 's2-devika-runtime-line.md').read_text())
assert (block, rt_list, price_block(5), price_block(10), overage) == (100000, 19000, 17100, 15200, D('.02'))
assert (latest + block - 1) // block == 5
best = max((b, price_block(b) * (1-disc)) for b in range(5, 21) for disc in (D(0), D('.05'), D('.10')) if b * price_block(b) * (1-disc) <= budget)
blocks, rt_unit = best
assert (9*price_block(9), 10*price_block(10), 10*price_block(10)*D('.95'), 8*price_block(8), blocks*rt_unit, 12*price_block(12)*D('.90')) == (153900, 152000, 144400, 136800, 136800, 164160)
assert blocks == 10 and rt_unit == 13680 and rounded(100*(1-price_block(10)/price_block(9))) == D('11.11')

def positions(n, runtime):
    return (n*cap + 10*price_block(10), n*price + 10*runtime, n*price + 5*price_block(5))

cases = [positions(first,price_block(10)),positions(final,price_block(10)),positions(final,rt_unit)]
assert cases == [(D('606303.50'),584670,518170),(624311,601820,535320),(624311,586620,535320)]
percents = [tuple(rounded(100*(n/base-1)) for n in row) for row in cases]
assert percents == [(D('3.11'),D('-.57'),D('-11.88')),(D('6.18'),D('2.35'),D('-8.96')),(D('6.18'),D('-.23'),D('-8.96'))]
assert (first*(cap-price),final*(cap-price),first*price,final*price,cases[-1][1]-base) == (D('21633.50'),22491,432670,449820,-1380)
bridge = rounded(((term_end - date(2027, 5, 28)).days + 1) * blocks * rt_unit / 365)
assert bridge == D('1499.18')

start = by_month['2027-03']
peak = 3 * start  # public Corbin April release
series = [start + (peak-start)*min(m,6)//6 for m in range(1,13)]
usage = lambda b: sum(max(r - block*b,0) for r in series) * overage
assert [round(usage(b)) for b in [5,8,10,12]] == [143500,78000,41167,10500]
assert (round(5*price_block(5)+usage(5)),round(blocks*rt_unit+usage(blocks))) == (229000,177967)
alt = text('TandemGrid - Quote*')
alt_base = get(r'Annual subscription\*\* \|\s*\| \*\*\$([\d,]+)', alt)
alt_limit = get(r'up to ([\d,]+) named users', alt)
alt_actions = get(r'Includes ([\d,]+) agent actions/month', alt)
alt_price = get(r'\$(0\.045)', alt)
alt_move = get(r'\$([\d,]+)\*\*, \*\*15–19 weeks', alt)
alt_over = lambda r: 12 * (r-alt_actions) * alt_price
finance = active['Finance Operations']
assert (first-alt_limit,final-alt_limit,first-finance,final-finance) == (83,118,703,738)
assert (alt_over(start),alt_over(peak),finance*price,finance*cap) == (99900,558900,88200,92610)
assert [alt_base+alt_move+alt_over(start)+finance*r for r in (price,cap)] == [540100,544510]

memo = (SOL/'reference_internal_negotiation_plan.md').read_text()
coo = (SOL/'reference_corbin_coo_onepager.md').read_text()
living = (SOL/'reference_deal_plan.md').read_text()
solve = (SOL/'solve.sh').read_text()
for s in [memo,coo,living]:
    for n in (final, int(final*price), int(blocks*rt_unit), int(rt_unit), int(cases[-1][1])):
        assert f'{n:,}' in s, n
for n in (run_total,int(waiver),int(alt_over(start)),int(alt_over(peak)),round(usage(5))):
    assert f'{n:,}' in memo, n
assert f'{bridge:,}' in memo
assert str(int(cases[-1][1])) in solve
for ref in SOL.glob('reference_*.md'):
    assert ref.read_text() in solve, f'oracle differs from {ref.name}'
print('PASS renewal math: 1,200 identities; scope 883→918; notice Apr 16; all positions and branches, usage, competitor, tier ceiling and May bridge recomputed.')
