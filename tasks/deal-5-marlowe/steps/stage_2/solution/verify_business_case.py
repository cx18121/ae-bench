#!/usr/bin/env python3
"""Recompute S2's economics, event branches, and decision windows from authored evidence."""
from __future__ import annotations

import csv
import re
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path

SOL = Path(__file__).resolve().parent
EV = SOL.parent / 'workdir/evidence/stage_2'
EVENTS = SOL.parents[2] / 'environment/events'


def text(pattern: str, root: Path = EV) -> str:
    (path,) = root.glob(pattern)
    return path.read_text()


def pick(regex: str, s: str, convert=str):
    m = re.search(regex, s, re.I)
    assert m, regex
    return convert(m.group(1))


def integer(s: str) -> int:
    return int(s.replace(',', ''))


def bucket(start: date, event: date) -> int:
    return (event.year - start.year) * 12 + event.month - start.month + 1


def at(start: date, month: int) -> date:
    y, m = divmod(start.month + month - 2, 12)
    return date(start.year + y, m + 1, 1)


def crossing(benefit, live, invoices, months=36) -> int:
    accrued = invoiced = 0
    for m in range(1, months + 1):
        accrued += benefit if m >= live else 0
        invoiced += invoices.get(m, 0)
        if m >= live and accrued >= invoiced:
            return m
    raise AssertionError('no crossing within term')


def ledger(monthly, live, invoices, years):
    b = [sum(monthly for m in range(12*y+1, 12*y+13) if m >= live) for y in range(years)]
    c = [sum(invoices.get(m, 0) for m in range(12*y+1, 12*y+13)) for y in range(years)]
    net = sum(b) - sum(c)
    roi = round(net / sum(c) * 100, 1)
    return b, c, sum(b), sum(c), net, roi


def weekdays_after(d, n):
    while n:
        d += timedelta(days=1)
        n -= d.weekday() < 5
    return d


def main():
    csv_lines = text('MRP_Zendesk_*.csv').splitlines()
    rows = list(csv.DictReader(line for line in csv_lines if not line.startswith('#')))
    x = [r for r in rows if r['row_type'] == 'CLOSED']
    assert [r['period'] for r in x] == [at(date(2026, 8, 1), m).isoformat()[:7] for m in range(1, 13)]
    vol = sum(int(r['created_return_tickets']) for r in x)
    kinds = {r['row_type']: int(r['created_return_tickets']) for r in rows if r['row_type'] != 'CLOSED'}
    assert vol == 180_000 and vol/12 == 15_000 and kinds == {'MTD': 6200, 'DUPLICATE_EXPORT': 15000, 'EXPORT_SUBTOTAL': vol}

    calc = text('Value Calculator*')
    observed = re.findall(r'^\| (Return-status/refund lookup|Zendesk re-keying|Queue routing|Label normalization)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)', calc, re.M)
    timed = {step: Decimal(delta) for step, _, _, delta in observed}
    assert len(timed) == 4 and all(Decimal(prior)-Decimal(post) == Decimal(delta) for _, prior, post, delta in observed)
    assert sum(timed.values()) == 5 and sum(Decimal(prior) for _, prior, _, _ in observed) == 14
    readout = text('Call notes*')
    assert 'Label Quality business case already owns the minute of label normalization' in readout
    counted = sum(v for step, v in timed.items() if step != 'Label normalization')
    annual_hours = vol * counted / 60
    assert counted == 4 and annual_hours == 12_000 and '640 synthetic cases' in readout

    rate_note = text('Gmail - Nikhil*')
    rate1 = pick(r'use \*\*\$([\d.]+)/hr', rate_note, Decimal)
    divisor = pick(r'use \*\*([\d,]+) productive', rate_note, integer)
    rate2 = pick(r'use \*\*\$([\d.]+)/hr', text('s2-nikhil-rate.md', EVENTS), Decimal)
    b1, b2 = (int(annual_hours * r / 12) for r in (rate1, rate2))
    assert (rate1, rate2, divisor, round(annual_hours/divisor, 2), b1, b2) == (38, 30, 1880, Decimal('6.38'), 38000, 30000)

    quote = text('Q-MRP-0830*')
    seats, pp, stated = re.search(r'\| (\d+) \| \$([\d,]+) \| \$([\d,]+) \|', quote).groups()
    sub = int(seats) * integer(pp)
    blocks, price, reserve = re.search(r'reserve \(budgetary, 40 hours per block\) \| (\d+) \| \$([\d,]+) \| \$([\d,]+)', quote).groups()
    ps = int(blocks) * integer(price)
    assert (int(seats), sub, ps) == (420, integer(stated), integer(reserve)) == (420, 252_000, 26_400)
    atlas = text('Atlas Pricing*')
    assert 'no uplift in year 3' in atlas and 'annual in advance' in atlas
    term1 = pick(r'Initial term (\d+) months', quote, int)
    term2 = pick(r'(\d+) months only', text('s2-paul-term.md', EVENTS), int)
    assert (term1, term2) == (24, 36)
    invoices = {1: sub+ps, **{m: sub for m in range(13, term2, 12)}}
    two = {m: cost for m, cost in invoices.items() if m < term1}

    start = pick(r'Earliest effective date \*\*([A-Za-z]+ \d+, \d+)', quote, lambda s: datetime.strptime(s, '%B %d, %Y').date())
    live = pick(r'production go-live: \w+, (\w+ \d+, \d+)', text('Atlas PS*'), lambda s: datetime.strptime(s, '%B %d, %Y').date())
    live_month = bucket(start, live)
    assert start == date(2027, 10, 1) and live == date(2028, 1, 18) and live_month == 4
    ic = text('s2-kim-ic-template.md', EVENTS)
    hurdle = pick(r'hurdle is \*\*(\d+) months', ic, int)
    assert hurdle == 18 and 'month actually invoiced' in ic and 'with no mid-month proration' in ic

    assert ledger(b1, live_month, two, 2) == ([342_000,456_000],[278_400,252_000],798_000,530_400,267_600,50.5)
    assert ledger(b2, live_month, two, 2) == ([270_000,360_000],[278_400,252_000],630_000,530_400,99_600,18.8)
    b, c, tb, tc, net, roi = ledger(b2, live_month, invoices, 3)
    assert (b,c,tb,tc,net,roi) == ([270_000,360_000,360_000],[278_400,252_000,252_000],990_000,782_400,207_600,26.5)
    assert [bv-cv for bv,cv in zip(b,c)] == [-8400,108000,108000]
    assert 7*b1 == 266_000 < invoices[1] <= 8*b1 == 304_000
    assert 9*b2 == 270_000 < invoices[1] and 3*b2 == 90_000 < invoices[1]
    assert 17*b2 == 510_000 < sum(two.values()) <= 18*b2 == 540_000
    assert 22*b2 < tc and 26*b2 < tc <= 27*b2
    assert crossing(b1, live_month, two) == 11 < hurdle
    p = crossing(b2, live_month, invoices)
    assert p == crossing(b2, live_month, two) == 21 > hurdle and at(start,p) == date(2029,6,1)

    deferred = {1: ps, **{m:sub for m in range(live_month,36,12)}}
    quarterly = {1: sub+ps, 25:sub, **{m:sub//4 for m in range(13,25,3)}}
    monthly = {1: sub+ps, 25:sub, **{m:sub//12 for m in range(13,25)}}
    floor = pick(r'\$([\d,]+)/user in Y2 only', text('Slack DM*'), integer) * int(seats)
    assert (floor, sum({**two,13:floor}.values())) == (235_200,513_600)
    assert [crossing(b2,live_month,arr) for arr in (deferred,quarterly,monthly,{**invoices,13:floor})] == [13,15,13,21]
    assert crossing(int(vol * sum(timed.values()) / 60 * rate2 / 12),live_month,invoices) == 11
    old_count = pick(r'\| I1 \| Returns per month \| ([\d,]+)',calc,integer)*12
    old_rate = pick(r'\| I3 \| Loaded labor \| \$([\d.]+)',calc,Decimal)
    old_hours = old_count * sum(timed.values()) / 60
    old_annual = old_hours * old_rate
    old_fee = pick(r'\| I5 \| User count \| (\d+)',calc,int)*integer(pp)
    assert (old_count, old_hours, old_annual, round(old_hours/divisor,2), old_fee, round(old_fee/(old_annual/12),2)) == (204_000, 17_000, 748_000, Decimal('9.04'),303_000,Decimal('4.86'))

    pur = text('Marlowe Purchasing*')
    threshold = pick(r'\| \$([\d,]+) and over \| Investment Committee, then Board Finance', pur, integer)
    atlas_threshold = pick(r'\| \$([\d,]+) or more \| Deal Desk', atlas, integer)
    assert sum(two.values()) < threshold == atlas_threshold == 600_000 <= tc
    calendar = text('Finance calendar*')
    def calendar_day(label):
        return pick(re.escape(label)+r'[^|]*\| \w+, (Sep \d+)', calendar, lambda s: datetime.strptime(s+' 2027','%b %d %Y').date())
    submission = calendar_day('IC materials due')
    ic_day = calendar_day('Investment Committee')
    before = calendar_day('IC-only expected execution')
    steering_packet = calendar_day('Board Finance/steering packet due')
    board = calendar_day('Steering sitting')
    assert (ic_day - submission).days == 7 and 'two weekdays' in pur
    after = weekdays_after(board,2)
    assert tuple(d.day for d in (submission,ic_day,steering_packet,board,before,after)) == (7,14,21,28,23,30)
    assert start > after >= before and bucket(start,start) == 1

    case = text('reference_roi_business_case.md', SOL)
    internal = text('reference_internal_roi_note.md', SOL)
    plan = text('reference_deal_plan.md', SOL)
    solve = text('solve.sh', SOL)
    for ref in (case, internal, plan):
        assert ref in solve, 'reference differs from embedded oracle'
    for n in (vol,vol//12,annual_hours,divisor,sub,ps,tb,tc,net,sum(two.values()),*b,*c,17*b2,18*b2):
        assert f'{int(n):,}' in case, n
    for n in ('6.38','26.5%','June 2029 (month 21)','January 18, 2028','Sep 30 earliest','Sep 14','Sep 21','Sep 28'):
        assert n in case, n
    assert '--probability 50' in solve and f'--close-date {after.isoformat()}' in solve
    assert all(v not in case for v in ('Gannet Ridge','$44','225,000','$560','235,200','PR-17'))
    print('PASS: evidence inputs, 24-/36-month and rate branches, whole-month IC payback and sensitivities, approval dates, references and oracle agree.')
    print(f'Annual value ${b2*12:,}; TCV ${tc:,}; benefit ${tb:,}; net ${net:,}; ROI {roi}%; first crossing M{p} ({at(start,p):%B %Y})')


if __name__ == '__main__':
    main()
