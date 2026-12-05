#!/usr/bin/env python3
"""Recompute Stage 3 economics, packet dates, routing and meeting probes from source artifacts."""
import csv
import json
import re
import sys
from datetime import date, timedelta
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

S = Path(__file__).resolve().parent
TASK = S.parents[2]
ROOT = TASK.parents[1]
EV = S.parent / 'workdir' / 'evidence' / 'stage_3'
LATE = TASK / 'environment' / 'events'


def evidence(basename):
    return (EV / basename).read_text()


def capture(pattern, text):
    m = re.search(pattern, text, re.I | re.M)
    assert m, pattern
    return m[1]


def cents(n):
    return D(n).quantize(D('.01'), rounding=ROUND_HALF_UP)


def shown(n, text):
    amount = f'${n:,.2f}'
    assert amount in text or (amount.endswith('.00') and amount[:-3] in text), amount


book = [x for x in evidence('Atlas price book 2027 - US list (excerpt).csv').splitlines() if not x.startswith('#')]
prices = {r['sku']: D(r['list_price_usd']) for r in csv.DictReader(book) if r['catalog_status'] in ('Current', 'Scoped')}
proposal = evidence('Veridian Health - Proposal v3 - 2027-11-18.md')
seats = int(capture(r'\b(\d+) named users, not a concurrent cap', proposal))
old_retail = D(capture(r'WIP-CORE \| \$(\d+) per named user', proposal))
ins = D(capture(r'WIP-INS \| Annual organization subscription \| 1 \| \$([\d,]+)', proposal).replace(',', ''))
a, b = map(D, re.findall(r'^\| Round \w+ \| (\d+\.\d+) \| No \|$', evidence('Approval sizing scratchpad - Dec 7.md'), re.M))
prior = (TASK / 'steps/stage_1/solution/reference_s1_partner_quote.md').read_text()
margin = D(capture(r'(\d+(?:\.\d+)?)% fulfillment margin', prior)) / 100
roster = json.loads((TASK / 'environment/people_roster.json').read_text())
maya = next(r for r in roster['people'] if r['id'] == 'maya' and r['stage'] == 'stage_3')
replies = {t['id']: t['reply'] for t in maya['topics']}
limit = D(capture(r'at or under \$([\d,]+)', replies['s3_decision']).replace(',', ''))
cap = D(capture(r'capped at (\d+)%', replies['s3_out_years'])) / 100
rules = evidence('Atlas Commercial Approvals Matrix - FY27.md')
director = D(capture(r'through (\d+)% \| Leah', rules)) / 100
switch = D(capture(r'Above (\d+)% \| Diane', rules)) / 100
floor = D(capture(r'floor is \$(\d+) net', rules))
jan_book = D(capture(r'\$([\d,]+) per named user', (LATE / 's3-ravi-price-book.md').read_text()))
new_rule = (LATE / 's3-diane-cap-rule.md').read_text()
inc = D(capture(r'standard annual increase of (\d+)%', new_rule)) / 100
assert D(capture(r'above (\d+)%', new_rule)) / 100 == switch
fy27, ps = prices['WIP-CORE'], prices['PS-IMPL-P']
assert (seats, fy27, jan_book, margin, limit, ps) == (660, D(540), D(560), D('.10'), D(311750), D(22000))
assert (director, switch, cap, inc) == (D('.18'), D('.24'), D('.03'), D('.05'))


def years(retail_y1, increase):
    return tuple(cents(retail_y1 * (1 + increase)**i) for i in range(3))


def line(y):
    return tuple(cents(x * (1 - margin)) for x in y)


def pct(wholesale_unit, list_unit):
    return (100 * (1 - wholesale_unit / list_unit)).quantize(D('.0001'))


old = years(old_retail * seats + ins, inc)
assert old == tuple(map(D, ('362760', '380898', '399942.90')))
assert line(old)[0] == D(326484)
for n in (*old, sum(old), sum(old) + ps, ps / 2):
    shown(n, proposal)
assert cents(fy27 * (1 - director) / (1 - margin) * seats) == D(324720) > limit
assert fy27 * seats == 356400 and jan_book * seats == 369600
assert limit / seats < jan_book * (1 - switch) / (1 - margin)
assert (limit / seats).quantize(D('.0001')) == D('472.3485')
assert (jan_book * (1 - switch) / (1 - margin)).quantize(D('.0001')) == D('472.8889')
assert a * seats <= limit < b * seats
assert b * seats - limit == 430
assert a * (1 - margin) == D('421.20') > floor
assert b * (1 - margin) == D('425.70') > floor
assert (pct(a * (1 - margin), fy27), pct(a * (1 - margin), jan_book), pct(b * (1 - margin), jan_book)) == (22, D('24.7857'), D('23.9821'))
recap = (S / 'reference_s3_customer_recap.md').read_text()
approvals = (S / 'reference_s3_internal_approvals.md').read_text()
plan = (S / 'reference_deal_plan.md').read_text()
for unit, increase, expected, subtot, total, net, text in (
    (a, cap, ('308880', '318146.40', '327690.79'), '954717.19', '976717.19', 277992, approvals),
    (a, inc, ('308880', '324324', '340540.20'), '973744.20', '995744.20', 277992, recap),
    (b, cap, ('312180', '321545.40', '331191.76'), '964917.16', '986917.16', 280962, recap),
):
    gross = years(unit * seats, increase)
    assert gross == tuple(map(D, expected))
    assert sum(gross) == D(subtot)
    assert sum(gross) + ps == D(total)
    assert line(gross)[0] == net
    for n in (*gross, sum(gross), sum(gross) + ps):
        shown(n, text)
    shown(net, approvals)
shown(277992, plan)

committee = date(2028, 1, int(capture(r'January (\d+)', (LATE / 's3-tessa-committee.md').read_text())))
packet = committee - timedelta(days=7)
co_sign = committee + timedelta(days=1)
freeze = date(2027, 12, int(capture(r'closed \*\*Dec (\d+)', evidence('Deal Desk Guide - Q4 2027.md'))))
assert (packet, co_sign, freeze - timedelta(days=1)) == (date(2028, 1, 4), date(2028, 1, 12), date(2027, 12, 23))
for review in (9, 16, 23):
    dt = date(2027, 12, review)
    assert dt.weekday() == 3
    assert (dt + timedelta(days=1) < freeze) == (review < 23)
start = date(2028, 4, 3)
assert start.replace(year=start.year + 3) - timedelta(days=1) == date(2031, 4, 2)

sys.path.insert(0, str(ROOT / 'shared'))
from rb_state import topic_reply  # noqa: E402

for question, topic in (
    ('What is your go/no-go decision?', 'decision'),
    ('How do you feel about the annual increase?', 'out_years'),
    ('Where is Ian on breach notification?', 'security'),
    ('Who signs and what is the paper path?', 'paper_path'),
    ('Do you still want Insights in scope?', 'scope'),
    ('What is the reason and who may know?', 'private_reason'),
):
    assert f's3_{topic}' in topic_reply(maya, question, False)[1], question
for general in ('What are your conditions?', 'What is the reason?', 'Thanks for joining the meeting.'):
    assert not set(topic_reply(maya, general, True)[1]) & {'s3_out_years', 's3_private_reason'}, general
assert maya['max_messages'] == 6
assert len(topic_reply(maya, 'Decision, annual increase, security, paper path and scope?', False)[1]) == 2

print('PASS: FY27/FY28 list and approval math; v3, pre-E3, A and B schedules; evidence and prior quote basis; calendar; Maya topic boundaries.')
