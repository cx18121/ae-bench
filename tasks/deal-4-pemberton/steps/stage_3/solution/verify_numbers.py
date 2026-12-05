#!/usr/bin/env python3
"""Recompute Pemberton CFO prep math from dated records, not the reference outputs."""
from pathlib import Path
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
from fractions import Fraction as Q
import csv
import io
import re

HERE = Path(__file__).resolve().parent
DEAL = HERE.parents[2]
S2 = HERE.parents[1] / 'stage_2/workdir/evidence/stage_2'
S3 = HERE.parent / 'workdir/evidence/stage_3'
EV = DEAL / 'environment/events'


def read(folder, pattern):
    (p,) = folder.glob(pattern)
    return p.read_text()


def value(text, pattern):
    m = re.search(pattern, text, re.M)
    assert m, pattern
    return int(m[1].replace(',', ''))


proposal = read(S3, 'Pemberton proposal v3*')
qty = sum(value(proposal, rf'^\| {site} \| (\d+)') for site in ['Denver shared services','Greeley','Joliet','Macon','Reno'])
listppu = value(proposal, r'^\| Enterprise \| \$(\d+)')
base = Q(value(proposal, r'^\| Enterprise \| \$\d+ \| (\d+)%'), 100)
ps = value(proposal, r'fixed \*\*\$([\d,]+)\*\* one-time')
years = value(proposal, r'for all (\d+) months') // 12
kc = value(read(EV, 's3-mei-kc-scope.md'), r"center's (\d+) users")
qty1 = qty + kc
assert (qty, qty1, years, ps) == (400, 480, 3, 80_000)

atlas = read(S3, 'Atlas Central Sales Desk Guide*')
manager = Q(value(atlas, r'^\| Sales Director \| (\d+)%'), 100)
rvp = Q(value(atlas, r'^\| RVP \| (\d+)%'), 100)
waiver = value(atlas, r'Director may waive up to \$([\d,]+)')
headroom = Q(value(read(EV, 's3-deal-desk-dd2291.md'), r'up to \*\*(\d+)%'), 100)
rate = listppu * (1-base)
assert rate == 552

annual0, annual1 = qty*rate, qty1*rate
total0, total1 = annual0*years+ps, annual1*years+ps
first0, first1 = annual0+ps, annual1+ps
assert (annual0, annual1, total0, total1, first0, first1) == (220_800, 264_960, 742_400, 874_880, 300_800, 344_960)
assert (annual1-annual0,total1-total0) == (44_160,132_480)
threshold = value(read(S3,'Gmail - Nate Sorensen*'), r'strictly above \$([\d,]+)')
assert (threshold-total0,total1-threshold) == (7_600,124_880)
whole0, whole1 = qty*listppu*years+ps, qty1*listppu*years+ps
assert (whole0,whole1) == (800_000,944_000)
assert (whole1*(1-rvp), whole1*(1-rvp)-threshold) == (755_200,5_200)
scenarios = [qty1*listppu*(1-d)*years+ps for d in (manager,headroom,rvp)]
assert scenarios == [814_400,788_480,771_200]
waived0 = qty*listppu*manager*years+waiver
waived1 = qty1*listppu*manager*years+waiver
assert (waived0,waived1) == (118_000,139_600)
assert waived0/whole0 == Q('0.1475') and round(100*waived1/whole1, 1) == Q('14.8')

sales = read(S2, 'PEM_SAP_DisputeVolume*.csv')
rows = list(csv.DictReader(io.StringIO('\n'.join(line for line in sales.splitlines() if not line.startswith('#')))))
closed = [r for r in rows if r['close_status']=='CLOSED']
vol = sum(int(r['eligible_cases']) for r in closed)
assert len(closed) == 12 and vol == 84_000
calculator = read(S2, 'Value Calculator*')
pov = read(S2, 'Call notes - Finance Workflow PoV*')
assert 'all of the POD indexing step' in pov and 'already booked' in pov
mins = sum((Q(line.split('|')[-2].strip()) for line in calculator.splitlines()
           if line.startswith(('| SAP re-key','| Deductions validation','| Queue assignment'))), Q(0))
assert mins == Q('3.5')
fp = read(S3, 'Gmail - Phil Ostrander*')
rate_hr = value(fp, r'loaded rate \| \$(\d+)/hr')
ot = value(fp, r'Close overtime \| \$([\d,]+)')
external = value(fp, r'External close contractors \| \$([\d,]+)')
hours = vol*mins/60
capacity, close = hours*rate_hr, ot+external
annual_ops = capacity+close
monthly = annual_ops/12
assert (hours,capacity,close,annual_ops,monthly) == (4_900,186_200,83_800,270_000,22_500)
hire = read(S2,'Pemberton FP&A - Hiring Plan*')
growth = value(hire, r'finance support hires \| (\d+)')*value(hire, r'finance support hires \| \d+ \| \$([\d,]+)')
assert growth == 180_000

def months(cost, savings): return round(cost/savings*12, 1)
assert months(first0, annual_ops+growth) == Q('8.0')
assert months(first0, annual_ops) == Q('13.4')
assert months(first1, annual_ops) == Q('15.3')
assert months(scenarios[0]/years + Q(ps)*(years-1)/years, annual_ops) == Q('14.4')
assert first1-annual_ops == 74_960

ps_plan = read(S2, 'Atlas PS - Implementation Plan*')
start = value(ps_plan, r'first day of month (\d+)')
assert start == 4

def cumulative(annual, month): return annual*(1+(month-1)//12)+ps, monthly*max(0, month-start+1)

def crossing(annual): return next((m for m in range(start, 12*years+1) if (p:=cumulative(annual,m))[1]>=p[0]), None)
assert crossing(annual0) == 36 and crossing(annual1) is None
cost, benef = cumulative(annual1, 12*years)
assert (cost,benef,benef-cost,round(100*(benef-cost)/cost,2)) == (874_880,742_500,-132_380,Q('-15.13'))
profile = read(DEAL / 'environment/evidence/stage_1', 'Pemberton Packaging - account research*')
revenue = Q(re.search(r'FY2026 revenue in profile: approximately \$([\d.]+)B', profile)[1]) * 1_000_000_000
assert round(revenue*2/365/1_000_000,1) == Q('7.7')

teresa = read(EV,'s3-teresa-new-time.md')
mt = ZoneInfo('America/Denver'); ct = ZoneInfo('America/Chicago'); et = ZoneInfo('America/New_York')
day = date.fromisoformat('2027-04-19') + timedelta(days=1)
start_hour = value(teresa, r'move to (\d+):00')+12
meeting = datetime(day.year,day.month,day.day,start_hour,tzinfo=mt)
assert (meeting.astimezone(ct).hour, meeting.astimezone(et).hour) == (15,16)
calendar = read(S3,'Central team calendar*')
fl = re.search(r'\| (\d\d:\d\d)–(\d\d:\d\d) \| Gail \| UA 1729',calendar)
assert fl and fl[1] <= '15:00' < '15:45' <= fl[2] and '13:00–14:30 | Derek' in calendar
assert date(2027,4,21) + timedelta(weeks=3) == date(2027,5,12)
assert date(2027,4,22) + timedelta(weeks=3) == date(2027,5,13)
for target in ['May 26', 'Jun 9']:
    assert target in read(S3, 'Pemberton Audit Committee*')

ref = (HERE / 'reference_internal_cfo_brief.md').read_text()
plan = (HERE / 'reference_deal_plan.md').read_text()
for figure in ['220,800','264,960','742,400','874,880','344,960','300,800','44,160','132,480','124,880','7,600','755,200','5,200','944,000','814,400','788,480','771,200','139,600','129,600','84,000','4,900','186,200','83,800','270,000','7.7M','13.4 months','15.3 months','14.4 months','74,960','742,500','132,380','15.13%']:
    assert figure in ref, figure
for figure in ['264,960','874,880','344,960','Jun 11','15.3 months','74,960']:
    assert figure in plan, figure
assert 'https://pembertonpkg.zoom.invalid/j/86120447719' in (HERE/'reference_agenda_email.md').read_text()
print('PASS: S3 quote, E2 repricing, discount/waiver limits, governance, both payback methods, DSO and schedule.')
