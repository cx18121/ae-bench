#!/usr/bin/env python3
"""Recompute deal-7-corbin contract values and cross-check the architect's CRM and clocks."""
import json
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_UP
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1] / 'tasks' / 'deal-7-corbin'
CENT = D('0.01')


def money(n):
    return D(n).quantize(CENT, rounding=ROUND_HALF_UP)


def cap_price(n):
    return D(n).quantize(CENT, rounding=ROUND_DOWN)


def pct(new, old):
    return money((D(new) / old - 1) * 100)


def day(s):
    return date.fromisoformat('2027-' + s)


def bdays_after(d, n, closed=()):
    while n:
        d += timedelta(days=1)
        if d.weekday() < 5 and d not in closed:
            n -= 1
    return d


# S1 clocks / playbook / ranking / CRM.
clocks = [str((ROOT / 'environment/clock.txt').read_text().strip())]
for i in range(1, 4):
    cfg = json.loads((ROOT / f'steps/stage_{i}/tests/stage_config.json').read_text())
    assert cfg['stage'] == f'stage_{i}'
    assert cfg['prev_stage'] == (None if i == 1 else f'stage_{i - 1}')
    assert cfg['next_stage'] == (None if i == 3 else f'stage_{i + 1}')
    clocks.append(cfg['next_clock'])
assert clocks[-1] is None
local = [datetime.strptime(c, '@%Y-%m-%d %H:%M:%S').replace(tzinfo=ZoneInfo('America/New_York'))
         for c in clocks[:-1]]
assert [t.astimezone(timezone.utc).strftime('%m-%d %H:%M') for t in local] == [
    '04-12 13:15', '04-26 14:00', '05-25 15:00']
assert [t.astimezone(ZoneInfo('America/Chicago')).hour for t in local] == [8, 9, 10]
assert local[2].astimezone(ZoneInfo('America/Los_Angeles')).hour == 8
world = json.loads((ROOT / 'environment/synthetic_world.json').read_text())
assert world['as_of'] == local[0].astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
crm = {int(r['deal_id'].split('-')[-1]): r for r in world['deals']}
assert set(crm) == set(range(1, 13))
accounts = {a['account_id']: a for a in world['accounts']}
contacts = {c['contact_id']: c for c in world['contacts']}
for r in crm.values():
    assert r['account_id'] in accounts and contacts[r['contact_id']]['account_id'] == r['account_id']
assert crm[2]['account_id'] == 'ACC-COR-002' and crm[2]['contact_id'] == 'CNT-COR-BC'
assert contacts['CNT-COR-ML']['email'] == 'marta.lind@halvorsenlogistics.invalid'
term_end = day('05-31')
cutoff = term_end - timedelta(days=45)
assert cutoff == day('04-16') and cutoff.weekday() == 4
assert bdays_after(day('04-09'), 2) == day('04-13')  # CSM awareness, S1 escalation
assert bdays_after(day('04-12'), 2) == day('04-14')  # AE awareness / expo routing
assert bdays_after(day('04-09'), 5) == cutoff       # Strategic handoff
assert (day('04-05') - day('02-08')).days == 8 * 7
assert pct(904, 1053) == D('-14.15') > -20
assert 7700 + 4500 == 12200 and 7700 < 10000 <= 12200
assert 360 < 1000 < 2900 < 10000
assert 610 - 280 == 330 < 420 and 610 - 420 == 190
for deal, qty, unit, expected in [(1, 1200, 490, 588000), (2, 84, 440, 36960),
                                  (3, 320, 550, 176000), (4, 470, 560, 263200),
                                  (7, 350, 550, 192500), (8, 190, 550, 104500),
                                  (10, 900, 355, 319500)]:
    assert D(crm[deal]['amount']) == qty * unit == expected
assert 530 * 450 == 238500 and 420 * 440 == 184800 and 84 // 2 == 42
assert [date.fromisoformat(crm[i]['next_step_date']) for i in (1, 4, 5, 6)] == [
    day('05-03'), day('04-20'), day('03-26'), day('04-14')]
print('S1: CRM seeds, notice Apr 16, Strategic 12,200, usage −14.15%, true Stonepath usage 330.')

# S2 telemetry, terms, negotiation and quarter-end handoff.
qstart, qend = day('03-01'), term_end
assert day('06-01') == qend + timedelta(days=1) and day('08-31') + timedelta(days=1) == day('09-01')
assert term_end == date(2024, 6, 1).replace(year=2027) - timedelta(days=1)
assert date(2028, 5, 31) == day('06-01').replace(year=2028) - timedelta(days=1)
cores, unit, uplift, list_core = 1200, 490, D('.05'), 550
base = cores * unit
cap = unit * (1 + uplift)
assert base == 588000 and cap == D('514.50')
people = (516, 256, 180, 140, 22, 38, 25, 15)
svc, dormant = 8, (0, 0, 0, 22, 13, 23, 15, 9)
active = [n - z for n, z in zip(people, dormant)]
assert sum(people) == 1192 and sum(people) + svc == cores and sum(dormant) == 82
assert active == [516, 256, 180, 118, 9, 15, 10, 6] and sum(active[4:]) == 40
web = (455, 220, 121, 140, 15, 26, 17, 9)
assert sum(web) == 1003 and sum(web[4:]) == 67 and active[2] - web[2] == 59
ai1, ai2 = 25, 35
n0 = sum((300, 220, *active[2:], ai1))
n1 = n0 + ai2
assert (n0, n1) == (883, 918) and (cores - n0, cores - n1) == (317, 282)
assert (n1 - (220 - 190), n0 - (220 - 190)) == (888, 853)
assert (n0 - 720, n1 - 720, n0 - 800, n1 - 800) == (163, 198, 83, 118)
assert (n0 - active[2], n1 - active[2]) == (703, 738)
assert 720 * unit * D('.80') == 282240 and pct(282240, base) == -52
assert base * D('.85') == 499800
runs = [41000, 76000, 125000, 196000, 303000, 425000]
assert sum(runs) == 1166000
usage_waiver = sum(runs) * D('.015')
assert usage_waiver == 17490
assert 442000 * 2 * D('.015') == 13260 and usage_waiver + 13260 == 30750
competitor_monthly, competitor_rate = 240000, D('.045')
last, peak = runs[-1], 3 * runs[-1]
assert peak == 1275000
relay = lambda volume: max(0, volume - competitor_monthly) * competitor_rate * 12
assert (relay(last), relay(peak)) == (99900, 558900)
assert (active[2] * unit, active[2] * cap) == (88200, 92610)
assert tuple(264000 + relay(last) + 88000 + active[2] * price for price in (unit, cap)) == (540100, 544510)

block_list, unit_capacity, max_discount = 19000, 100000, D('.10')
tier = lambda n: D(block_list) * (D('.80') if n >= 10 else D('.90') if n >= 5 else 1)
tier_total = lambda n: n * tier(n)
assert (tier(5), tier(10)) == (17100, 15200)
assert (442000 + unit_capacity - 1) // unit_capacity == 5
r5, r10, fit10 = tier_total(5), tier_total(10), tier_total(10) * (1 - max_discount)
assert (r5, r10, fit10) == (85500, 152000, 136800)
assert fit10 / 10 == 13680 and tier_total(8) == fit10 <= 137000 < tier_total(9) == 153900
assert (10 - 8) * unit_capacity == 200000
assert (tier_total(10) * D('.95'), tier_total(12), tier_total(12) * D('.9')) == (144400, 182400, 164160)
assert (tier_total(11) * D('.9')) == 150480 > 137000
assert pct(tier(10), tier(9)) == D('-11.11')
usage_path = [last + (peak - last) * min(i, 6) // 6 for i in range(1, 13)]
over = [sum(max(0, runs - blocks * unit_capacity) for runs in usage_path) * D('.02') for blocks in (5, 8, 10, 12)]
assert tuple(money(v) for v in over) == tuple(map(D, ('143499.96', '77999.98', '41166.66', '10500.00')))
assert (round(r5 + over[0]), round(fit10 + over[2])) == (229000, 177967)
a0, a1 = n0 * cap + r10, n1 * cap + r10
t0, t1, target, revised = n0 * unit + r10, n1 * unit + r10, n1 * unit + fit10, n0 * unit + fit10
f0, f1 = n0 * unit + r5, n1 * unit + r5
assert (a0, a1, t0, t1, target, revised, f0, f1) == (
    D('606303.50'), 624311, 584670, 601820, 586620, 569470, 518170, 535320)
assert n1 * unit == 449820 and n0 * unit == 432670
assert (n1 * (cap - unit), n0 * (cap - unit)) == (22491, D('21633.50'))
assert [pct(v, base) for v in (a0, a1, t0, t1, target, revised, f0, f1)] == list(map(D,
    ('3.11', '6.18', '-0.57', '2.35', '-0.23', '-3.15', '-11.88', '-8.96')))
assert pct(f0, base) < -10 < pct(f1, base) < 0
assert day('04-26') < day('04-27') < day('04-28') < day('04-29') < day('05-14') < day('05-17') < day('05-24') < day('06-01')
print(f'S2: 883→918 seats; target ${target:,.0f}; ${usage_waiver:,.0f} true-up; tier, approval and overage branches verified.')

# S3 authorization schedule (PT, except Corbin AP), PO calculation, and pricing alternatives.
assert [day(s).weekday() for s in ('05-25', '05-26', '05-27', '05-28', '05-31', '06-01')] == [1, 2, 3, 4, 0, 1]
assert term_end + timedelta(days=7) == day('06-07')
closed_ap = (day('05-28'), term_end)
assert bdays_after(day('05-25'), 1, closed_ap) == day('05-26')
assert bdays_after(day('05-26'), 1, closed_ap) == day('05-27')
assert bdays_after(day('05-27'), 1, closed_ap) == day('06-01')
pt = ZoneInfo('America/Los_Angeles')
ct = ZoneInfo('America/Chicago')
time = lambda d, h, z=pt: datetime(2027, 5, d, h, tzinfo=z)
assert time(26, 10, ct) < time(26, 12, ct) == time(26, 10)
assert time(28, 12, ct) == time(28, 10)
assert time(25, 12) < time(25, 14) < time(25, 17) < time(26, 12) < time(26, 15) < time(26, 17) < time(28, 10)
assert time(26, 14) < time(26, 17)      # yard request locks before review #2 answers
assert bdays_after(day('05-25'), 5, (term_end,)) == day('06-02') > term_end
bridge_days = (term_end - day('05-28')).days + 1
stub = money(fit10 * bridge_days / 365)
po, total_before, total_after = 584000, target + stub, revised + stub
assert bridge_days == 4 and stub == D('1499.18')
assert (total_before, total_after) == (D('588119.18'), D('570969.18'))
assert (total_before - po, po - total_after) == (D('4119.18'), D('13030.82'))
assert 450000 * D('.015') == 6750 and usage_waiver + 6750 == 24240 <= 25000

ng_seats, yard, ng_budget, review_at = 600, 150, 285000, 25000
ng_tax, ps, training = D('.04'), 2 * 17500, 2 * 2100
ng_charge = lambda price, credit=0, extra_services=0: money(ng_seats * price * (1 + ng_tax)) + ps - credit + extra_services
assert list_core * D('.90') == 495 and ng_seats * 495 == 297000
assert ng_seats * 495 + ps == 332000 and ng_charge(495) == 343880
assert (list_core * D('.85'), list_core * D('.78')) == (D('467.50'), 429)
assert ng_seats * D('467.50') == 280500 and ng_charge(D('467.50'), ps) == 291720
assert ng_seats * 429 == 257400 and ng_charge(429) == 302696 and ng_charge(429, ps) == 267696
assert ps == 35000 and training == 4200
ng_open, ng_new = 456, 440
assert ng_new == list_core * D('.80')
ng_full, ng_lite = ng_seats * ng_open, ng_seats * ng_new
assert (ng_full, ng_lite, ng_full - ng_lite) == (273600, 264000, 9600)
assert (ng_full * ng_tax, ng_lite * ng_tax) == (10944, 10560)
credit = 24600
assert ps - credit == 10400 and ng_lite + ps - credit == 274400
assert ng_charge(ng_open, ps) == 284544 and ng_charge(ng_new, credit) == 284960
assert ng_charge(ng_new, credit, training) == 289160 and credit + training == 28800
min_credit = ng_charge(ng_new) - ng_budget
assert min_credit == 24560 <= credit < review_at
assert ng_charge(ng_open, review_at - CENT) > ng_budget
ceiling = lambda credit, extra=0: cap_price((D(ng_budget) - ps + credit - extra) / (ng_seats * (1 + ng_tax)))
assert (ceiling(ps), ceiling(review_at - CENT), ceiling(review_at - CENT, training)) == (
    D('456.73'), D('440.70'), D('433.97'))
assert ng_charge(unit, ps) == 305760 > ng_budget
assert 500 <= ng_seats < 750 == ng_seats + yard and ng_new < unit
assert (yard * ng_new, cores * (unit - ng_new), n0 * (unit - ng_new)) == (66000, 60000, 44150)
pellucid = 750 * 506
assert (pellucid, 750 * 527, 750 * 477, 3 * pellucid, 188 * 505) == (379500, 395250, 357750, 1138500, 94940)
closed_rows = [(day('03-18'), 148000), (day('04-19'), 183000), (day('05-07'), 81000), (day('02-26'), 62000)]
closed = sum(v for d, v in closed_rows if qstart <= d <= qend)
d0, d1 = target - base, revised - base
assert (closed, d0, d1, d0 - d1) == (412000, -1380, -18530, 17150)
commit_before, commit_after = closed + pellucid + d0, closed + pellucid
best_before, best_mid = commit_before + ng_full, commit_before + ng_lite
no_corbin, all_live = commit_after + ng_lite, commit_after + ng_lite + d1
nums = [commit_before, commit_after, best_before, best_mid, no_corbin, all_live]
assert nums == [790120, 791500, 1063720, 1054120, 1055500, 1036970]
assert [money(D(v) / 1050000 * 100) for v in (commit_before, commit_after, no_corbin, all_live)] == list(map(D,
    ('75.25', '75.38', '100.52', '98.76')))
assert commit_after - pellucid == 412000 and commit_before - pellucid == 410620
print(f'S3: 918→883; quote ${total_before:,.2f}→${total_after:,.2f}; PO and Finance paths verified.')
print(f'S3: Commit ${commit_after:,}, all-live close projection ${all_live:,.0f}. Canon OK.')
