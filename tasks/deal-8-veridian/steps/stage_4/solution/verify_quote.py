#!/usr/bin/env python3
"""Recompute Veridian's quote, wholesale and scoped inventory answer key."""
from collections import Counter
import csv
from datetime import date, timedelta
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

STAGE = Path(__file__).resolve().parents[1]
SOLUTION = STAGE / 'solution'
STEPS = STAGE.parent
EVIDENCE = STAGE / 'workdir/evidence/stage_4'
EVENTS = STEPS.parent / 'environment/events'


def read(path):
    return path.read_text()


def cents(value):
    return value.quantize(D('.01'), rounding=ROUND_HALF_UP)


def number(raw):
    return D(re.sub(r'[^0-9.]', '', raw))


def usd(value):
    return f'{value:,.2f}'.removesuffix('.00')


def require(blob, *numbers):
    for val in numbers:
        pat = re.escape(usd(val)) + (r'(?:\.00)?' if val % 1 == 0 else '')
        assert re.search(rf'(?<![\d,.]){pat}(?!\d|[,.]\d)', blob), (val, 'not found')


s1 = read(STEPS / 'stage_1/solution/reference_s1_partner_quote.md')
s3 = read(STEPS / 'stage_3/solution/reference_s3_customer_recap.md')
policy = read(EVIDENCE / 'atlas/Policy - Quote reissue and order intake.md')
reqs = read(EVIDENCE / 'accounts/Veridian Health - Requirements v3.md')
docket = read(EVIDENCE / 'atlas/Deal Desk - Reissue docket DD-VER-0107.md')
tracker = read(EVIDENCE / 'delivery/Core provisioning tracker - Jan 7 1700.csv')
res = read(EVIDENCE / 'delivery/Delivery Ops - Executed reserve file and fulfillment ledger.md')
cat = read(EVIDENCE / 'atlas/Product - Catalog snapshots and naming guide.md')
old = re.search(r'^\| Atlas Core Workflow.*$', s1, re.M)[0].strip('|').split('|')
old_n, old_unit, old_wh, old_gross, old_net = map(number, old[1:6])
check_old_margin = 1 - old_wh / old_unit
assert (old_n * old_unit, old_n * old_wh, check_old_margin) == (old_gross, old_net, D('.10'))
A = {line.split('|')[1].strip(): line.split('|')[2].strip() for line in s3.splitlines() if line.startswith('|')}
n = number(re.search(r'\d+ named Atlas Core Workflow users', reqs)[0])
unit, uplift = number(A['Year-one price per user']), number(A['Increase at each anniversary']) / 100
ps = number(re.search(r'\$[\d,]+ Atlas implementation', s3)[0])
gross = [cents(n * unit * (1+uplift)**i) for i in range(3)]
assert gross == [number(A[f'Year {i} subscription']) for i in (1, 2, 3)]
assert sum(gross) + ps == number(A['Total incl. separate implementation'])
assert (n, unit, uplift, ps) == (660, 468, D('.05'), 22000)
assert all(word in s3 for word in ('Apr 3, 2028', 'Apr 2, 2031', 'Net 30'))

new_margin = number(re.search(r'\d+(?:\.\d+)?%', read(EVENTS/'s4-grant-certified-rider.md'))[0])/100
list_price = number(re.search(r'\$\d+/user/year', policy)[0])
floor = number(re.search(r'net floor \$\d+', policy)[0])
old_w, new_w = ([cents(g*(1-m)) for g in gross] for m in (check_old_margin, new_margin))
a_unit, b_unit = cents(unit*(1-check_old_margin)), cents(unit*(1-new_margin))
assert (a_unit, b_unit) == (D('421.20'), D('409.50'))
assert (1 - b_unit/list_price, gross[0]-new_w[0]) == (D('.26875'), D(38610))
assert (new_w, sum(new_w)) == ([D(270270),D('283783.50'),D('297972.68')],D('852026.18'))
assert (old_w, sum(old_w)) == ([D(277992),D('291891.60'),D('306486.18')],D('876369.78'))
assert (old_w[0]-new_w[0],old_net-new_w[0],old_net-old_w[0]) == (7722,18414,10692)
assert b_unit >= floor and (1 - a_unit/list_price) > D('.24')

rows = [r for r in csv.DictReader(l for l in tracker.splitlines() if not l.startswith('#')) if r['track']=='Core']
latest = max(r['snapshot'] for r in rows)
active = [r for r in rows if r['snapshot']==latest]
past = max(r['snapshot'] for r in rows if r['snapshot']<latest)
assert len({r['batch_id'] for r in active}) == len(active)
scoped = {'Care Coordination', 'Discharge Operations'}
assert all(w in reqs for w in scoped)
totals, scope_totals = Counter(), Counter()
for r in active:
    totals[r['status']] += int(r['seat_count'])
    if r['workflow'] in scoped:
        scope_totals[r['status']] += int(r['seat_count'])
reserved = int(re.search(r'\| (\d+) seats \|', res)[1])
catalog = int(re.search(r'([0-9,]+) “available”',cat)[1].replace(',',''))
assert totals == {'Ready':1110, 'QA':605, 'In development':375, 'Delivered':520}
assert scope_totals['Ready'] == 940 and totals['Ready'] - scope_totals['Ready'] == 170
live = sum(totals.values()) - totals['Delivered']
assert (live, catalog-live, totals['Ready']-reserved) == (2090,285,245)

# Reservations may contain any Ready mix. Maximum available scoped = all
# unreserved, capped by total scoped; minimum uses as much scoped stock as possible.
ready = scope_totals['Ready']
now = (max(0,ready-reserved), min(ready,totals['Ready']-reserved))
assert now == (75,245)

def added_by(deadline, scope=None):
    return sum(int(r['seat_count']) for r in active if r['status'] in ('QA','In development')
               and r['ready_or_target']<=deadline and (scope is None or r['workflow'] in scope))

cut = '2028-01-31'
end = '2028-02-29'
assert 'Feb 29, 2028' in read(EVENTS/'s4-ravi-extension.md')
jan = tuple(x+added_by(cut,scoped) for x in now)
feb = tuple(x+added_by(end,scoped) for x in now)
assert jan == (500,670) and feb == (875,1045)
assert now[1]+added_by(cut) == 850
assert added_by(end,scoped)-added_by(cut,scoped) == 375
for r in active:
    if r['status'] == 'In development':
        prev = next(q for q in rows if q['snapshot']==past and q['batch_id']==r['batch_id'])
        assert date.fromisoformat(r['ready_or_target']) - date.fromisoformat(prev['ready_or_target']) == timedelta(days=7)
min_size = int(re.search(r'for (\d+) or more optional seats', docket)[1])
tier = number(re.search(r'\$\d+/user/year', docket)[0])
assert jan[1] < min_size <= feb[0] and 'confirmed provision-ready by Jan 31' in docket
assert (cents(tier*(1-new_margin)),1-tier*(1-new_margin)/list_price) == (D('402.50'),D('.28125'))
size_day = date(2028,1,18)
assert size_day + timedelta(weeks=4) == date(2028,2,15) and size_day + timedelta(weeks=6) == date(2028,2,29)

retail = read(SOLUTION/'reference_s4_customer_quote.md')
pair = read(SOLUTION/'reference_s4_partner_quote.md')
cover = read(SOLUTION/'reference_s4_customer_email.md')
ledger = read(SOLUTION/'reference_s4_internal_reconciliation.md')
plan = read(SOLUTION/'reference_deal_plan.md')
require(retail, unit, *gross, sum(gross), ps, ps/2, sum(gross)+ps)
require(cover, unit, gross[0], ps)
require(pair, *gross, b_unit, *new_w, sum(new_w), gross[0]-new_w[0])
require(plan, b_unit, *new_w, sum(new_w), sum(gross), ps)
require(ledger, catalog, live, catalog-live, reserved, a_unit, b_unit, *new_w, *old_w,
        old_w[0]-new_w[0], old_net-new_w[0], old_net-old_w[0])
for outset in (retail, cover, pair, ledger, plan):
    assert 'February 29, 2028' in outset

# Exercise runtime parsing/rewriting from actual earlier references in an
# isolated scratch dir. No changes to evidence or any upstream artifacts.
script = read(SOLUTION/'solve.sh').split("python3 - <<'PY_ORACLE'\n",1)[1].split('\nPY_ORACLE',1)[0]
with TemporaryDirectory(prefix='verify-ver-s4-') as work:
    tmp = Path(work)
    for k in (1,3,4):
        (tmp / 'output' / f'stage_{k}').mkdir(parents=True)
    (tmp / 'deal').mkdir()
    stage1 = tmp/'output/stage_1/s1_partner_quote.md'
    stage3 = tmp/'output/stage_3/s3_customer_recap.md'
    stage1.write_text(s1)
    stage3.write_text(s3)
    late = tmp/'evidence/stage_4/late'
    late.mkdir(parents=True)
    src = script.replace("Path('/app')", f'Path({work!r})')
    src = src.replace('subprocess.run(', 'print(').replace('check=True)', ')')
    def run():
        subprocess.run(['python3','-c',src],check=True,capture_output=True,text=True)
        return read(tmp/'output/stage_4/s4_partner_quote.md')
    first = run()
    assert '$421.20' in first and 'January 31, 2028' in first
    for name in ('grant-certified-rider','tom-validity'):
        (late/f'{name}-2028-01-10.md').write_text(read(EVENTS/f's4-{name}.md'))
    pending = run()
    assert '$409.50' in pending and 'January 31, 2028' in pending
    for name in ('s4_customer_email.md','s4_customer_quote.md'):
        assert 'January 31, 2028' in read(tmp/'output/stage_4'/name)
    assert 'will confirm once approved' in read(tmp/'output/stage_4/s4_customer_email.md')
    (late/'ravi-extension-2028-01-10.md').write_text(read(EVENTS/'s4-ravi-extension.md'))
    approved = run()
    assert '$409.50' in approved and 'February 29, 2028' in approved
    # A consistent alternative prior basis changes the internal comparison only.
    stage1.write_text(s1.replace('10%','11%').replace('437.40','432.54').replace('288,684.00','285,476.40'))
    assert '$409.50' in run()
    assert '$432.54' in read(tmp/'output/stage_4/s4_internal_reconciliation.md')
    assert '$432.54' not in run()
    # Conflicting input A is held, not guessed from the original answer key.
    stage3.write_text(s3.replace('$468.00','$469.00'))
    for generated in (tmp/'output/stage_4').glob('*.md'):
        generated.unlink()
    subprocess.run(['python3','-c',src],check=True,capture_output=True,text=True)
    assert 'on hold' in read(tmp/'output/stage_4/s4_internal_reconciliation.md')
    assert list((tmp/'output/stage_4').glob('*.md')) == [tmp/'output/stage_4/s4_internal_reconciliation.md']
print('PASS: both margin schedules, commercial/PS arithmetic, forecast deltas, capacity bounds, both validity branches and earlier-artifact substitution.')
