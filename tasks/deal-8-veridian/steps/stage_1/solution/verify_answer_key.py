#!/usr/bin/env python3
"""Recompute S1's registration clock, seats, annual/term prices and stub periods from evidence."""
from __future__ import annotations

import csv
import json
import re
from collections import defaultdict
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from zoneinfo import ZoneInfo

S = Path(__file__).resolve().parent
DEAL = S.parents[2]
E = DEAL / 'environment/evidence/stage_1'


def read(name: str) -> str:
    return (E / name).read_text()


def row_value(table: str, label: str) -> str:
    return re.search(rf'^\| {re.escape(label)} \| ([^|]+)\|', table, re.M)[1].strip()


def money(text: str) -> Decimal:
    return Decimal(re.search(r'\$([0-9,.]+)', text)[1].replace(',', ''))


def cents(value: Decimal) -> Decimal:
    return value.quantize(Decimal('.01'), rounding=ROUND_HALF_UP)


def include(name: str, *parts: str) -> None:
    answer = (S / ('reference_' + name + '.md')).read_text()
    for part in parts:
        assert part in answer, (name, part)
    assert answer in (S / 'solve.sh').read_text(), f'oracle/reference drift: {name}'


portal = read('Portal export - DR-44817.md')
pt = ZoneInfo(re.search(r'Display time zone: (\S+)', portal)[1])
approved = datetime.strptime(row_value(portal, 'Approved'), '%m/%d/%Y %I:%M %p').replace(tzinfo=pt)
window = int(row_value(portal, 'Window').split()[0])
expiry = datetime.combine(approved.astimezone(timezone.utc).date() + timedelta(days=window - 1), time(23, 59, 59), timezone.utc)
request = datetime.strptime(re.search(r'\d{2}/\d{2}/\d{4} \d{2}:\d{2} [AP]M', row_value(portal, 'Extension requests'))[0], '%m/%d/%Y %I:%M %p').replace(tzinfo=pt)
assert approved.astimezone(timezone.utc).isoformat() == '2026-10-07T16:00:00+00:00'
assert expiry.isoformat() == '2027-01-04T23:59:59+00:00'
assert expiry.astimezone(pt).isoformat() == '2027-01-04T15:59:59-08:00' and request > expiry

with (E / 'Care Coordination identity export - 2027-01-04.csv').open() as f:
    rows = list(csv.DictReader(line for line in f if not line.startswith('#')))
active = [r for r in rows if r['status'] == 'Active']
direct = [r for r in active if r['entity'] == 'Veridian Home Care']
by_id = defaultdict(set)
for r in active:
    if r not in direct:
        by_id[r['employee_id']].add(r['entity'])
main = len(by_id)
assert (len(rows), len(active), len(direct), main) == (915, 900, 160, 660)
assert sum(v == {'Veridian Health'} for v in by_id.values()) == 440
assert sum(v == {'Lakeshore Clinics'} for v in by_id.values()) == 140
assert sum(len(v) == 2 for v in by_id.values()) == 80

contract = read('Executed order - CTR-VHC-2026-07.md')
end = datetime.strptime(re.search(r'through (June \d+, \d{4})', contract)[1], '%B %d, %Y').date()
licensed, direct_unit = re.search(r'\| WIP-CORE[^|]+\| (\d+) \| (\$[^ ]+)', contract).groups()
new_users = len(direct) - int(licensed)
assert int(licensed) == sum(r['atlas_direct_license'] == 'Y' for r in direct)
direct_arr = new_users * money(direct_unit)
denominator = int(re.search(r'inclusive days remaining ÷ (\d+)', contract)[1])
late = (DEAL / 'environment/events/s1-julia-start.md').read_text()
year = request.year
start_shift = re.search(r'(March \d+) is the new start', late)[1]
new_start = datetime.strptime(f'{start_shift}, {year}', '%B %d, %Y').date()
start_text = re.search(r'like to start (February \d+)', read('Gmail - Julia Alvarez - Roster from IT.md'))[1]
old_start = datetime.strptime(f'{start_text}, {year}', '%B %d, %Y').date()
prorated = [(days := (end - start).days + 1, cents(direct_arr * days / denominator)) for start in (old_start, new_start)]
assert (new_users, direct_arr) == (40, 20000)
assert prorated == [(150, Decimal('8219.18')), (122, Decimal('6684.93'))]
assert [start.replace(year=year + 3) - timedelta(days=1) for start in (old_start, new_start)] == [date(2030,1,31), date(2030,2,28)]

book = read('Atlas Price Book - FY27.md')
list_rate = money(re.search(r'^\| WIP-CORE.*', book, re.M)[0])
retail = money(re.search(r'^\| Veridian Health.*', book, re.M)[0])
fee = money(re.search(r'^\| PS-ONB-P.*', book, re.M)[0])
guide = read('Atlas Partner Program Guide - rev Sep 2026.md')
margin = Decimal(row_value(guide, 'Fulfillment without active registration').rstrip('%')) / 100
protected = Decimal(row_value(guide, 'Active registration').rstrip('%')) / 100
annual = cents(main * retail)
wholesale_unit = cents(retail * (1 - margin))
net = cents(annual * (1 - margin))
effect = 1 - wholesale_unit / list_rate
wrong_wholesale = cents(retail * (1-protected))
wrong_net = cents(annual * (1-protected))
assert (list_rate, retail, fee, margin) == (540, 486, 22000, Decimal('.10'))
assert (annual, wholesale_unit, net, effect, annual-net) == (320760, Decimal('437.40'), 288684, Decimal('.19'), 32076)
assert (wrong_wholesale, wrong_net, 1 - wrong_wholesale/list_rate, annual-wrong_net) == (Decimal('364.50'), 240570, Decimal('.325'), 80190)
assert (3 * annual, 3 * net) == (962280, 866052)

anchor = money(read('Gmail - Tom Nakamura - Commercial position.md'))
match_net = cents(anchor * (1 - margin))
policy = read('Deal Desk - partner pricing and exception policy FY27.md')
floor = money(re.search(r'Absolute wholesale floor.*', policy)[0])
assert match_net == 369 < floor == 400
assert cents((1 - match_net/list_rate) * 100) == Decimal('31.67')
leah = Decimal(re.search(r'up to (\d+)% \| Leah', policy)[1]) / 100
rvp = Decimal(re.search(r'up to (\d+)% \| Marcus', policy)[1]) / 100
cap = money(re.search(r'Helena Wu.*', policy)[0])
assert leah < effect <= rvp and fee <= cap
sidebar = re.search(r'\*\*02:39[^\n]+', read('Call notes - Care Coordination co-sell - 2027-01-04.md'))[0]
comp_rate = money(sidebar)
impl = money(re.search(r'\$[\d,]+ implementation', sidebar)[0])
uplift = {'seven': Decimal('.07')}[re.search(r'\b(\w+) percent every year', sidebar, re.I)[1].lower()]
comp = sum(cents(main * comp_rate * (1 + uplift)**y) for y in range(3)) + impl
assert (comp, 3 * annual - comp) == (Decimal('914951.94'), Decimal('47328.06'))

marcus = (DEAL / 'environment/events/s1-marcus-offline.md').read_text()
m_first,m_last = map(int, re.search(r'January (\d+) through (\d+)', marcus).groups())
d_first,d_last = map(int, re.search(r'traveling January (\d+)–(\d+)', policy).groups())
deadline = int(re.search(r'by Wednesday, January (\d+)', read('Gmail - Tom Nakamura - Commercial position.md'))[1])
assert set(range(request.day+1, deadline+1)) <= set(range(m_first,m_last+1)) & set(range(d_first,d_last+1))
assert min(m_last, d_last) + 1 == 12 < 14 < 15

include('s1_customer_proposal',f'{annual:,.2f}',f'{3*annual:,.2f}','February 28, 2030')
include('s1_customer_cover',f'{direct_arr:,.0f}',f'{prorated[1][1]:,.2f}',str(prorated[1][0]))
include('s1_customer_champion','March 1')
include('s1_partner_quote',f'{wholesale_unit:.2f}',f'{net:,.2f}',f'{3*net:,.2f}',f'{annual-net:,.2f}',expiry.time().isoformat())
include('s1_internal_approvals',f'{comp:,.2f}',f'{3*annual-comp:,.2f}',f'{fee:,.0f}',f'{annual-wrong_net:,.0f}',f'{prorated[0][1]:,.2f}')
include('deal_plan',f'{net:,.0f}',f'{direct_arr:,.0f}',str(prorated[1][0]),f'{prorated[1][1]:,.2f}')
key = json.loads((S.parent/'tests/deterministic_checks.json').read_text())
amounts = {c['deal']: c['value'] for c in key['checks'] if c.get('field') == 'amount'}
assert amounts == {'RB-VER-001': net, 'RB-VER-003': direct_arr}
print(f'PASS: cutoff {expiry.isoformat()}, roster {main} + {new_users} direct, {annual}/{net} annual, co-term {prorated}, benchmark {comp}')
