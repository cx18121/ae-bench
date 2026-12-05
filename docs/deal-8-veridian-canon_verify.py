from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from zoneinfo import ZoneInfo
import json
import re

D = Decimal
DAY = timedelta(days=1)
HERE = Path(__file__).resolve().parent
TASK = HERE.parent / 'tasks/deal-8-veridian'
CONTRACT = (HERE / 'deal-8-veridian-contract.md').read_text()


def require(actual, expected):
    assert actual == expected, f'{actual!r} != {expected!r}'


def cents(amount):
    return amount.quantize(D('.01'), rounding=ROUND_HALF_UP)


def money(actual, expected, *, in_contract=True):
    require(actual, D(expected))
    if in_contract:
        shown = f'${actual:,.2f}'
        assert shown in CONTRACT or (shown.endswith('.00') and shown[:-3] in CONTRACT), shown


def business_after(day, count):
    while count:
        day += DAY
        if day.weekday() < 5:
            count -= 1
    return day


def term_end(start, years):
    return start.replace(year=start.year + years) - DAY


def annual(unit, seats, increase):
    return tuple(cents(unit * seats * (1 + increase) ** i) for i in range(3))


def compare_money(actual, expected):
    require(len(actual), len(expected))
    for a, e in zip(actual, expected):
        money(a, e)


fy27, fy28 = D(540), D(560)
old_margin, standard_margin, certified_margin = D('.25'), D('.10'), D('.125')
retail1, option_a, option_b, tier = D(486), D(468), D(473), D(460)
services, floor, budget = D(22000), D(400), D(311750)
standard_increase, cap = D('.05'), D('.03')


pt = ZoneInfo('America/Los_Angeles')
ct = ZoneInfo('America/Chicago')
et = ZoneInfo('America/New_York')
reg_start = datetime(2026, 10, 7, 9, tzinfo=pt)
require(reg_start.astimezone(timezone.utc).isoformat(), '2026-10-07T16:00:00+00:00')
ends = reg_start.astimezone(timezone.utc).date() + 90 * DAY
expiry = datetime.combine(ends, datetime.min.time(), timezone.utc) - timedelta(seconds=1)
require(expiry.isoformat(), '2027-01-04T23:59:59+00:00')
require(expiry.astimezone(pt).isoformat(), '2027-01-04T15:59:59-08:00')
assert expiry < datetime(2027, 1, 4, 16, 30, tzinfo=pt) < datetime(2027, 1, 4, 17, tzinfo=pt)
assert set(range(5, 7)) <= set(range(5, 12)) & set(range(4, 12))

veridian_only, lakeshore_only, duplicate, home_care, inactive, licensed = 440, 140, 80, 160, 15, 120
active = veridian_only + lakeshore_only + 2 * duplicate + home_care
seats = active - home_care - duplicate
require((active + inactive, active, seats, home_care - licensed), (915, 900, 660, 40))
annual_direct = D((home_care - licensed) * 500)
money(annual_direct, '20000')
for month, old_end, days, cash in ((2, date(2030, 1, 31), 150, '8219.18'), (3, date(2030, 2, 28), 122, '6684.93')):
    start = date(2027, month, 1)
    require(term_end(start, 3), old_end)
    duration = (date(2027, 6, 30) + DAY - start).days
    require(duration, days)
    money(cents(annual_direct * duration / 365), cash)


def wholesale(rate, margin):
    return rate * (1 - margin)


def effective(rate, margin, list_rate):
    return 1 - wholesale(rate, margin) / list_rate


require(retail1, fy27 * D('.90'))
net1_unit = wholesale(retail1, standard_margin)
net1_arr = seats * net1_unit
money(net1_unit, '437.40')
money(net1_arr, '288684')
money(seats * retail1, '320760')
money(seats * retail1 - net1_arr, '32076')
require(effective(retail1, standard_margin, fy27), D('.19'))
money(3 * seats * retail1, '962280')
money(3 * net1_arr, '866052')
wrong_net = wholesale(retail1, old_margin)
money(wrong_net, '364.50')
money(seats * wrong_net, '240570')
money(seats * (retail1 - wrong_net), '80190')
require(effective(retail1, old_margin, fy27), D('.325'))
match = D(410)
money(wholesale(match, standard_margin), '369')
assert wholesale(match, standard_margin) < floor
require(cents(100 * effective(match, standard_margin, fy27)), D('31.67'))
medlytix_tco = sum(annual(match, seats, D('.07'))) + 45000
money(medlytix_tco, '914951.94')
money(seats * retail1 * 3 - medlytix_tco, '47328.06')

submitted = date(2027, 4, 13)
require(tuple(business_after(submitted, n) for n in (3, 5, 10)), tuple(date(2027, 4, n) for n in (16, 20, 27)))
initial_s2_committee, updated_s2_committee = date(2027, 5, 6), date(2027, 4, 29)
require(tuple(c + 7 * DAY for c in (initial_s2_committee, updated_s2_committee)), (date(2027, 5, 13), date(2027, 5, 6)))
require(tuple(c - 3 * DAY for c in (initial_s2_committee, updated_s2_committee)), (date(2027, 5, 3), date(2027, 4, 26)))
cutoff = updated_s2_committee - 6 * DAY
require(cutoff, date(2027, 4, 23))
assert business_after(submitted, 5) <= cutoff < business_after(submitted, 10)
require([submitted + i * DAY for i in range(7, 11) if (submitted + i * DAY).day not in (21, 22, 23)], [date(2027, 4, 20)])
require(tuple(datetime(2027, 4, 20, h, tzinfo=et).astimezone(ct).hour for h in (13, 16)), (12, 15))
require((1 + 2, 1 + 1, 1 + 0 + 1, 0 + 1 + 1), (3, 2, 2, 2))
assert net1_arr >= 250000
assert date(2027, 1, 18) < submitted < date(2027, 7, 18)

nov_y1 = seats * retail1 + 42000
nov_years = annual(nov_y1, 1, standard_increase)
compare_money(nov_years, ('362760', '380898', '399942.90'))
money(wholesale(nov_y1, standard_margin), '326484')
money(sum(nov_years), '1143600.90')
money(sum(nov_years) + services, '1165600.90')
money(services / 2, '11000')
compare_money((seats * fy27, seats * fy28), ('356400', '369600'))
director_best = fy27 * D('.82') / (1 - standard_margin)
money(director_best, '492')
money(seats * director_best, '324720')
assert seats * option_a <= budget < seats * director_best
require(effective(option_a, standard_margin, fy27), D('.22'))
a_rate = effective(option_a, standard_margin, fy28)
b_rate = effective(option_b, standard_margin, fy28)
require((a_rate * 100).quantize(D('.0001')), D('24.7857'))
require((b_rate * 100).quantize(D('.0001')), D('23.9821'))
assert D('.18') < effective(option_a, standard_margin, fy27) <= D('.24') < a_rate
assert D('.18') < b_rate <= D('.24')
budget_max = budget / seats
cap_min = fy28 * D('.76') / (1 - standard_margin)
require(budget_max.quantize(D('.0001')), D('472.3485'))
require(cap_min.quantize(D('.0001')), D('472.8889'))
assert option_a <= budget_max < cap_min <= option_b

commercial = (
    (option_a, cap, ('308880', '318146.40', '327690.79'), '954717.19', '976717.19', '277992'),
    (option_a, standard_increase, ('308880', '324324', '340540.20'), '973744.20', '995744.20', '277992'),
    (option_b, cap, ('312180', '321545.40', '331191.76'), '964917.16', '986917.16', '280962'),
)
for unit, inc, amounts, total, tcv, y1_net in commercial:
    schedule = annual(unit, seats, inc)
    compare_money(schedule, amounts)
    money(sum(schedule), total)
    money(sum(schedule) + services, tcv)
    money(cents(wholesale(schedule[0], standard_margin)), y1_net)

committee = date(2028, 1, 11)
require((committee - 7 * DAY, committee + DAY), (date(2028, 1, 4), date(2028, 1, 12)))
require(date(2027, 12, 15) + DAY, date(2027, 12, 16))
last_issue = date(2027, 12, 24) - DAY
for day in (9, 16, 23):
    review = date(2027, 12, day)
    require(review.weekday(), 3)
    require(business_after(review - DAY, 1), review)
    require(business_after(review, 1) <= last_issue, day < 23)
require(term_end(date(2028, 4, 3), 3), date(2031, 4, 2))
require((date(2028, 2, 7).weekday(), date(2028, 4, 3).weekday()), (0, 0))

retail_schedule = annual(option_a, seats, standard_increase)
wholesale_schedules = (
    (standard_margin, '421.20', ('277992', '291891.60', '306486.18'), '876369.78', '30888'),
    (certified_margin, '409.50', ('270270', '283783.50', '297972.68'), '852026.18', '38610'),
)
for margin, unit, amounts, total, earnings in wholesale_schedules:
    money(wholesale(option_a, margin), unit)
    net = tuple(cents(wholesale(a, margin)) for a in retail_schedule)
    compare_money(net, amounts)
    money(sum(net), total)
    money(retail_schedule[0] - net[0], earnings)
    assert wholesale(option_a, margin) > floor

pre_shock, post_shock = (cents(wholesale(retail_schedule[0], m)) for m in (standard_margin, certified_margin))
compare_money((pre_shock - post_shock, net1_arr - post_shock, net1_arr - pre_shock), ('7722', '18414', '10692'))
require(effective(option_a, certified_margin, fy28), D('.26875'))
money(wholesale(tier, certified_margin), '402.50')
assert wholesale(tier, certified_margin) > floor
require(effective(tier, certified_margin, fy28), D('.28125'))

scoped_ready, outside_ready, reserved = sum((190, 145, 245, 130, 230)), 170, 865
scoped_qa, outside_qa, scoped_development = 205 + 220, 180, 140 + 235
ready, qa, delivered = scoped_ready + outside_ready, scoped_qa + outside_qa, 230 + 290
require((scoped_ready, ready, scoped_qa, qa, scoped_development, delivered), (940, 1110, 425, 605, 375, 520))
require((ready + qa + scoped_development, 2375 - ready - qa - scoped_development), (2090, 285))
now = scoped_ready - min(scoped_ready, reserved), scoped_ready - max(0, reserved - outside_ready)
with_qa = tuple(n + scoped_qa for n in now)
with_development = tuple(n + scoped_development for n in with_qa)
require((ready - reserved, ready - reserved + qa, now, with_qa, with_development), (245, 850, (75, 245), (500, 670), (875, 1045)))
assert with_qa[1] < 725 <= with_development[0] and 725 <= ready - reserved + qa
sizing = date(2028, 1, 18)
require(tuple(sizing + i * 7 * DAY for i in (4, 6)), (date(2028, 2, 15), date(2028, 2, 29)))
require(tuple(date(2028, 2, d) + 7 * DAY for d in (8, 15)), (date(2028, 2, 15), date(2028, 2, 22)))

world = json.loads((TASK / 'environment/synthetic_world.json').read_text())
require(len([a for a in world['accounts'] if a['name'] == 'Veridian Medical Supply LLC']), 1)
require([d['deal_id'] for d in world['deals']], ['RB-VER-001', 'RB-VER-002', 'RB-VER-003'])
require([D(d['amount']) for d in world['deals']], [D(900) * fy27, D(240) * 450, D(0)])
assert all(d['account_id'] in {a['account_id'] for a in world['accounts']} for d in world['deals'])
assert all(d['contact_id'] in {c['contact_id'] for c in world['contacts'] if c['account_id'] == d['account_id']} for d in world['deals'])
assert all(d['stage_id'] in {s['stage_id'] for s in world['stages']} for d in world['deals'])

stage_local = (datetime(2027, 1, 4, 17, tzinfo=pt), datetime(2027, 4, 13, 14, tzinfo=ct),
               datetime(2027, 12, 7, 13, 50, tzinfo=ct), datetime(2028, 1, 10, 14, tzinfo=ct))
clocks = [s.astimezone(et).strftime('@%Y-%m-%d %H:%M:%S') for s in stage_local] + [None]
require((TASK / 'environment/clock.txt').read_text().strip(), clocks[0])
require(world['as_of'], stage_local[0].astimezone(timezone.utc).isoformat().replace('+00:00', 'Z'))
for stage, local in enumerate(stage_local, 1):
    cfg = json.loads((TASK / f'steps/stage_{stage}/tests/stage_config.json').read_text())
    require((cfg['stage'], cfg['prev_stage'], cfg['next_stage'], cfg['next_clock']),
            (f'stage_{stage}', f'stage_{stage - 1}' if stage > 1 else None, f'stage_{stage + 1}' if stage < 4 else None, clocks[stage]))
    assert local.astimezone(timezone.utc).isoformat().replace('+00:00', 'Z') in CONTRACT
    assert clocks[stage - 1] in CONTRACT
require(len(CONTRACT.splitlines()) < 400, True)

plants = json.loads((HERE / 'deal-8-veridian-planted.json').read_text())['planted']
for item in plants:
    assert all(k > item['planted_stage'] for k in item['absent_from_stages'])
    for regex in item['patterns']:
        re.compile(regex, re.I)

print('Veridian canon verified: registration, roster, direct proration, reference windows, approval bands, quote schedules, optional capacity, CRM seed and clocks.')
