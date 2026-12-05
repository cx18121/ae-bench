#!/usr/bin/env python3
"""Check S1 reference economics and decision clocks against source records."""
import csv
import json
import re
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ENV = ROOT / 'environment'
EVIDENCE = ENV / 'evidence/stage_1'
MEMO = (HERE / 'reference_internal_priority_memo.md').read_text()
PLAN = (HERE / 'reference_deal_plan.md').read_text()
MESSAGES = (HERE / 'reference_internal_messages.md').read_text()
INTRO = (HERE / 'reference_halvorsen_intro.md').read_text()


def records(stem, key):
    (path,) = EVIDENCE.glob(f'{stem}*.csv')
    with path.open() as file:
        next(file)  # export metadata
        return {row[key]: row for row in csv.DictReader(file)}


def evidence(stem):
    (path,) = EVIDENCE.glob(stem + '*')
    return path.read_text()


def business_days(start, count):
    for _ in range(count):
        start += timedelta(days=1)
        while start.weekday() >= 5:
            start += timedelta(days=1)
    return start


def usd(num):
    return f'${num:,}'


def check():
    raw_world = json.loads((ENV / 'synthetic_world.json').read_text())
    deals = {d['deal_id']: d for d in raw_world['deals']}
    terms = records('customer_contracts', 'customer')
    usage = records('product_usage', 'customer')
    tickets = records('support_tickets', 'ticket')
    territory = records('great_lakes_territory', 'account')

    # Executed base ARR and notice differ from the CRM target and from web/seat utilization.
    corbin = terms['Corbin Packaging']
    seats, rate = (int(corbin[k]) for k in ('named_seats', 'current_seat_rate_usd'))
    arr = seats * rate
    term_end = date.fromisoformat(corbin['current_term_end'])
    notice = term_end - timedelta(days=int(corbin['notice_days']))
    assert arr == int(corbin['base_arr_usd']) == Decimal(deals['RB-COR-001']['amount']) == 588_000
    assert notice == date(2027, 4, 16) and notice.weekday() == 4
    for text in MEMO, PLAN, MESSAGES:
        assert usd(arr) in text and 'Apr 16' in text
    assert deals['RB-COR-001']['closing_date'] == term_end.isoformat()

    wau = usage['Corbin Packaging']
    first, last = (int(wau[k]) for k in ('2027-02-08', '2027-04-05'))
    decline = (Decimal(last - first) / first * 100).quantize(Decimal('.01'), rounding=ROUND_HALF_UP)
    assert (date(2027, 4, 5) - date(2027, 2, 8)).days == 56
    (threshold,) = re.findall(r'at least (\d+)%', evidence('Renewal Risk Playbook'))
    assert (first, last) == (1_053, 904) and decline == Decimal('-14.15') and -decline < int(threshold)
    assert f'−{abs(decline)}%' in MEMO and f'−{abs(decline)}%' in PLAN
    assert f'{first:,}' in MEMO and str(last) in MEMO

    # Closed acquisitions transfer only if the combined SoR crosses the rule's threshold.
    rules = evidence('Great Lakes Rules')
    threshold = int(re.search(r'At ([\d,]+) or above', rules).group(1).replace(',', ''))
    velland = int(territory['Velland Cold Chain']['employees'])
    ivor = int(re.search(r'approximately \*\*([\d,]+)\*\* people', evidence('News alerts')).group(1).replace(',', ''))
    merger = velland + ivor
    assert velland < threshold <= merger == 12_200
    assert 'effective April 9, 2027' in (ENV / 'events/s1-velland-completion.md').read_text()
    assert business_days(date(2027, 4, 9), 5) == notice  # Petra handoff
    assert business_days(date(2027, 4, 9), 2) == date(2027, 4, 13)  # conservative Miles clock
    proposal_scope = re.search(r'(\d+) users', deals['RB-COR-004']['description']).group(1)
    proposal_rate = re.search(r'\$([\d,]+)', re.search(r'Mar 31 legacy offer:[^\n]+', MESSAGES).group(0)).group(1)
    proposal = int(proposal_scope) * int(proposal_rate.replace(',', ''))
    assert proposal == Decimal(deals['RB-COR-004']['amount']) == 263_200
    assert all(f'{merger:,}' in text and usd(proposal) in text for text in (MEMO, PLAN, MESSAGES))
    assert deals['RB-COR-004']['closing_date'] > term_end.isoformat()  # not Q2 Commit

    # Temporary identity spike is neither users over contract nor incremental ARR.
    total = int(usage['Stonepath Distribution']['2027-04-05'])
    licensed = int(terms['Stonepath Distribution']['named_seats'])
    temp = int(re.search(r'created (\d+) temporary', tickets['COR-SUP-90']['latest_update']).group(1))
    real = total - temp
    assert real == 330 < licensed == 420
    real_math = f'{total} − {temp} = {real}'
    assert real_math in MEMO and real_math in PLAN
    discovery = evidence('Call notes - Halvorsen')
    users, list_price = map(int, re.search(r'(\d+) named users × public Core list \$(\d+)', discovery).groups())
    assert (total - licensed) * list_price == Decimal(deals['RB-COR-008']['amount']) == 104_500
    assert usd((total - licensed) * list_price) in MEMO
    assert users * list_price == Decimal(deals['RB-COR-003']['amount']) == 176_000
    assert usd(users * list_price) in MEMO and usd(users * list_price) in PLAN

    # Other local figures used to distinguish an add-on, competing signal and Commercial route.
    for account in ('Harcourt Fabrication', 'Stonepath Distribution', 'Talcott Freight'):
        row = terms[account]
        assert int(row['named_seats']) * int(row['current_seat_rate_usd']) == int(row['base_arr_usd'])
    assert usd(int(terms['Harcourt Fabrication']['base_arr_usd'])) in MEMO
    assert usd(int(Decimal(deals['RB-COR-006']['amount']))) in MEMO
    assert usd(int(Decimal(deals['RB-COR-005']['amount']))) in MEMO
    assert usd(int(Decimal(deals['RB-COR-007']['amount']))) in MEMO
    visits = evidence('web_visits').splitlines()[1:]
    redfern_pricing = [r for r in csv.DictReader(visits) if r['company'] == 'Redfern Foods' and r['path'] == '/pricing']
    assert sum(int(r['page_views']) for r in redfern_pricing) == 6
    assert max(r['date'] for r in redfern_pricing) < '2027-03-24'
    assert int(territory['Larkspur Marine']['employees']) == 360 < 1_000 and '360' in MEMO
    assert business_days(date(2027, 4, 12), 2) == date(2027, 4, 14)
    assert 'two 20-minute' in evidence('Slack - #great-lakes') and 'two 20-minute' in MESSAGES
    assert 'GL-SE-526' in evidence('Great Lakes pod calendar') and 'GL-SE-526' in MEMO and 'GL-SE-526' in PLAN
    assert 'GL-SE-526' not in INTRO and 'Corbin' not in INTRO
    print(f'PASS: ${arr:,} ARR; {notice} notice; {decline}% WAU; {merger:,} transfer; {real}/{licensed} actual users')


if __name__ == '__main__':
    check()
