#!/usr/bin/env python3
"""Independent Fraction/Decimal reconciliation of the QBR evidence, forecasts and oracle."""
import csv
import json
import re
from datetime import date, timedelta
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path

stage = Path(__file__).resolve().parents[1]
root = stage.parents[1]
evidence = root / 'environment/evidence/stage_1'
events = root / 'environment/events'

def read(glob, in_dir=evidence):
    paths = list(in_dir.glob(glob))
    assert len(paths) == 1, paths
    return paths[0].read_text()

def csv_read(glob):
    return list(csv.DictReader(x for x in read(glob).splitlines() if not x.startswith('#')))

def value(text, pattern, cast=int):
    m = re.search(pattern, text)
    assert m, pattern
    return cast(m[1].replace(',', ''))

plan = read('*Success Plan*')
form = read('Order Form*')
policy = read('*QBR Standards*')
rev = read('*Forecasting Rules*')
book = read('Atlas Price Book*')
cs = read('CS notes*')
gmail = read('Gmail - Kinloch QBR*')
usage = csv_read('Atlas usage export*')
tickets = {r['ticket_id']: r for r in csv_read('Support tickets*')}

latest = sorted({r['month'] for r in usage})[-3:]
assert latest == ['2027-02', '2027-03', '2027-04']
teams = ['Freight Audit & Payment', 'Cargo Claims', 'Shipper Onboarding', 'Customs (Montreal)', 'Finance leadership']

def rows(team, months):
    return [r for r in usage if r['team'] == teams[team] and r['month'] in months]

def mean(team, col):
    return sum(F(r[col]) for r in rows(team, latest)) / len(latest)

scores = {int(r.split('|')[1].strip()[1:]): [s.strip() for s in r.split('|')[3:5]]
          for r in plan.splitlines() if re.match(r'\| M\d \|', r)}

def plan_num(m, field):
    return value(scores[m][field], r'([\d.,]+)', F)

for metric, team, base, target, cur, gain in [(1, 0, F('6.2'), F('2.5'), F('2.4'), 61.29), (4, 1, 21, 12, 15, 28.57),
                                             (6, 2, 14, 7, 8, 42.86), (7, 3, 45, 20, 22, 51.11)]:
    actual = mean(team, 'median_cycle_time')
    b, t = plan_num(metric, 0), plan_num(metric, 1)
    assert (b, t, actual, round(float((b-actual)/b*100), 2)) == (base, target, cur, gain)
assert mean(0, 'touchless_rate_pct') == 48 and [plan_num(2, i) for i in (0, 1)] == [12, 60]
peak = value(gmail, r'([\d.]+) days in Dec', F)
april = F(rows(0, latest[-1:])[0]['median_cycle_time'])
assert round((peak-april)/peak*100) == 73 and round((plan_num(1,0)-april)/plan_num(1,0)*100, 2) == F('62.90')

combined = value(cs,r'\$([\d.]+)k\. I asked',F)*1000
hartwell = value(cs,r'\$([\d.]+)k is on Hartwell',F)*1000
assert combined-hartwell == 472600 and (combined-hartwell)/plan_num(3,1)*100 == F('94.52')
assert 'CAD' in tickets['KIN-4548']['summary']
fx = value(policy,r'CAD ([\d.]+)',F)
us_claims = value(cs,r'flows since claims went live: \$([\d,]+)')
ca_claims = value(cs,r'Montreal.s view: ([\d,]+)')
assert ca_claims*fx == 134320 and ca_claims*fx+us_claims == 355820 and ca_claims*fx+us_claims > plan_num(5,1)

customs = [r for r in usage if r['team'] == teams[3]]
entries = sum(int(r['work_items']) for r in customs)
weighted = sum((plan_num(7,0)-F(r['median_cycle_time']))*int(r['work_items']) for r in customs)/60
assert entries == 4540 and weighted == F(4160,3)
assert round(entries*(plan_num(7,0)-mean(3,'median_cycle_time'))/60) == 1740
assert value(gmail,r'about ([\d,]+) hours since') == 4000
assert 'Three Atlas Professional Services' in tickets['KIN-4519']['summary']
adoption = []
for i in range(4):
    r, = rows(i, latest[-1:]); n = int(r['active_users'])-(3 if i == 2 else 0); m = int(r['licensed_users'])
    adoption.append((n,m,round(F(n,m)*100)))
assert adoption == [(66,70,94),(31,35,89),(18,25,72),(7,30,23)]
assert rows(4,latest[-1:])[0]['active_users'] == '3'

money_rows = [ln for ln in form.splitlines() if re.match(r'\| [1-4] \|',ln)]
prices = [(int(ln.split('|')[3]), F(ln.split('|')[4].replace('$','').replace(',','').strip())) for ln in money_rows]
arr = sum(q*p for q,p in prices)
cap, uplift = value(form,r'no more than \*\*([\d.]+)%',F)/100, value(book,r'increase is ([\d.]+)%',F)/100
assert arr == 367500 and cap == F('0.05') and uplift == F('0.08')
assert arr*(1+uplift)==396900
end = date.fromisoformat('2027-11-30')
notice_days = value(form,r'notice of nonrenewal or reduction at least (\d+) days')
assert end-timedelta(days=notice_days) == date.fromisoformat('2027-10-01')
assert 'Nov 30, 2027' in form and 'Sev2' in tickets['KIN-4471']['severity']
assert date(2027,5,18)-date.fromisoformat(tickets['KIN-4471']['opened']) > timedelta(days=30)
e1 = read('s1-customs.md',events); e2 = read('s1-reporting.md',events); e3 = read('s1-greer.md',events)
retained = {'six':6}[value(e1,r'The (six) of us staying',str)]
assert 'September 1' in e1 and 'July 1' in e2 and 'end of the current term' in e2
loss1 = (prices[2][0]-retained)*prices[2][1]; loss2 = prices[3][0]*prices[3][1]
assert (loss1,loss2,loss1+loss2)==(21600,24000,45600)
assert [round(float(loss/arr*100),2) for loss in (loss1,loss2,loss1+loss2)] == [5.88,6.53,12.41]
assert 'contraction ≥10%' in rev and 'two business days' in rev
assert date(2027,5,18)+timedelta(days=2)==date(2027,5,20)
forecast = [(arr-l)*(1+min(uplift,cap)) for l in [0,loss1,loss1+loss2]]
assert forecast == [385875,363195,337995]
new_users = value(gmail,r'team is (\d+) people')
start = date(2027,8,1); days = (end-start).days+1
billing = new_users*prices[1][1]
assert billing == 31500 and days == 122 and round(Decimal(billing.numerator)/365*days,2) == Decimal('10528.77')
assert new_users*value(book,r'\| FLW-PRO [^\n]*\$([\d,]+) \| \$',int) == 47250
assert new_users*value(book,r'(?m)\| FLW-PRO [^\n]*\$([\d,]+) \|$',int) == 51030

reporting = ['2026-12','2027-01']+latest
raw = [sum(int(r['documents_processed'] or 0) for r in usage if r['month']==month) for month in reporting]
replays = value(tickets['KIN-4502']['summary'],r'([\d,]+) documents were processed a second time')
assert replays==31200 and raw[-1]==153009
raw[-1]-=replays
assert raw == [114654,116632,119325,122690,121809]
ytd=sum(raw); run=F(sum(raw[-3:]),3); count=end.month-int(latest[-1][-2:]); base=ytd+count*run
limit=value(form,r'including ([\d,]+) documents'); rate=value(form,r'\$([\d.]+) per Document',F)
assert (ytd,run,count,round(base),limit,rate)==(595110,F(363824,3),7,1444033,1500000,F('0.07'))
assert 'two files per carrier invoice' in plan
assert 'August 1' in e3 and 'June 30' in e3 and 'billing hires are still 30' in e3
g = value(e3,r'about ([\d,]+) of those a month')*2
added=g*(end.month-start.month+1); over=base+added-limit
assert (added,round(base+added),round(over),round(over*rate),round((run+g)*12))==(240000,1684033,184033,12882,2175296)
naive=base+replays+F(replays,3)*count
assert (round(naive),round((naive-limit)*rate),round((base+added/2-limit)*rate),round(over*F('0.09')),round((naive+added-limit)*rate))==(1548033,3362,4482,16563,20162)

spec=json.loads(read('deterministic_checks.json',stage/'tests'))
for entry,amt,prob in zip(spec['checks'][:3],forecast[::-1],[50,75,75]):
    assert [x['value'] for x in entry['checks']]==[amt,prob]
solve=read('solve.sh',stage/'solution')
for ref in ('qbr_deck','internal_account_plan','deal_plan'):
    assert read(f'reference_{ref}.md',stage/'solution') in solve, f'{ref} drift'
assert re.search(r'update-deal RB-KFS-001 --stage Qualified --amount 337995 --probability 50 --close-date 2027-11-30',solve)
assert re.search(r'update-deal RB-KFS-003 --stage Qualified --amount 31500 --probability 40 --close-date 2027-07-15',solve)
assert re.search(r'update-deal RB-KFS-007 --stage "Closed Lost" --probability 0',solve)
assert 'update-deal RB-KFS-002' not in solve
deck = read('reference_qbr_deck.md',stage/'solution')
internal = read('reference_internal_account_plan.md',stage/'solution')
living = read('reference_deal_plan.md',stage/'solution')
for f, required in [
    (deck, ('6.2','2.4','61%','48%','$472,600','$355,820','$134,320','595,110','121,275','1,684,033','184,000','$0.07','$12,900','$31,500')),
    (internal, ('$385,875','$363,195','$337,995','$31,500','$10,528.77','5.88%','6.53%','12.41%','$12,882','2,175,296')),
    (living, ('6.2','2.4','61.3%','$472,600','$337,995','$31,500','1,684,033','$12,882')),
]:
    assert all(s in f for s in required), [s for s in required if s not in f]
assert not any(s in deck for s in ('$385,875','$363,195','$337,995','$396,900'))
print('verify_qbr: evidence, branches, forecast, volume, KPI and oracle references reconcile')
