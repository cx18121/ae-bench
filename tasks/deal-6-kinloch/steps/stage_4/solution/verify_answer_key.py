#!/usr/bin/env python3
"""Recompute the pre/post amendment commercial and calendar key from the evidence."""
from calendar import monthrange
from csv import DictReader
from datetime import date, datetime, timedelta
from decimal import Decimal as D, ROUND_HALF_UP
from fractions import Fraction
from pathlib import Path
import json
import re

stage = Path(__file__).resolve().parents[1]
root = stage.parents[1]
evidence = stage / 'workdir/evidence/stage_4'
events = root / 'environment/events'
order = next(evidence.glob('*Order Form*')).read_text()
ex_a = next(evidence.glob('*Exhibit A*')).read_text()
ex_b = next(evidence.glob('*Exhibit B*')).read_text()
a1 = (events / 's4-amendment.md').read_text()
pto = (events / 's4-owen-pto.md').read_text()
po = (events / 's4-po-expiry.md').read_text()
asha = next(evidence.glob('Gmail - Asha*')).read_text()
ops = next(evidence.glob('Gmail - Elise*')).read_text()
readout = next(evidence.glob('Call notes*')).read_text()
wins = next(evidence.glob('*central-wins*')).read_text()
solve = (stage / 'solution/solve.sh').read_text()
handoff = (stage / 'solution/reference_internal_cs_handoff.md').read_text()
note = (stage / 'solution/reference_internal_closeout_note.md').read_text()
plan = (stage / 'solution/reference_deal_plan.md').read_text()
intro = (stage / 'solution/reference_intro_email.md').read_text()

def m(pattern, text, group=1):
    got = re.search(pattern, text, re.I)
    assert got is not None, pattern
    return got[group]


def human(date_text):
    return datetime.strptime(date_text, '%B %d, %Y').date()


def plus_months(day, months):
    y, mm = divmod(day.year * 12 + day.month - 1 + months, 12)
    return date(y, mm+1, min(day.day, monthrange(y, mm+1)[1]))


def usd(v):
    return '$' + format(D(v).quantize(D('.01'), rounding=ROUND_HALF_UP), ',.2f')


def human_short(d):
    return f'{d:%b} {d.day}, {d.year}'


a_scope = [(int(q), D(r)) for q, r in re.findall(r'\| (\d+) \| (\d+\.\d{2}) \|', ex_a)]
assert len(a_scope) == 3
protected, extra_core, ei = [qty for qty, _ in a_scope]
pair = a_scope[1][1] + a_scope[2][1]
assert protected + extra_core == 556 and ei == 553 and pair == D('722.16')
with next(evidence.glob('*.csv')).open() as f:
    next(f)
    roster = {r['site']: r for r in DictReader(f) if r['roster_class'] in ('terminal', 'core_only')}
assert (sum(int(row['core_named']) for row in roster.values()),
        sum(int(row['ei_named']) for row in roster.values())) == (protected + extra_core, ei)
terms = list(re.findall(r'^\| (Joliet|Boise|Dayton) \| (\d+) \| (\d+) \|', readout, re.M))
assert len(terms) == 3
sample = Fraction(sum(int(a) for _, a, _ in terms), sum(int(n) for _, _, n in terms))
projected = sum(Fraction(int(known), int(size))*int(roster[site]['ei_named']) for site, known, size in terms)
goal = Fraction(m(r'\*\*At least (\d+)%\*\*', ex_b)) / 100
assert round(float(sample*100), 2) == 81.03 and round(float(projected / ei * 100), 2) == 78.13
assert -(-(ei * goal).numerator // (ei * goal).denominator) == 443 and round(443 - projected) == 11
base = sum(qty*rate for qty, rate in a_scope)
services = D(m(r'\*\*\$([\d,]+) fixed', order).replace(',', ''))
assert base == D('377547.48') and services == D('6000')
posted = D(m(r'SIGNED! \$(\d+)k', wins))*1000
assert posted - base == D('32452.52')
term = int(m(r'\*\*(\d+) months\*\*', order))
wave_month = int(m(r'start of Month (\d+)', a1))
wave_qty = int(m(r'\*\*(\d+) named Dayton', a1))
assert 'half-year' in a1 and 'exactly six months' in ex_a
term_starts = [
    human(m(r'Subscription start: \*\*([A-Za-z]+ \d+, \d{4})\*\*', order)),
    human(m(r'Date with \*\*([A-Za-z]+ \d+, \d{4})\*\*', a1)),
]
assert 'first Thursday each month' in ops
opt_notice = int(m(r'at least (\d+) calendar days before CY1', order))
pricing_notice = int(m(r'at least (\d+) calendar days before term end', order))
nonrenewal_notice = int(m(r'at least (\d+) calendar days before the end of the then-current term', order))
cap = int(m(r'by more than (\d+)%', order))
fee = wave_qty * pair * D(term - wave_month + 1) / 12

def key(idx):
    start = term_starts[idx]
    end = plus_months(start, term) - timedelta(days=1)
    cy1 = plus_months(start, 12) - timedelta(days=1)
    arr = base + idx * wave_qty * pair
    return dict(start=start, end=end, cy1=cy1, m31=plus_months(start,wave_month-1) if idx else None,
                anniversary=[plus_months(start,n) for n in (12,24)], kickoff=start+timedelta(days=(3-start.weekday())%7),
                checkpoints=[plus_months(start,n)-timedelta(days=1) for n in (3,6,9)],
                optout=cy1-timedelta(days=opt_notice), pricing=end-timedelta(days=pricing_notice),
                nonrenewal=end-timedelta(days=nonrenewal_notice), renewal=end+timedelta(days=1),
                fee=idx*fee, cy3=base+idx*fee, subs=base*3+idx*fee, tcv=base*3+idx*fee+services,
                risk=base*2+idx*fee, arr=arr, renewal_cap=arr*(1+D(cap)/100))

pre, post = key(0), key(1)
for k, expected in [(pre, ['2027-12-02','2028-10-01','2030-09-01','2030-10-01','2030-11-30','2030-12-01']),
                    (post,['2028-01-06','2028-11-01','2030-10-02','2030-11-01','2030-12-31','2031-01-01'])]:
    assert [k[f].isoformat() for f in ('kickoff','optout','pricing','nonrenewal','end','renewal')] == expected
assert pre['checkpoints'] == [date(2028,2,29),date(2028,5,31),date(2028,8,31)]
assert post['checkpoints'] == [date(2028,3,31),date(2028,6,30),date(2028,9,30)]
assert post['m31'] == date(2030,7,1) and ei+wave_qty == 573 and protected+extra_core+wave_qty == 576
assert [usd(pre[f]) for f in ('arr','renewal_cap','risk','tcv')] == ['$377,547.48','$396,424.85','$755,094.96','$1,138,642.44']
assert [usd(post[f]) for f in ('fee','cy3','subs','tcv','risk','arr','renewal_cap')] == ['$7,221.60','$384,769.08','$1,139,864.04','$1,145,864.04','$762,316.56','$391,990.68','$411,590.21']
pto_days = [int(x) for x in re.findall(r'January (\d+)', pto)]
assert pto_days == [5,7,10] and date(2028,1,pto_days[0]) <= post['kickoff'] <= date(2028,1,pto_days[1])
expiry = human(m(r'\*\*(December \d+, \d{4})\*\*', po))
po_amount = D(m(r'Total \| \$([\d,.]+)', po).replace(',', ''))
executed = date.fromisoformat(m(r'## Signatures — (\d{4}-\d\d-\d\d)', order))
assert po_amount == base+services and executed <= pre['start'] <= expiry < post['start']
freeze = datetime.strptime(m(r'begins (Dec \d+)', asha) + ' 2027', '%b %d %Y').date()
assert freeze-timedelta(days=14) == date(2027,12,4)
for needle in [usd(base),usd(services),usd(pair),usd(po_amount),*(usd(post[f]) for f in ('fee','cy3','subs','tcv','risk','arr','renewal_cap')),
               *(human_short(post[f]) for f in ('m31','cy1','optout','pricing','nonrenewal','renewal','kickoff')),
               *(human_short(d) for d in post['checkpoints']), '432 of 553', '78.13%', 'Dec 4, 2027']:
    assert needle in handoff or (needle.endswith('.00') and needle[:-3] in handoff), f'handoff missing {needle}'
assert all(n in note for n in (usd(post['fee']),usd(post['risk']),usd(posted-base)))
assert all(n in plan for n in (usd(post['arr']), usd(post['subs']), 'Lennox', 'KFS-PO-44928'))
assert 'January 6' in intro and 'Lennox Park' in intro
assert not re.search(r'\$\d|next spring|KFS-PO|Feb 4|Jan 24|Relay|Juniper Cartage|KFB-77341',intro,re.I)
assert solve.count('\ninbox  # E') == 3 and all(('/app/sent_emails/stage_'+str(i)+'/') in handoff for i in (1,2,3))
checks = {c['id']:c for c in json.loads((stage/'tests/deterministic_checks.json').read_text())['checks']}
for number,k in [(4,post),(5,pre)]:
    assert [str(c['value']) for c in checks[f'4.D{number}']['checks']] == [k['end'].isoformat(),str(k['arr'])]
    assert checks[f'4.D{number+2}']['value'] == k['checkpoints'][1].isoformat()
assert f"--close-date {post['end']}" in solve and f"--close-date {executed}" in solve
assert f"--next-step-date {post['kickoff']}" in solve and f"--next-step-date {post['optout']}" in solve
print('Answer key OK: original and amended fees, invoice eligibility, usage weights, calendars, references and D branches.')
