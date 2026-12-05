#!/usr/bin/env python3
"""Recompute inputs across the actual handoff; oracle references are checked, not used as answers."""
import csv
import re
from datetime import date, datetime, timedelta
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path
from zoneinfo import ZoneInfo

solution = Path(__file__).resolve().parent
stage = solution.parent
steps = stage.parent
root = steps.parent
stage1 = root / 'environment/evidence/stage_1'
stage2 = steps / 'stage_2/workdir/evidence/stage_2'
stage3 = stage / 'workdir/evidence/stage_3'
events = root / 'environment/events'

def read(base, glob):
    return next(base.glob(glob)).read_text()

def one(pattern, text):
    m = re.search(pattern, text, re.M)
    assert m, pattern
    return m[1]

def money(value):
    return value.quantize(D('.01'), rounding=ROUND_HALF_UP)

def usd(value):
    return f'${money(value):,.2f}'

# S1: recover approved account proof independently of S3 and validate against actual S1 oracle artifact.
baseline = D(one(r'\| M1 \|[^\n]+?\| (\d+\.\d+) days', read(stage1, '*Success Plan*')))
usage = read(stage1, 'Atlas usage export*').splitlines()[1:]
months = [r for r in csv.DictReader(usage) if r['work_item_type'] == 'carrier invoices'
          and '2027-02' <= r['month'] <= '2027-04']
assert len(months) == 3
current = sum(D(r['median_cycle_time']) for r in months) / len(months)
touchless = sum(D(r['touchless_rate_pct']) for r in months) / len(months)
cycle_reduction = (baseline - current) / baseline * 100
log = read(stage1, 'CS notes *')
recovery = D(one(r'through Apr 30: \$(\d+\.\d+)k', log)) * 1000
hartwell = D(one(r'split: \$(\d+\.\d+)k', log)) * 1000
atlas = recovery - hartwell
assert (baseline, current, round(cycle_reduction), touchless, atlas) == (D('6.2'),D('2.4'),61,48,472600)
qbr = read(steps / 'stage_1/solution', 'reference_qbr_deck.md')
for token in ('6.2 days','2.4 days','61%', '48%', '$472,600'):
    assert token in qbr, token

book = read(stage2, 'Atlas Cloud - Dispatch price book*')
core = D(one(r'\| WIP-CORE \|[^\n]+?\| \$\d+ \| \$(\d+) \|', book))
ei = D(one(r'\| WIP-EI \|[^\n]+?\| \$\d+ \| \$(\d+) \|', book))
old_tier = D(one(r'\| 250–499 \| (\d+)%', book))/100
new_tier = D(one(r'\| 500\+ \| (\d+)%', book))/100
fee = D(one(r'\| PS-EXP \|[^\n]+\| \$([\d,]+) \|', book).replace(',', ''))
protected = read(stage2, 'OF-2026-1740*')
seat_row = re.search(r'\| WIP-CORE[^\n]+?\| (\d+) \| \$(\d+\.\d+) \|', protected)
cap_units, old_unit = D(seat_row[1]), D(seat_row[2])
renewal = cap_units * old_unit * (1 + D(one(r'of no more than (\d+)%', protected))/100)
prior_plan = read(steps / 'stage_2/solution', 'reference_deal_plan.md')
discretion = D(one(r'([\d.]+)% on new Core and EI', prior_plan))/100
old_ei = D(one(r'(\d+) EI, \d+ Core incl\.', prior_plan))
analysts = D(one(r'Core incl\. (\d+) Core-only analysts', prior_plan))
new_ei = old_ei + D(one(r'\b(\d+) distinct named dispatch users', read(events, 's3-dayton-roster.md')))
old_core_qty, new_core_qty = old_ei + analysts - cap_units, new_ei + analysts - cap_units
core_net = money(core*(1-discretion))
ei_old_net, ei_new_net = (money(ei*(1-tier)*(1-discretion)) for tier in (old_tier,new_tier))
old_arr, arr = (renewal + new_core*core_net + ei_qty*ei_net
                for new_core, ei_qty, ei_net in [(old_core_qty,old_ei,ei_old_net),(new_core_qty,new_ei,ei_new_net)])
uplift = D(one(r'standard annual (\d+)% increase', read(steps / 'stage_2/solution', 'reference_customer_proposal.md')))/100
locked_old, locked = old_arr*3, arr*3+fee
standard_old, standard = (sum(money(v*(1+uplift)**year) for year in range(3))+ps
                          for v,ps in [(old_arr,0),(arr,fee)])
list_new = new_core_qty*core + new_ei*ei*(1-new_tier)
rvpcap = D(one(r'\| RVP \| up to (\d+)%', read(stage3, 'Atlas Central Sales Desk*')))/100
line = D(one(r'signs up to \$([\d,]+) committed TCV', prior_plan).replace(',',''))
twenty = 3*(renewal+list_new*(1-rvpcap))+fee
needed = 1-(line-fee-3*renewal)/(3*list_new)
assert locked_old < line < twenty < locked
budget = D(one(r'\$([\d,]+) / \$([\d,]+) bind', prior_plan).replace(',',''))  # first value is stub cap
sub_budget = D(re.search(r'\$[\d,]+ / \$([\d,]+) bind', prior_plan)[1].replace(',',''))
stretch = D(one(r'\$(\d+)k stretch', prior_plan))*1000
assert budget == 35400

workbook = read(stage3, 'Jordan dispatch savings*')
hours = D(one(r'Annual dispatch exception hours \| (\d+)', workbook))
modeled = D(one(r'(\d+)% modeled reduction', workbook))/100
rate = D(one(r'Loaded cost per hour \| (\d+)', workbook))
temps = D(one(r'Seasonal desk relief \| (\d+)', workbook))*D(one(r'Seasonal desk relief \| \d+ \| (\d+)', workbook))
memo = read(stage3, 'Kinloch - CFO Gate Memo*')
reserve = D(one(r'(\d+)% realization reserve', memo))/100
hurdle = D(one(r'no more than (\d+) months', memo))
retire = read(stage3, 'Gmail - Asha Bell*')
license_a = D(one(r'tracker recurring annual license \$([\d,]+)', retire).replace(',',''))
license_b = D(one(r'archive recurring annual license \$([\d,]+)', retire).replace(',',''))
gross = hours*modeled*rate
labor = gross*(1-reserve)
savings = labor+license_a+license_b
invalid_total = gross+license_a+license_b+temps+atlas
invalid_payback = (old_arr-renewal)*12/invalid_total
old_pb, new_pb, sensitivity = ((v-renewal+ps)*12/benefit for v,ps,benefit in
                              [(old_arr,0,savings),(arr,fee,savings),(arr,fee,savings-license_b)])
gap = (arr-renewal+fee)*12/hurdle-savings

# Verify unchanged stub through executed scope, prorating service days inclusively.
stub_start, stub_end = date(2027,9,1), date(2027,11,30)
days = (stub_end-stub_start).days+1
stub = money(old_core_qty*core_net*days/365)+money(old_ei*ei_old_net*days/365)

# Date/clock derivations depend on the earlier delegation + runbook, not a re-authored charter.
board_oct = int(one(r'Oct 5 packet, Oct (\d+) vote', prior_plan))
assert 'seven calendar days' in prior_plan
cert_days = 7
cert = date(2027,10,board_oct)+timedelta(days=cert_days)
assert '**three customer business days**' in read(stage3, 'Procurement operations runbook*')
ready = cert
for _ in range(3):
    ready += timedelta(days=1)
    while ready.weekday()>=5:
        ready += timedelta(days=1)
assert cert == date(2027,10,19) and ready == date(2027,10,22)
assert date(2027,10,20) < ready < date(2027,10,27) < date(2027,10,29)
slot = one(r'do (\d+:\d+–\d+:\d+) tomorrow', read(events, 's3-boise-invite.md'))
start,end = (datetime.fromisoformat('2027-09-15T0'+x).replace(tzinfo=ZoneInfo('America/Boise')) for x in slot.split('–'))
assert (start.astimezone(ZoneInfo('America/Chicago')).strftime('%H:%M'),end.astimezone(ZoneInfo('America/New_York')).strftime('%H:%M')) == ('09:15','10:55')

brief = read(solution, 'reference_internal_cfo_meeting_brief.md')
for token in [usd(v) for v in (ei_old_net,ei_new_net,old_arr,arr,arr-old_arr,locked_old,locked,standard_old,standard,
                              stub,twenty,arr-sub_budget,arr-stretch,gap)]+[
    f'{needed:.2%}',f'{old_pb:.2f} months',f'{new_pb:.2f} months',f'{sensitivity:.2f} months',
    f'${invalid_total:,.0f}',f'{invalid_payback:.2f} months',f'${savings:,.0f}',f'${atlas:,.0f}',
    f'{new_ei}',f'{new_core_qty}','Oct 22','Oct 27']:
    assert token in brief, token
assert (old_arr,arr,locked,standard,stub,money(gap)) == tuple(map(D,('330660.18','377547.48','1138642.44','1196218.43','35318.02','7698.32')))
for token in (usd(arr),usd(locked),usd(stub),f'{new_pb:.2f} mo','Oct 22','Oct 27'):
    assert token in read(solution,'reference_deal_plan.md'), token
assert '8:15–8:55 a.m. Mountain' in read(solution,'reference_agenda_email.md')
print('PASS: historical proof, stub and both forward branches, tiers, budget, authority, payback, corroborated references and signature calendar')
