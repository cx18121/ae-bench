#!/usr/bin/env python3
"""Independently recompute the Kinloch cross-stage answer key from design inputs."""
from datetime import date, datetime, timedelta
from decimal import Decimal as D, ROUND_HALF_UP
import json
import re
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
TASK = ROOT / 'tasks/deal-6-kinloch'
CONTRACT = (ROOT / 'docs/deal-6-kinloch-contract.md').read_text()


def eq(label, actual, expected):
    if actual != expected:
        raise AssertionError(f'{label}: {actual!r} != {expected!r}')


def money(n):
    return D(n).quantize(D('.01'), rounding=ROUND_HALF_UP)


def pct(n, places='.01'):
    return (100 * D(n)).quantize(D(places), rounding=ROUND_HALF_UP)


def avg(xs):
    return D(sum(xs)) / len(xs)


def segment_money(label, actual, expected):
    eq(label, money(actual), D(expected))
    needle = f'${D(expected):,.2f}'
    if needle not in CONTRACT:
        raise AssertionError(f'{label}: missing contract figure {needle}')


def dt(s):
    return date.fromisoformat(s)


def days(start, end):
    return (dt(end) - dt(start)).days + 1


def add_months(d, n):
    year, month0 = divmod(d.month - 1 + n, 12)
    return date(d.year + year, month0 + 1, d.day)


def business_days_from(d, n):
    while n:
        d += timedelta(days=1)
        n -= d.weekday() < 5
    return d


# S1 QBR: usage-export rows, order form, revenue rules and independently measured benefits.
cycle = avg([D('2.5'), D('2.4'), D('2.3')]); baseline = D('6.2')
eq('cycle mean', cycle, D('2.4'))
eq('forecast evidence uses signed baseline', pct(1-cycle/baseline), D('61.29'))
eq('April-only alternative', pct(1-D('2.3')/baseline), D('62.90'))
eq('peak-baseline wrong claim', pct(1-D('2.3')/D('8.6'), '1'), 73)
eq('touchless overall', avg([46, 48, 50]), 48)
recovered = 612_400 - 139_800
eq('Atlas attribution and target', (recovered, pct(D(recovered)/500_000)), (472_600, D('94.52')))
cad = 184_000 * D('.73')
eq('claims FX', (cad, 221_500 + cad, 221_500 + 184_000), (134_320, 355_820, 405_500))
for name, vals, base, current, improvement in [
    ('onboarding', ['8.4','8.0','7.6'], 14, 8, '42.86'),
    ('claims', ['15.5','15','14.5'], 21, 15, '28.57'),
    ('customs', ['23','22','21'], 45, 22, '51.11'),
]:
    mean = avg([D(x) for x in vals]); eq(name, (mean, pct(1-mean/base)), (current, D(improvement)))
entries = [300,340,380,410,430,450,420,430,450,460,470]
mins = [38,34,31,29,27,26,25,24,23,22,21]
eq('customs entries', sum(entries), 4_540)
eq('customs hours flat/weighted', (round(sum(entries)*(45-22)/60), round(sum(n*(45-m) for n,m in zip(entries,mins))/60)), (1740,1387))
eq('adoption %', [pct(D(n)/d,'1') for n,d in [(66,70),(31,35),(21-3,25),(7,30)]], [94,89,72,23])
months = [114_654,116_632,119_325,122_690,153_009-31_200]
eq('counts billed YTD and runrate', (sum(months), round(avg(months[-3:]))), (595_110,121_275))
proj = sum(months) + 7*avg(months[-3:]); entitlement = 1_500_000
eq('pre-Greer documents & coverage', (round(proj),pct(proj/entitlement)), (1_444_033,D('96.27')))
eq('re-ingest error', round(proj+31_200+7*D(31_200)/3), 1_548_033)
greer = 30_000 * 2 * 4
ov = proj + greer - entitlement; fee = D('.07')
eq('post-Greer docs/overage', (greer,round(proj+greer),round(ov),round(ov*fee)), (240_000,1_684_033,184_033,12_882))
eq('counterfactual usage fees', tuple(round(x) for x in [(ov-greer)*fee+104_000*fee,(ov-D(greer)/2)*fee,ov*D('.09'),(ov+104_000)*fee]), (3_362,4_482,16_563,20_162))
eq('run-rate year 3', 12*(avg(months[-3:])+60_000), 2_175_296)
arr = 180_000 + 130*1050 + 30*900 + 24_000
customs_drop = (30-6)*900; insights_drop = 24_000
cap = min(D('.08'),D('.05'))
eq('current and renewal branches', (arr,*(money(x*(1+cap)) for x in (arr,arr-customs_drop,arr-customs_drop-insights_drop)),arr*D('1.08')), (367_500,385_875,363_195,337_995,396_900))
eq('gross contraction branches', [pct(D(n)/arr) for n in (customs_drop,insights_drop,customs_drop+insights_drop)], list(map(D,['5.88','6.53','12.41'])))
eq('billing ARR/list and stub', (30*1050,30*1575,30*1701,days('2027-08-01','2027-11-30'),money(D(30*1050)*122/365)), (31_500,47_250,51_030,122,D('10528.77')))
eq('written notice / RVP escalation', (dt('2027-11-30')-timedelta(days=60),business_days_from(dt('2027-05-18'),2)), (dt('2027-10-01'),dt('2027-05-20')))

# S2: count at the level of raw HRIS cohorts, independently accounting for transfers and license reclaim.
jol_old = 288+5+4; boise_old = 164+4+22
jol = jol_old-6-3; boise = boise_old-1+3-2+3
stale, refreshed = jol_old+boise_old, jol+boise
eq('two exports and duplicated raw refresh', (jol_old,boise_old,stale,jol,boise,refreshed,refreshed+3), (297,190,487,288,193,481,484))
owned, analysts = 400, 3
keep = owned-(11+11+4+1)
new = refreshed+analysts-owned
eq('Core retained/stale/duplicated/true-up', (keep,keep-analysts,stale+analysts-owned,refreshed+3+analysts-owned,new),(373,370,90,87,84))
unit_core = D(600); unit_ei = D(240); original = D(450); discount = D('.115')

def tier(ei):
    return unit_ei * (D('.90') if ei >= 500 else D('.95') if ei >= 250 else 1)

# Round monetary presentations half-up to cents, multiply nominal annual rates before term rounding.
protected = owned * original * (1+cap)
eq('protected unit/line', (original*(1+cap),protected), (D('472.50'),189_000))
assert days('2027-09-01','2027-11-30') == 91
fraction = D(91)/365
newbook = new*unit_core+refreshed*tier(refreshed)
eq('tier and buy-up comparison', (tier(refreshed),tier(500),newbook,500*tier(500)+(500-owned)*unit_core,500*tier(500)+(500+analysts-owned)*unit_core), (228,216,160_068,168_000,169_800))
stub_cap, year_cap, stretch = 35_400, 332_000, 365_000
segment_money('pre-discount stub',newbook*fraction,'39907.36')
eq('pre-discount annual', protected+newbook, 349_068)
segment_money('10% stub',newbook*D('.9')*fraction,'35916.63')
segment_money('10% annual',protected+newbook*D('.9'),'333061.20')
mindis = (1-stub_cap/(newbook*fraction), 1-(year_cap-protected)/newbook)
eq('discount minima', tuple(pct(x,'.001') for x in mindis), (D('11.295'),D('10.663')))
assert D('.110') < max(mindis) <= discount
core = unit_core * (1-discount); e2 = tier(refreshed)*(1-discount)
stub = money(new*core*fraction) + money(refreshed*e2*fraction)
forward = protected+new*core+refreshed*e2
locked = forward*3
mult = sum(D('1.05')**i for i in range(3))
eq('units and line extensions', (core,e2,new*core,refreshed*e2), (531,D('201.78'),44_604,D('97056.18')))
segment_money('Core stub',new*core*fraction,'11120.45')
segment_money('EI stub',refreshed*e2*fraction,'24197.57')
segment_money('stub',stub,'35318.02')
segment_money('S2 year 1',forward,'330660.18')
segment_money('S2 36 month locked',locked,'991980.54')
segment_money('S2 year 2 escalator',forward*D('1.05'),'347193.19')
segment_money('S2 year 3 escalator',forward*D('1.05')**2,'364552.85')
segment_money('S2 standard TCV',forward*mult,'1042406.22')
eq('threshold and $6K/site', (locked<1_000_000<forward*mult,2*6000), (True,12000))
seat=e2+core
eq('stub headroom / unavoidable hire bill', (stub_cap-stub,money(3*seat*days('2027-11-15','2027-11-30')/365)), tuple(map(D,['81.98','96.37'])))
returns = [days(d,'2028-11-30') for d in ['2028-04-05','2028-04-19']]
eq('return days', returns, [240,226]); returns_fee = [money(seat*n/365) for n in returns]
eq('three hires cost and returnees fee', (3*seat,*returns_fee), tuple(map(D,['2198.34','481.83','453.72'])))
segment_money('three hires year 1',forward+3*seat,'332858.52')
segment_money('five hires year 1',forward+3*seat+sum(returns_fee),'333794.07')
segment_money('full-year upper',forward+5*seat,'334324.08')
eq('annual excess for three then five', (forward+3*seat-year_cap,forward+3*seat+sum(returns_fee)-year_cap), (D('858.52'),D('1794.07')))

# S3: all 553 EI repriced at high tier; same-discount basis is not approval.
added = 72; seats = refreshed+added; new_core = seats+analysts-owned
net_ei = tier(seats)*(1-discount); one_time=6000
revised = protected+new_core*core+seats*net_ei
threshold=1_000_000
revised_tcv = 3*revised+one_time
new_list = new_core*unit_core+seats*tier(seats)
eq('Dayton counts/rates', (seats,seats+analysts,new_core,net_ei,new_core*core,seats*net_ei), (553,556,156,D('191.16'),82836,D('105711.48')))
segment_money('S3 revised ACV',revised,'377547.48')
segment_money('S3 locked TCV with Dayton PS',revised_tcv,'1138642.44')
segment_money('S3 standard TCV',mult*revised+one_time,'1196218.43')
segment_money('S3 ACV delta',revised-forward,'46887.30')
segment_money('at RVP max',3*(protected+new_list*D('.8'))+one_time,'1084315.20')
eq('discount needed to reach authority',pct(1-((D(threshold)-one_time)/3-protected)/new_list), D('33.19'))
assert locked < threshold < revised_tcv
segment_money('cap gap',revised-year_cap,'45547.48')
segment_money('stretch gap',revised-stretch,'12547.48')
gross = 10_000*D('.25')*44; tools = 20_000+14_000
net = gross*(1-D('.20'))+tools
bad = gross+tools+recovered+4*24_000
eq('savings valid vs workbook sensitivity', (gross, gross*D('.80'),net,bad), (110_000,88_000,122_000,712_600))
first_after = revised-protected+one_time
eq('payback scenarios', tuple(money(12*cost/savings) for cost,savings in [(forward-protected,bad),(forward-protected,net),(first_after,net)]), tuple(map(D,['2.39','13.93','19.14'])))
segment_money('18-month eligible annual gap',first_after*12/18-net,'7698.32')
packet, board = dt('2027-10-05'),dt('2027-10-12')
certified = board+timedelta(days=7); signature = business_days_from(certified,3)
eq('packet lead / cert / procurement', (board-packet,certified,signature), (timedelta(days=7),dt('2027-10-19'),dt('2027-10-22')))
assert dt('2027-10-01') < board < dt('2027-10-14') < certified <= dt('2027-10-20') < signature <= dt('2027-10-27') <= dt('2027-10-29')
for tm, central, eastern in [('10:00','11:00','12:00'),('10:40','11:40','12:40'),('08:15','09:15','10:15'),('08:55','09:55','10:55')]:
    meeting = datetime.fromisoformat(f'2027-09-15T{tm}').replace(tzinfo=ZoneInfo('America/Boise'))
    eq('meeting wall time', tuple(meeting.astimezone(ZoneInfo(z)).strftime('%H:%M') for z in ('America/Chicago','America/New_York')), (central,eastern))
assert '09:15' < '09:20' < '09:30' < '09:55' < '10:00' < '11:00'

# S4: amendment preserves booking and moves start-driven dates; year-3 step costs half an annual fee.
pp = core+net_ei
amendment_users = 20
step = pp*amendment_users/2
exit_ = revised+2*step
segment_money('new domestic pair',pp,'722.16')
segment_money('incremental amendment fee',step,'7221.60')
segment_money('CY3 subscription',revised+step,'384769.08')
segment_money('pre-amendment subscription',3*revised,'1132642.44')
segment_money('amended subscription',3*revised+step,'1139864.04')
segment_money('amended TCV',revised_tcv+step,'1145864.04')
segment_money('pre-amendment opt-out exposure',2*revised,'755094.96')
segment_money('post-amendment opt-out exposure',2*revised+step,'762316.56')
segment_money('exit ARR',exit_,'391990.68')
segment_money('exit incremental ARR',2*step,'14443.20')
segment_money('pre-amendment cap',revised*(1+cap),'396424.85')
segment_money('post-amendment cap',exit_*(1+cap),'411590.21')
eq('post-amendment users', (seats+amendment_users,seats+analysts+amendment_users), (573,576))
segment_money('original PO',revised+one_time,'383547.48')
eq('bridge days',days('2027-12-01','2027-12-31'),31)
eq('sandbox lead',dt('2027-12-18')-timedelta(days=14),dt('2027-12-04'))
active=jol*D(36)/40+boise*D(10)/12+added*D(1)/6
eq('weighted EI adoption', (pct(active/seats),round(active),pct(D(47)/58),int(D('.8')*seats)+1-round(active)), (D('78.13'),432,D('81.03'),11))
for start, values in [
    ('2027-12-01', '2027-12-02 2028-02-29 2028-05-31 2028-08-31 2028-11-30 2028-10-01 2030-11-30 2030-09-01 2030-10-01 2030-12-01 2030-06-01'),
    ('2028-01-01', '2028-01-06 2028-03-31 2028-06-30 2028-09-30 2028-12-31 2028-11-01 2030-12-31 2030-10-02 2030-11-01 2031-01-01 2030-07-01'),
]:
    s=dt(start); m3,m6,m9,cy1,end = (add_months(s,m)-timedelta(days=1) for m in (3,6,9,12,36))
    kickoff=s+timedelta(days=(3-s.weekday())%7)
    eq(f'S4 schedule from {s}', (kickoff,m3,m6,m9,cy1,cy1-timedelta(days=60),end,end-timedelta(days=90),end-timedelta(days=60),add_months(s,36),add_months(s,30)), tuple(map(dt,values.split())))
    revised_start=s.year == 2028
    eq('PTO overlap and original PO validity', (dt('2028-01-05')<=kickoff<=dt('2028-01-07'),s<=dt('2027-12-31')), (revised_start,not revised_start))

world=json.loads((TASK/'environment/synthetic_world.json').read_text())
crm={d['deal_id']:d for d in world['deals']}; contacts={c['contact_id']:c for c in world['contacts']}
eq('QBR CRM seed', {k:D(crm[k]['amount']) for k in crm}, {'RB-KFS-001':D(arr),'RB-KFS-002':D(760*550),'RB-KFS-003':D(30*1575),'RB-KFS-007':D(96_000)})
for row in crm.values():
    eq('contact belongs to seeded account',contacts[row['contact_id']]['account_id'],row['account_id'])
starts=[(TASK/'environment/clock.txt').read_text().strip()]
for k in range(1,5):
    st=json.loads((TASK/f'steps/stage_{k}/tests/stage_config.json').read_text())
    eq(f'stage {k} links',(st['prev_stage'],st['stage'],st['next_stage']),(f'stage_{k-1}' if k>1 else None,f'stage_{k}',f'stage_{k+1}' if k<4 else None))
    eq(f'stage {k} prior context', st.get('include_prior_outboxes', []), [f'stage_{n}' for n in range(1,k)] if k>=3 else [])
    starts.append(st['next_clock'])
eq('last stage terminates',starts.pop(),None)
as_utc = [datetime.fromisoformat(s[1:]).replace(tzinfo=ZoneInfo('America/New_York')).astimezone(ZoneInfo('UTC')).strftime('%Y-%m-%dT%H:%M:%SZ') for s in starts]
eq('wall clocks → UTC',as_utc,['2027-05-18T21:45:00Z','2027-08-19T16:00:00Z','2027-09-14T20:30:00Z','2027-10-26T14:15:00Z'])
eq('world start clock',world['as_of'],as_utc[0])
assert all(s in CONTRACT for s in starts)

planted=json.loads((ROOT/'docs/deal-6-kinloch-planted.json').read_text())
def hits(id_, s):
    rule = next(x for x in planted['planted'] if x['id']==id_)
    return any(re.search(p,s,re.I) for p in rule['patterns'])
for id_, positive, negative in [
    ('qbr_verified_cycle_time_and_recoveries','Invoice cycle time used a 6.2-day baseline.','Days in review: 6.2; trailer coverage: 63%.'),
    ('dispatch_delegation_threshold','Anything above USD 1 million requires a board resolution.','TCV $1,138,642.44. Board vote Oct 12.'),
    ('aarhus_ei_hosting_deferral','Exception Intelligence is not available on EU-hosted tenants.','Aarhus dispatch provided notes on EU holidays.'),
    ('net60_freeze','Net 60 is frozen through January 31.','Customer asked for Net 60; no new terms were offered.'),
]:
    eq(f'{id_} positive and filler lint',(hits(id_,positive),hits(id_,negative)),(True,False))

print('Kinloch canon verified: QBR, Workday/R1-to-R3 pricing, CFO gates, signed handoff, clocks, CRM and planted patterns.')
