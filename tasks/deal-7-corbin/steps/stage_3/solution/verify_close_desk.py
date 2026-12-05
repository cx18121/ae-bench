#!/usr/bin/env python3
"""Recompute the close-desk answer key from evidence and prior approved oracle outputs."""
import csv
import json
import re
from datetime import date, datetime, timedelta
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_UP
from pathlib import Path
from zoneinfo import ZoneInfo

SOL = Path(__file__).resolve().parent
STAGE = SOL.parent
TASK = SOL.parents[2]
EV = STAGE / 'workdir/evidence/stage_3'
EVENTS = TASK / 'environment/events'
S2 = STAGE.parent / 'stage_2'
CENT = D('0.01')


def read(pattern, folder=EV):
    matches = list(folder.glob(pattern))
    assert len(matches) == 1, (folder, pattern, matches)
    return matches[0].read_text()


def values(pattern, text):
    match = re.search(pattern, text)
    assert match, pattern
    return tuple(D(s.replace(',', '')) for s in match.groups())


def cash(value):
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def floor(value):
    return value.quantize(CENT, rounding=ROUND_DOWN)


def date27(monthday):
    return date.fromisoformat('2027-' + monthday)


def stamp(monthday, hour, zone='America/Los_Angeles'):
    return datetime.combine(date27(monthday), datetime.min.time(), ZoneInfo(zone)) + timedelta(hours=hour)


def bday_after(today, count, closed):
    while count:
        today += timedelta(days=1)
        count -= int(today.weekday() < 5 and today not in closed)
    return today


ng = read('Gmail - Theo*')
pell = read('Gmail - Anya*')
cor = read('Gmail - Dale*')
msa = read('CTR-COR-*')
terms = read('Professional Services*')
cap, buyer_cut, tax_pct = (values(p, ng)[0] for p in (r'released \$([\d,]+)', r'do (\d+)% off', r'Apply \*\*(\d+)%'))
core, list_unit, stale_ng = values(r'WIP-CORE \| (\d+) \| \$(\d+) \| \$(\d+)', read('Q-NG*'))
ps_unit, teach_unit = (values(p, terms)[0] for p in (r'PS-NEW \| per operation center \| \$([\d,]+)', r'PS-TRAIN \| per operation center \| \$([\d,]+)'))
review = values(r'aggregating to \$([\d,]+)', read('Finance Quarter*'))[0]
yard = values(r'add (\d+) named Core seats', ng)[0]
tax = tax_pct / 100
ps, train = 2 * ps_unit, 2 * teach_unit
full_ceiling = floor(cap / (core * (1 + tax)))
no_review_ceiling = floor((cap - ps + review - CENT) / (core * (1 + tax)))
ng_full_unit = full_ceiling.to_integral_value(rounding=ROUND_DOWN)
ng_unit = list_unit * D('.8')
ng_full, ng_arr = core * ng_full_unit, core * ng_unit
ng_tax = cash(ng_arr * tax)


def all_in(unit, credit=0, add=0):
    subscription = unit * core
    return subscription + cash(subscription * tax) + ps - credit + add


credit_min = all_in(ng_unit) - cap
# Round request up to nearest $100 for a small safety margin within Celia's authority.
credit = credit_min.quantize(D('1E2'), rounding='ROUND_UP')
assert (full_ceiling, no_review_ceiling, ng_full_unit, ng_unit) == (D('456.73'), D('440.70'), 456, 440)
assert (ng_full, ng_arr, ng_full - ng_arr, ng_tax) == (273600, 264000, 9600, 10560)
assert ps == 35000 and ps - credit == 10400 and ng_arr + ps - credit == 274400
assert all_in(stale_ng) == 343880 and stale_ng * core + ps == 332000
assert all_in(list_unit * D('.85'), ps) == 291720
asked_unit = list_unit * (1 - buyer_cut / 100)
assert (asked_unit, asked_unit * core, all_in(asked_unit), all_in(asked_unit, ps)) == (429, 257400, 302696, 267696)
assert all_in(ng_full_unit, ps) == 284544
assert credit_min == 24560 and credit == 24600 < review
assert all_in(ng_unit, credit) == 284960 and all_in(ng_unit, credit, train) == 289160
assert train == 4200 and credit + train == 28800 >= review
assert floor((cap - ps - train + review - CENT) / (core * (1 + tax))) == D('433.97') < ng_unit

p_units, p_unit = values(r'\*\*(\d+) seats at \$(\d+) per seat', pell)
p_arr = p_units * p_unit
se_unit, se_total = values(r'live with \$(\d+) a user.*?put \$([\d,]+)', read('Slack DM - Ravi*'))
pricing = [row for row in csv.DictReader(line for line in read('Central Pipeline*').splitlines() if not line.startswith('#'))]
stale_p = D(next(r['unit_usd'] for r in pricing if r['account_id'] == 'ACC-COR-014'))
assert (p_arr, 3 * p_arr, se_unit * p_units, p_units * stale_p) == (379500, 1138500, se_total, 357750)
assert se_total == 395250

# Read the approved working target from the *S2 oracle artifact*, never from the S3 evidence.
prior = read('reference_internal_negotiation_plan.md', S2 / 'solution')
qty, core_unit, block_count, block_unit = values(r'Target, COR-APR26 v3[^\n]*?\| \*\*(\d+) × \$([\d,]+) = \$[\d,]+\*\* \| \*\*(\d+) × \$([\d,]+)', prior)
waiver = values(r'October–March runs; \*\*× \$0\.015 = \$([\d,]+)', prior)[0]
old_qty, old_unit = values(r'\| WIP-CORE \| ([\d,]+) \| \$450\.00 \| \$470\.00 \| \$([\d,]+)', msa)
cohort = values(r'cohort, (\d+) AI Ops', read('s3-corbin-scope.md', EVENTS))[0]
apr_runs, usage_rate = values(r'Apr 1–30 \| ([\d,]+) \| \$([\d.]+)', read('Call notes*'))
po = values(r'PO-COR-62017 for \*\*\$([\d,.]+)', cor)[0]
legacy_limit = values(r'subscribing to \*\*(\d+) or more', msa)[0]
current_limit = values(r'with \*\*“(\d+) or more”', msa)[0]
assert legacy_limit == 500 < core < current_limit == core + yard
assert all_in(old_unit, ps) == 305760 > cap
assert (yard * ng_unit, old_qty * (old_unit - ng_unit), (qty - cohort) * (core_unit - ng_unit)) == (66000, 60000, 44150)
assert (waiver, apr_runs * usage_rate, waiver + apr_runs * usage_rate) == (17490, 6750, 24240)

runtime = block_count * block_unit
renew = (qty - cohort) * core_unit + runtime
old_arr = old_qty * old_unit
prior_arr = qty * core_unit + runtime
bridge_n = (date27('05-31') - date27('05-28')).days + 1
stub = cash(runtime * bridge_n / 365)
pre_total, total = prior_arr + stub, renew + stub
assert (qty, qty-cohort, core_unit, runtime, old_arr) == (918, 883, 490, 136800, 588000)
assert (prior_arr, renew, renew-prior_arr) == (586620, 569470, -17150)
assert bridge_n == 4 and stub == D('1499.18')
assert (pre_total, total) == (D('588119.18'), D('570969.18'))
assert (pre_total - po, po - total) == (D('4119.18'), D('13030.82'))
# Partial S2 answers: at tier price Runtime is 10 × $15,200; don’t subtract if never added.
partial_rate = values(r'10 blocks at \$([\d,]+)', prior)[0] if re.search(r'10 blocks at \$([\d,]+)', prior) else 15200
assert partial_rate == 15200
partial_runtime = 10 * partial_rate
partial_stub = cash(D(partial_runtime) * bridge_n / 365)
assert partial_stub == D('1665.75')
assert qty * core_unit + partial_runtime + partial_stub == D('603485.75')
assert (qty - cohort) * core_unit + partial_runtime + partial_stub == D('586335.75') > po

seed = json.loads(read('next_stage_crm_seed.json', S2 / 'tests'))['deals']
quota = values(r'Quota: \*\*\$([\d,]+)', read('FY27 Q2 quota*'))[0]
closed = sum(D(row['amount']) for row in seed if row['stage'] == 'Closed Won' and '2027-03-01' <= row['closing_date'] <= '2027-05-31')
commit_pre, commit = closed + p_arr + prior_arr - old_arr, closed + p_arr
all_live, ng_only = commit + ng_arr + renew - old_arr, commit + ng_arr
assert (closed, commit_pre, commit_pre + ng_full, commit_pre + ng_arr, commit, ng_only, all_live) == (412000, 790120, 1063720, 1054120, 791500, 1055500, 1036970)
assert [cash(100 * m / quota) for m in (commit_pre, commit, ng_only, all_live)] == list(map(D, ('75.25','75.38','100.52','98.76')))
assert commit - p_arr == closed

# Locked sequence in Pacific time; AP/SE in Central converted before comparing.
assert stamp('05-25', 12) < stamp('05-25', 14) < stamp('05-25', 17) < stamp('05-26', 12) < stamp('05-26', 15) < stamp('05-26', 17) < stamp('05-28', 12, 'America/Chicago')
assert stamp('05-26', 14) < stamp('05-26', 17) and stamp('06-01', 17) > stamp('05-28', 12, 'America/Chicago')
assert stamp('05-26', 10, 'America/Chicago') < stamp('05-26', 12, 'America/Chicago')
assert bday_after(date27('05-25'), 5, {date27('05-31')}) > date27('05-31')
assert bday_after(date27('05-26'), 1, {date27('05-28'),date27('05-31')}) == date27('05-27')
assert bday_after(date27('05-27'), 1, {date27('05-28'),date27('05-31')}) == date27('06-01')
assert 'No reviews tomorrow' in read('s3-finance-calendar.md', EVENTS)
assert 'pulled the pilot requisition' in read('s3-marta-workshop.md', EVENTS)
activity = list(csv.DictReader(row for row in read('activity_export*').splitlines() if not row.startswith('#')))
assert len(activity) == 205
jobs = [r for r in activity if r['event_type'] == 'Job change detected']
assert len(jobs) == 1 and jobs[0]['timestamp_ct'].startswith('2027-05-17') and 'Portwell' in jobs[0]['detail']
assert all(r['event_type'] == 'Job change detected' for r in activity if r['contact'] == 'Kira Noel' and r['timestamp_ct'] >= '2027-05-14')

# Catch stale outputs after editing the references, not just arithmetic typos in this file.
ng_quote = read('reference_northgate_quote_v3.md', SOL)
cor_quote = read('reference_corbin_quote_v3.md', SOL)
memo = read('reference_internal_close_memo.md', SOL)
for text, amounts in [(ng_quote, [ng_arr, ng_tax, credit, ps, all_in(ng_unit, credit)]), (cor_quote, [core_unit, runtime, renew, stub, total]), (memo, [commit, all_live, ng_only, closed, renew])]:
    for amount in amounts:
        assert f'${amount:,.2f}' in text or (amount == int(amount) and f'${amount:,.0f}' in text), amount
print(f'Northgate ${ng_arr:,.0f} ARR / ${all_in(ng_unit, credit):,.2f} cash; Pellucid ${p_arr:,.0f} retained in Commit.')
print(f'Corbin ${prior_arr:,.0f} → ${renew:,.0f} ARR; ${pre_total:,.2f} → ${total:,.2f} PO basis.')
print(f'Commit ${commit:,.0f}; live close ${all_live:,.0f}; Northgate-only ${ng_only:,.0f}. Verified.')
