#!/usr/bin/env python3
"""Recompute the Pemberton S2 branches and reconcile the reference packet with its sources."""
import csv
import re
from datetime import date, timedelta
from fractions import Fraction as Q
from pathlib import Path

SOLUTION = Path(__file__).resolve().parent
STAGE = SOLUTION.parent
EVIDENCE = STAGE / 'workdir' / 'evidence' / 'stage_2'
EVENTS = STAGE.parents[1] / 'environment' / 'events'


def read(pattern, root=EVIDENCE):
    path, = root.glob(pattern)
    return path.read_text()


def number(pattern, text):
    match = re.search(pattern, text)
    assert match, pattern
    return Q(match[1].replace(',', ''))


def rows(text):
    for line in text.splitlines():
        if line.startswith('|'):
            yield [x.strip() for x in line.strip('|').split('|')]


def dollar(n):
    assert n == int(n)
    return f'${int(n):,}'


def model(annual, term, acv, ps, golive):
    months = 12 * term
    invoices = {1 + 12 * y: acv + (ps if y == 0 else 0) for y in range(term)}
    cumulative = {m: (max(0, m - golive + 1) * annual / 12,
                      sum(fee for i, fee in invoices.items() if i <= m)) for m in range(1, months + 1)}
    yearly = [(max(0, 12 + 12 * y - max(1 + 12 * y, golive) + 1) * annual / 12,
               invoices[1 + 12 * y]) for y in range(term)]
    payback = next((m for m in range(golive, months + 1) if cumulative[m][0] >= cumulative[m][1]), None)
    benefit, cost = cumulative[months]
    net = benefit - cost
    return cumulative, yearly, payback, benefit, cost, net, net / cost


def main():
    data = list(csv.DictReader(line for line in read('PEM_SAP*.csv').splitlines() if not line.startswith('#')))
    closed = [r for r in data if r['close_status'] == 'CLOSED']
    assert len(closed) == 12 and closed[0]['period'] == '2026-03' and closed[-1]['period'] == '2027-02'
    volume = sum(int(r['eligible_cases']) for r in closed)
    assert volume == 84_000 and volume / len(closed) == 7_000
    assert sum(int(r['eligible_cases']) for r in data) == 88_920

    calc = read('Value Calculator*.md')
    step_map = {row[0]: row[1:] for row in rows(calc) if len(row) == 4}
    steps = [step_map[k] for k in ('SAP re-key and source reference', 'Deductions validation', 'POD indexing', 'Queue assignment / routing')]
    assert 'already booked **all of the POD indexing step**' in read('Call notes*PoV*')
    raw_mins = sum(Q(s[2]) for s in steps)
    mins = raw_mins - Q(steps[2][2])
    baseline = sum(Q(s[0]) for s in steps)
    hours, baseline_hours = volume * mins / 60, volume * baseline / 60
    assert (mins, raw_mins, hours, baseline_hours, hours / baseline_hours) == (Q('3.5'), Q('4.5'), 4900, 14000, Q('.35'))

    blended = number(r'Use \$([0-9]+)', read('Gmail - Phil*'))
    coordinator = number(r'\*\*\$([0-9]+)/hour', read('s2-phil-*.md', EVENTS))
    fte_den = number(r'([\d,]+) per FTE per year', read('s2-phil-*.md', EVENTS))
    assert (blended, coordinator, fte_den) == (48, 38, 1880)
    assert round(hours / fte_den, 2) == Q('2.61')
    bridge = read('Pemberton FP&A - Close*')
    close_overtime = number(r'Close overtime \| \$([\d,]+)', bridge)
    close_contractor = number(r'External close contractors \| \$([\d,]+)', bridge)
    close_value = close_overtime + close_contractor
    dso_revenue = number(r'FY26 revenue \| approximately \$([\d.]+) billion', bridge) * 10**9
    dso_days = 2
    assert 'two days, illustrative only' in bridge and 'Nine to seven' in bridge
    dso_release = round(dso_revenue * dso_days / 365 / 10**6, 1)
    assert (close_overtime, close_contractor, close_value, dso_release) == (35800, 48000, 83800, Q('7.7'))
    initial, current = (hours * rate + close_value for rate in (blended, coordinator))
    assert (hours * blended, hours * coordinator, initial, current, current / 12) == (235200, 186200, 319000, 270000, 22500)

    quote = read('Q-PEM v2*')
    header, = (r for r in rows(quote) if len(r) == 6 and 'Finance Workflow' in r[0])
    seats, unit_list, unit_net, year1, year2 = [int(x.strip('$').replace(',', '')) for x in header[1:]]
    site_rows = [r for r in rows(quote) if len(r) == 2 and r[1].isdigit()]
    ps = number(r'\| PS-IMPL-STD[^|]+\| \$([\d,]+)', quote)
    assert len(site_rows) == 5 and sum(int(r[1]) for r in site_rows) == seats == 400
    assert unit_list == 600 and unit_net == unit_list * Q('.92') == 552
    acv = seats * unit_net
    assert year1 == year2 == acv == 220800 and ps == 80000
    assert 'No ramp or year-three uplift' in read('Atlas Pricing*')
    golive = int(number(r'first day of month (\d+)', read('Atlas PS*')))
    old_term = int(number(r'Term:\*\* (\d+) months', quote)) // 12
    new_term = int(number(r'\*\*(\d+)-month\*\*', read('s2-mei-*.md', EVENTS))) // 12
    hurdle = int(number(r'\*\*(\d+) months', read('s2-nate-*.md', EVENTS)))
    assert (golive, old_term, new_term, hurdle) == (4, 2, 3, 18)
    before = model(initial, old_term, acv, ps, golive)
    interim = model(current, old_term, acv, ps, golive)
    final = model(current, new_term, acv, ps, golive)
    slip = model(current, new_term, acv, ps, golive + 1)
    assert before[1:6] == ([(239250, 300800), (319000, 220800)], 23, 558250, 521600, 36650)
    assert interim[1:6] == ([(202500, 300800), (270000, 220800)], None, 472500, 521600, -49100)
    assert final[1:6] == ([(202500, 300800), (270000, 220800), (270000, 220800)], 36, 742500, 742400, 100)
    assert slip[2:6] == (None, 720000, 742400, -22400)
    assert [round(100 * b[-1], p) for b, p in ((before, 2), (interim, 2), (final, 4))] == [Q('7.03'), Q('-9.41'), Q('.0135')]
    assert before[0][6] == (79750, 300800) and final[0][6] == (67500, 300800)
    assert final[0][hurdle] == (337500, 521600) and final[0][35] == (720000, 742400)
    assert final[0][hurdle][1] - final[0][hurdle][0] == 184100

    hire, = (r for r in rows(read('Pemberton FP&A - Hiring*')) if r[0].startswith('Planned incremental'))
    upside = int(hire[1]) * int(hire[2].replace('$', '').replace(',', ''))
    assert upside == 180000 and current + upside == 450000
    assert [round((acv + ps) * 12 / b, 1) for b in (current, current + upside, initial, initial + upside)] == [Q('13.4'), Q('8'), Q('11.3'), Q('7.2')]

    stale_volume = number(r'Eligible cases / month \| ([\d,]+)', calc) * 12
    stale_rate = number(r'Loaded labor rate \| \$([\d,]+)', calc)
    stale_hours = stale_volume * raw_mins / 60
    stale_capacity = stale_hours * stale_rate
    list_acv = seats * unit_list
    wrong_three_year_cost = 3 * list_acv + ps
    assert (stale_volume, stale_hours, stale_capacity, list_acv) == (102000, 7650, 397800, 240000)
    assert round(stale_hours / fte_den, 2) == Q('4.07')
    assert round(list_acv / (stale_capacity / 12), 2) == Q('7.24')
    assert round(100 * (3 * stale_capacity - wrong_three_year_cost) / wrong_three_year_cost, 2) == Q('49.18')
    floor = number(r'go to \$([\d,]+)/user', read('Slack DM*'))
    assert (floor, floor * seats, (unit_list - floor) / unit_list) == (456, 182400, Q('.24'))
    whole_list = 3 * list_acv + ps
    assert whole_list == 800000 and (3 * (unit_list - floor) * seats / whole_list) == Q('.216')
    old_scope = number(r'500 seats, the annual total is \$([\d,]+)', read('Pemberton Outreach*'))
    assert (seats + 100) * unit_list == old_scope == 300000

    intake = read('Pemberton Purchasing*')
    form = date(2027, 4, int(number(r'model Apr (\d+) final order form', intake)))
    old_close = date(2027, 4, int(number(r'Execution estimate \| Apr (\d+)', intake)))
    assert 'three weeks from final order form' in intake and 'two weekdays after legal review' in intake
    counsel_end = form + timedelta(weeks=3)
    close = counsel_end
    for _ in range(2):
        close += timedelta(days=1)
        while close.weekday() >= 5:
            close += timedelta(days=1)
    assert (old_close.isoformat(), counsel_end.isoformat(), close.isoformat()) == ('2027-04-30', '2027-05-12', '2027-05-14')

    bc = read('reference_business_case.md', SOLUTION)
    note = read('reference_internal_assumptions.md', SOLUTION)
    plan = read('reference_deal_plan.md', SOLUTION)
    solve = read('solve.sh', SOLUTION)
    assert all(text in solve for text in (bc, note, plan)) and close.isoformat() in solve
    cleaned_rows = [[v.replace('**', '') for v in row] for row in rows(bc)]
    for y, (benefit, cost) in enumerate(final[1], 1):
        net = benefit - cost
        assert [str(y), dollar(benefit), dollar(cost), ('−' if net < 0 else '') + dollar(abs(net))] in cleaned_rows
    for month, label in [(6, '6'), (12, '12'), (hurdle, '18 (screen)'), (24, '24'), (35, '35'), (36, '36')]:
        assert [label, *map(dollar, final[0][month])] in cleaned_rows
    for required in ('84,000', '4,900', '14,000', '2.61', '$38/hour', '$186,200', '$35,800', '$48,000', '$83,800', '$270,000',
                     '$552', '$220,800', '$80,000', '$742,400', '$742,500', '$100', '0.01%', 'month 36', '18-month screen',
                     '$22,400', '$300,800', '~$7.7M', '$180,000', '$450,000', '13.4 months', '8.0 months', 'May 14'):
        assert required in bc, required
    for forbidden in ('Pemberton Health Partners', '$52/hour', '$456', '$182,400', 'Deal Desk', 'Derek Holt'):
        assert forbidden not in bc, forbidden
    print('PASS: source inputs, 24/36-month branches, timing, sensitivities, approval dates and embedded reference packet reconcile.')


if __name__ == '__main__':
    main()
