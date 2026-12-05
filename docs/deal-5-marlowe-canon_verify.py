#!/usr/bin/env python3
"""Verify Marlowe's financial models, dated dependencies and scaffold. Stdlib only."""
from calendar import monthrange
from datetime import date, datetime, timedelta, timezone
from fractions import Fraction
import json
from math import ceil
from pathlib import Path
import re
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
TASK = ROOT / 'tasks/deal-5-marlowe'
HERE = ROOT / 'docs'
D = date.fromisoformat
DAY = timedelta(days=1)


def add_months(day, months):
    yr, m = divmod(day.year * 12 + day.month - 1 + months, 12)
    return date(yr, m + 1, min(day.day, monthrange(yr, m + 1)[1]))


def end_month(day):
    return date(day.year, day.month, monthrange(day.year, day.month)[1])


def weekday_on_or_after(day, weekday):
    return day + timedelta(days=(weekday - day.weekday()) % 7)


def nth_weekday(year, month, weekday, n):
    return weekday_on_or_after(date(year, month, 1), weekday) + timedelta(weeks=n - 1)


def business(day, n, holidays=()):
    direction = 1 if n >= 0 else -1
    for _ in range(abs(n)):
        day += DAY * direction
        while day.weekday() >= 5 or day in holidays:
            day += DAY * direction
    return day


def read_json(path):
    return json.loads(path.read_text())


def verify():
    unit, us, eu = 600, 310 + 110, 85
    arr = us * unit
    assert (us, us + eu, arr, (us + 50) * unit, (us + eu) * unit, 9 + 3) == (420, 505, 252000, 282000, 303000, 12)
    assert (72 * unit, 300 * unit, 210 * unit, 240 * unit, 420 * 72) == (43200, 180000, 126000, 144000, 30240)
    assert end_month(D('2027-07-01')) == D('2027-07-31')
    assert end_month(D('2027-08-01')) == D('2027-08-31')
    assert weekday_on_or_after(D('2027-07-19'), 4) == D('2027-07-23')
    cutoff = D('2027-07-23') + 30 * DAY
    assert D('2027-07-31') <= cutoff == D('2027-08-22') < D('2027-08-31')

    rows = (14000,14500,15000,16000,18000,17000,15500,14000,13500,13000,14500,15000)
    volume = sum(rows)
    assert (len(rows), volume, volume // len(rows), volume + 6200, 17000 * 12) == (12, 180000, 15000, 186200, 204000)
    pov = sum((Fraction('2'), Fraction('1.2'), Fraction('0.8'), Fraction('1')))
    counted = pov - 1
    hours = volume * counted / 60
    assert (pov, counted, 14 - pov, 14 - counted, hours, round(float(hours / 1880), 2)) == (5, 4, 9, 10, 12000, 6.38)
    wrong_hours = 204000 * pov / 60
    wrong_benefit = wrong_hours * 44
    assert (wrong_hours, wrong_benefit, round(float(wrong_hours / 1880), 2),
            round(float(303000 / (wrong_benefit / 12)), 2)) == (17000, 748000, 9.04, 4.86)
    annual, old_annual = hours * 30, hours * 38
    mo, old_mo = annual / 12, old_annual / 12
    assert (annual, old_annual, mo, old_mo) == (360000, 456000, 30000, 38000)

    us_hours = sum((20, 24, 56, 16, 72, 24, 16, 24))
    stale = us_hours - 72 + 16
    extra = us_hours - 160
    blocks = ceil(extra / 40)
    fee = blocks * 8800
    assert (us_hours, stale, extra, blocks, blocks * 40, fee) == (252, 196, 92, 3, 120, 26400)
    assert (extra * (8800 // 40), ceil((stale - 160) / 40), ceil((us_hours + 60 - 160) / 40)) == (20240, 1, 4)
    assert 25000 < fee and 92 * 220 < 25000
    invoices = {1: arr + fee, 13: arr, 25: arr}
    short = {k: v for k, v in invoices.items() if k < 25}
    assert (arr * 3, sum(short.values()), sum(invoices.values())) == (756000, 530400, 782400)
    assert sum(short.values()) < 600000 <= sum(invoices.values())

    ic, committee = D('2027-09-14'), D('2027-09-28')
    assert (ic - 7 * DAY, committee - 7 * DAY, business(committee, 2)) == (D('2027-09-07'), D('2027-09-21'), D('2027-09-30'))
    sig0, sig1 = business(committee, 2), D('2027-10-07')
    assert sig0 == end_month(D('2027-09-01')) and sig1 > sig0
    commercial_floor = D('2027-10-01')
    effective0, effective1 = max(commercial_floor, sig0), max(commercial_floor, sig1)
    assert effective0 == D('2027-10-01') and effective1 == D('2027-10-07')

    def bucket(day, start):
        return 1 + (day.year - start.year) * 12 + day.month - start.month

    def benefit_vector(benefit, first, n):
        return [benefit if i >= first else 0 for i in range(1, n + 1)]

    def pb(benefit, first, inv, sustained=False):
        benefits, costs = 0, 0
        margins = []
        for i, amt in enumerate(benefit_vector(benefit, first, 36), 1):
            costs += inv.get(i, 0)
            benefits += amt
            margins.append(benefits - costs)
        return next(i for i in range(first, 37) if min(margins[i - 1:] if sustained else margins[i - 1:i]) >= 0)

    def model(benefit, first, inv, n):
        vec = benefit_vector(benefit, first, 12 * n)
        years = [sum(vec[i:i+12]) for i in range(0, 12*n, 12)]
        total = sum(years)
        net = total - sum(inv.values())
        return years, total, net, round(float(net * 100 / sum(inv.values())), 1), pb(benefit, first, inv)

    # Delivery rules / branches.
    thanksgiving = nth_weekday(2027, 11, 3, 4)
    freeze0 = thanksgiving - 3 * DAY
    freeze1 = D('2027-11-08')
    january = nth_weekday(2028, 1, 4, 2)
    assert (thanksgiving, freeze0, january) == (D('2027-11-25'), D('2027-11-22'), D('2028-01-14'))
    ps_open = weekday_on_or_after(D('2027-10-29') + DAY, 0)

    def kickoff(sig):
        return max(ps_open, weekday_on_or_after(sig + timedelta(weeks=4), 0))

    def phases(k):
        uat_end = k + 46*DAY
        if uat_end == D('2027-12-24'):
            uat_end -= DAY  # No UAT on the PS holiday.
        return tuple(k + i*DAY for i in (0, 4, 7, 11, 14, 32, 35)) + (uat_end,)

    assert (kickoff(sig0), kickoff(sig1)) == (D('2027-11-01'), D('2027-11-08'))
    before = ('2027-11-01','2027-11-05','2027-11-08','2027-11-12','2027-11-15','2027-12-03','2027-12-06','2027-12-17')
    after = ('2027-11-08','2027-11-12','2027-11-15','2027-11-19','2027-11-22','2027-12-10','2027-12-13','2027-12-23')
    assert phases(kickoff(sig0)) == tuple(map(D, before))
    assert phases(kickoff(sig1)) == tuple(map(D, after))
    assert business(kickoff(sig1), 10) == D('2027-11-22')
    pkg = business(D('2027-09-16'), 5)
    sec = business(pkg, 30)
    assert (pkg, sec, business(sig0, 30), business(sig1, 30)) == tuple(map(D, ('2027-09-23','2027-11-04','2027-11-11','2027-11-18')))
    assert sec < D(before[2]) and sec < D(after[2])
    last_pre_freeze = freeze1 - timedelta(days=(freeze1.weekday() - 1) % 7 or 7)
    assert last_pre_freeze == D('2027-11-02') < sec < freeze0
    holidays = {thanksgiving, thanksgiving + DAY, D('2027-12-24'), D('2027-12-31'), nth_weekday(2028, 1, 0, 3)}
    assert max(holidays) == D('2028-01-17')
    pto = D('2028-01-10'), D('2028-01-21')

    def sso(k, frozen, unavailable):
        day = weekday_on_or_after(phases(k)[3] + DAY, 1)
        while frozen <= day <= january or unavailable and pto[0] <= day <= pto[1]:
            day += 7 * DAY
        return day

    def train_after(sso_day, uat_end):
        first = business(max(sso_day, uat_end), 1, holidays)
        return first, business(first, 2, holidays)

    def production(k, frozen, unavailable):
        identity = sso(k, frozen, unavailable)
        train = train_after(identity, phases(k)[-1])
        live = weekday_on_or_after(max(january + DAY, business(identity, 5, holidays), train[1] + DAY), 1)
        return (identity, *train, live)

    base = production(kickoff(sig0), freeze0, False)
    e1 = production(kickoff(sig0), freeze1, False)
    e2_alone = production(kickoff(sig0), freeze0, True)
    both = production(kickoff(sig0), freeze1, True)
    final = production(kickoff(sig1), freeze1, True)
    assert base == e2_alone == tuple(map(D, ('2027-11-16','2027-12-20','2027-12-22','2028-01-18')))
    assert e1 == tuple(map(D, ('2028-01-18','2028-01-19','2028-01-21','2028-01-25')))
    assert both == final == tuple(map(D, ('2028-01-25','2028-01-26','2028-01-28','2028-02-01')))
    def rfc(tuesday):
        assert tuesday.weekday() == 1
        return tuesday - 5*DAY
    assert tuple(map(rfc, (base[0], base[-1], e1[-1], final[-1]))) == tuple(map(D, ('2027-11-11','2028-01-13','2028-01-20','2028-01-27')))
    leave = D('2027-10-25'), D('2028-01-31')
    assert leave[0] <= D(after[2]) < final[0] <= leave[1]
    live = final[-1]
    assert (live + 13*DAY, live + 30*DAY, live + 60*DAY, us * Fraction(9, 10)) == (D('2028-02-14'), D('2028-03-02'), D('2028-04-01'), 378)
    year_end = D('2028-01-29')
    assert year_end.weekday() == 5 and base[-1] < e1[-1] < year_end < live == business(year_end, 2)

    b0, b1 = bucket(base[-1], effective0), bucket(live, effective0)
    assert (b0,b1) == (4,5) and bucket(e1[-1], effective0) == b0 and bucket(live, effective1) == b1
    old = model(old_mo, b0, short, 2)
    s2_short = model(mo, b0, short, 2)
    s2 = model(mo, b0, invoices, 3)
    s3 = model(mo, b1, invoices, 3)
    assert old == ([342000,456000], 798000, 267600, 50.5, 11)
    assert s2_short == ([270000,360000], 630000, 99600, 18.8, 21)
    assert s2 == ([270000,360000,360000], 990000, 207600, 26.5, 21)
    assert s3 == ([240000,360000,360000], 960000, 177600, 22.7, 22)
    assert old[4] <= 18 < s2[4] and (10-b0+1)*old_mo == 266000 < invoices[1] <= (11-b0+1)*old_mo == 304000
    assert (12-b0+1)*mo == 270000 < invoices[1]
    assert (20-b0+1)*mo == (21-b1+1)*mo == 510000 < sum(short.values()) <= (21-b0+1)*mo == (22-b1+1)*mo == 540000
    pb0_cal = add_months(effective0.replace(day=1), s2[4] - 1)
    pb1_cal = add_months(effective1.replace(day=1), s3[4] - 1)
    assert (pb0_cal, pb1_cal) == (D('2029-06-01'), D('2029-07-01'))
    assert (pb(mo, b0, invoices, True), pb(mo, b1, invoices, True)) == (30, 31)
    assert pb(mo, b0, {1: fee, b0: arr, b0+12: arr, b0+24: arr}) == 13
    assert pb(mo, b0, {1: arr+fee, 25: arr} | {m: arr//4 for m in (13,16,19,22)}) == 15
    assert pb(mo, b0, {1: arr+fee, 25: arr} | {m: arr//12 for m in range(13,25)}) == 13
    assert (arr//4, arr//12, us*560, arr+fee+us*560) == (63000,21000,235200,513600)
    assert pb(mo, b0, invoices | {13: us*560}) == 21
    double = volume * pov / 60 * 30 / 12
    assert double == 37500 and pb(double, b0, invoices) == 11

    # S4: paper effects distinct from operational milestone effects.
    signed = max(D('2027-10-07'), D('2027-10-07'))
    cy1 = add_months(signed,12) - DAY
    cur_end = add_months(signed,36) - DAY
    cs0 = live + DAY
    cs1 = D('2028-02-16')
    term1 = cur_end + (cs1 - cs0)
    assert (cy1, add_months(signed,12), add_months(signed,24), cur_end, term1, term1 + DAY) == tuple(map(D, ('2028-10-06','2028-10-07','2029-10-07','2030-10-06','2030-10-20','2030-10-21')))
    assert (cs1-cs0).days == 14
    assert (add_months(signed,9)-DAY, cy1-60*DAY, add_months(signed,6)-DAY) == tuple(map(D, ('2028-07-06','2028-08-07','2028-04-06')))
    assert (cur_end-90*DAY, term1-90*DAY, cur_end-60*DAY, term1-60*DAY) == tuple(map(D, ('2030-07-08','2030-07-22','2030-08-07','2030-08-21')))
    assert (unit*Fraction(105,100), us*unit*Fraction(105,100), 2*arr, (us+eu)*unit-arr) == (630,264600,504000,51000)
    assert (fee + 8800, sum(invoices.values()) + 8800) == (35200,791200)
    assert business(live, 3) == D('2028-02-04')
    reviews = [nth_weekday(2028, 2, 3, n) for n in (1,3)]
    assert (next(d for d in reviews if d >= cs0), next(d for d in reviews if d >= cs1)) == (D('2028-02-03'), D('2028-02-17'))
    assert reviews[0] < D('2028-02-15') <= reviews[1] <= D('2028-02-25') < weekday_on_or_after(D('2028-02-26'),0) == D('2028-02-28')
    assert D('2028-01-28') < year_end < cs1  # draft PO date versus executed amendment invoice date
    weighted = 310 * Fraction(45,46) + 110 * Fraction(2,4)
    assert (Fraction(45+2,46+4), round(float(weighted),2), round(float(weighted / us * 100),1)) == (Fraction(94,100),358.26,85.3)
    assert weighted < us * Fraction(9,10)

    # Check scaffold/source-of-contract consistency, including UTC clock and CRM seed IDs.
    world = read_json(TASK/'environment/synthetic_world.json')
    assert [x['stage_id'] for x in world['stages']] == [f'STG-MRP-{i:02}' for i in range(1,9)]
    assert [x['deal_id'] for x in world['deals']] == [f'RB-MRP-{i:03}' for i in range(1,7)]
    assert [int(Fraction(x['amount'])) for x in world['deals']] == [303000,43200,180000,126000,303000,144000]
    clocks = ['@2027-07-19 15:30:00','@2027-08-30 15:30:00','@2027-09-16 15:30:00','@2028-02-02 09:15:00',None]
    assert (TASK/'environment/clock.txt').read_text().strip() == clocks[0]
    contract = (HERE/'deal-5-marlowe-contract.md').read_text()
    for i in range(1,5):
        cfg = read_json(TASK/f'steps/stage_{i}/tests/stage_config.json')
        assert cfg['next_clock'] == clocks[i]
        assert cfg.get('include_prior_outboxes', []) == [f'stage_{j}' for j in range(1,i)]
        utc = datetime.fromisoformat(clocks[i-1][1:]).replace(tzinfo=ZoneInfo('America/New_York')).astimezone(timezone.utc).isoformat().replace('+00:00','Z')
        assert utc in contract
        if i == 1:
            assert world['as_of'] == utc
    for needle in ('$252,000', '$26,400', '**990,000**, net **207,600**, ROI **26.5%**, **M21 / June 2029**',
                   '**960,000**, net **177,600**, ROI **22.7%**, **M22 / July 2029**', '$791,200', '$264,600'):
        assert needle in contract, needle
    planted = {item['id']: item for item in read_json(HERE/'deal-5-marlowe-planted.json')['planted']}
    for key, positive, negative in (
        ('rachel_fye', ('Our fiscal year ends Saturday, January 29, 2028.', 'This is FY27 money on our PR-17 ledger.',
                        '29 Jan 2028 is the fiscal year-end.'),
         ('Atlas Q3 closes September 30.', 'Jan 29 change log.', 'PR-17 only accepts charges dated within its ledger period.')),
        ('capacity_only', ('No layoffs or role eliminations because of this program.', 'Position cuts are off the table.'),
         ('The old worksheet headlines 9.04 FTE cuts.', 'We forecast spare capacity in Reno.')),
    ):
        item = planted[key]
        assert (item['planted_stage'], item['absent_from_stages']) == (1, [2,3,4])
        pats = [re.compile(p, re.I) for p in item['patterns']]
        assert all(any(p.search(s) for p in pats) for s in positive), key
        assert not any(p.search(s) for p in pats for s in negative), key
    print('canon OK: 420 US seats / $252,000 ARR; S2 M21 (Jun 2029) → S3 M22 (Jul 2029); Feb 1 go-live; S4 $791,200 TCV / Oct 20, 2030 term end')


if __name__ == '__main__':
    verify()
