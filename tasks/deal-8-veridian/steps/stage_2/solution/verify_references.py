#!/usr/bin/env python3
"""Compute S2 dates, ranking inputs, time-zone overlap and capacity from authored evidence."""
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
import csv
import re

here = Path(__file__).resolve().parent
step = here.parent
env = step.parent.parent / 'environment'
evidence = step / 'workdir/evidence/stage_2'

def text(name):
    return (evidence / name).read_text()

def records(glob):
    with next(evidence.glob(glob)).open() as f:
        return list(csv.DictReader(line for line in f if not line.startswith('#')))

def add_weekdays(start, days):
    for _ in range(days):
        start += timedelta(days=1)
        while start.weekday() >= 5:
            start += timedelta(days=1)
    return start

rules = text('Customer Advocacy - Reference Program Guidelines.md')
formats = dict((name, (int(lead), int(maximum))) for name,lead,maximum in re.findall(
    r'\| (Reference call|Live video|Site visit)[^\n]*?\| (\d+) business days \| (\d+) \|', rules))
assert formats == {'Reference call': (5,3), 'Live video': (5,6), 'Site visit': (10,4)}
quarter_cap, remote_units, visit_units = map(int, re.search(r'\*\*(\d+) activity units\*\*.*?\*\*(\d+)\*\*.*?\*\*(\d+)\*\*', rules).groups())
assert (quarter_cap,remote_units,visit_units)==(3,1,2)
assert 'within three business days' in rules
julia = text('Gmail - Julia Alvarez - References before steering.md')
e1, e2, e3 = [(env/'events'/f's2-{n}.md').read_text() for n in ('julia-steering','celia-call','kai-booking')]
year = int(re.search(r'Tue Apr \d+, (\d{4})', e1)[1]); start = date(year,4,int(re.search(r'Tue Apr (\d+),',e1)[1]))
old_steer = date(year,5,int(re.search(r'for steering May (\d+)',julia)[1]))
new_steer = date(year,4,int(re.search(r'steering is now Thursday April (\d+)',e1)[1]))
cutoff = date(year,4,int(re.search(r'end of day Friday April (\d+)',e1)[1]))
packet = date(year,4,int(re.search(r'Monday April (\d+)',e1)[1]))
first_remote = add_weekdays(start,formats['Reference call'][0]); first_visit=add_weekdays(start,formats['Site visit'][0]); response=add_weekdays(start,3)
assert (first_remote.day,first_visit.day,response.day)==(20,27,16) and first_visit > cutoff
assert (cutoff.day,packet.day,new_steer.day)==(23,26,29)
assert (new_steer+timedelta(days=7),old_steer+timedelta(days=7))==(date(year,5,6),date(year,5,13))
away_lo,away_hi=map(int,re.search(r'April (\d+)–(\d+)\)',e2).groups())
finance_dates=[i for i in range(first_remote.day,cutoff.day+1) if not away_lo <= i <= away_hi]
assert finance_dates==[20]
assert 'not to be offered Mondays or Tuesdays' in text('Reference session feedback - Dec 2026 to Apr 2027.md')
advocacy=text('Slack - #customer-advocacy.md')
assert 'one reference activity a month through June' in advocacy
assert date(year,4,int(re.search(r'confirmed.*?April (\d+)',e3)[1])).month == date(year,4,finance_dates[0]).month
roster={row['customer']:row for row in records('reference_roster_export*.csv')}
ledger=records('reference_activity_log*.csv')

def used(customer):
    return sum(visit_units if r['type']=='Visit' else remote_units for r in ledger
               if r['reference_customer']==customer and date.fromisoformat(r['date']).month in (4,5,6)
               and r['status'] in ('Completed','Scheduled'))

shortlist=('Prairie Lantern Health','Maple Arc Health','Flint Vale Clinics')
feedback=text('Reference session feedback - Dec 2026 to Apr 2027.md')
last=lambda n:int(re.findall(r'\*\*20[^\n]+? · '+re.escape(n)+r' · [^\n]+? · (\d)/5\*\*',feedback)[-1])
assert sorted(shortlist,key=lambda n:(used(n),-last(n)))==list(shortlist)
assert [(used(n),last(n)) for n in shortlist]==[(0,5),(0,4),(1,4)]
assert sum(r['status']=='Cancelled' for r in ledger if r['reference_customer']=='Willowmere Regional')==1
for customer in ('Willowmere Regional','Harbor Orchard Health','Cottonwood District Health'):
    assert used(customer)==1 and used(customer)+remote_units==2
assert used('Cottonwood District Health')+visit_units==quarter_cap

# Celia is available noon to 3 CT; intersect both advocates' roster windows.
assert 'noon to 3 Central' in e2
lo_t,hi_t=map(int,re.findall(r'(\d\d):00',roster['Willowmere Regional']['availability']))
ct=ZoneInfo('America/Chicago'); et=ZoneInfo('America/New_York')
base=datetime(year,4,finance_dates[0],tzinfo=et)
assert (max(12,base.replace(hour=lo_t).astimezone(ct).hour),min(15,base.replace(hour=hi_t).astimezone(ct).hour))==(12,15)
mla_lo,mla_hi=map(int,re.findall(r'(\d\d):00',roster['Maple Arc Health']['availability']))
assert (max(12,mla_lo),min(15,mla_hi))==(13,15)
night_days=[n for n in range(first_remote.day,cutoff.day+1) if date(year,4,n).weekday()<4]
assert night_days==[20,21,22]
assert roster['Harbor Orchard Health']['availability']=='Mon-Thu 22:00-24:00 CT'
cot_lo,cot_hi=map(int,re.search(r'exercise Wed Apr (\d+) through Fri Apr (\d+)',advocacy).groups())
assert [n for n in range(first_remote.day,cutoff.day+1) if not cot_lo<=n<=cot_hi]==[20]

request=(here/'reference_s2_internal_advocacy_requests.md').read_text()
assert len(re.findall(r'^\d+\. \*\*',request,re.M))==22
assert '**Attendees (3/3):**' in request and '**Attendees (4/6):**' in request
for mark in ['Apr 20','12:00–15:00 CT','13:00–16:00 ET','22:00–23:00 CT','Q2 Apr 1 call 1 + proposed 1 = 2/3','Apr 6 video 1 + proposed 1 = 2/3','Apr 8 call 1 + backup video 1 = 2/3','expected signature May 6']:
    assert mark in request, mark
plan=(here/'reference_deal_plan.md').read_text()
assert all(label in plan for label in ['Apr 16','Apr 23','Apr 26','Apr 29','May 6','May 13'])
print('PASS: business days, signature branches, Q2 consumption, initial finance ordering, candidate windows, attendee caps and request figures')
