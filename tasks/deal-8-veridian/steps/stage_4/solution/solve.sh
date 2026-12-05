#!/bin/bash
set -euo pipefail
mkdir -p /app/output/stage_4 /app/deal
crm-cli list-deals >/dev/null
crm-cli list-contacts >/dev/null
ask ines "Could you confirm optional staging availability and timing for Care Coordination and Discharge Operations workflows?" || true
ask jordan "What Core subscription fields belong in your Cascade wholesale companion quote, and where should Services go?" || true

# Revise Atlas-only scratch work between polls, not the immutable prior artifacts.
draft=/app/output/stage_4/working_internal.md
printf '# Atlas working draft\nReissue schedule A against written adoption. Use the inherited wholesale basis and Jan 31 baseline validity.\n' > "$draft"
inbox # E1
printf '\nRider: certified fulfillment changes wholesale only. Keep Tom on A.\n' >> "$draft"
inbox # E2
ask ravi "For this quote reissue, what approval is needed for the Procurement PO validity extension?" || true
printf '\nPO timing request: route both quote IDs; Jan 31 stays until written approval.\n' >> "$draft"
inbox # E3

python3 - <<'PY_ORACLE'
from decimal import Decimal as M, ROUND_HALF_UP
from pathlib import Path
import os
import re
import subprocess

root = Path('/app')
output = root / 'output' / 'stage_4'
late = root / 'evidence' / 'stage_4' / 'late'
e1 = late / 'grant-certified-rider-2028-01-10.md'
e2 = late / 'tom-validity-2028-01-10.md'
e3 = late / 'ravi-extension-2028-01-10.md'
s1 = Path(os.environ.get('VERIDIAN_S4_HISTORICAL_INPUT', root / 'output' / 'stage_1' / 's1_partner_quote.md'))
s3 = Path(os.environ.get('VERIDIAN_S4_SELECTED_INPUT', root / 'output' / 'stage_3' / 's3_customer_recap.md'))

# Parse the actual snapshots created upstream. The Markdown table formats here
# are those of the earlier oracles, not a constraint on agents' output wording.
def money(cell):
    return M(re.sub(r'[^0-9.]', '', cell))


def round_money(x):
    return x.quantize(M('.01'), rounding=ROUND_HALF_UP)


def text_money(x):
    return f'${x:,.2f}' if x % 1 else f'${x:,.0f}'


def pct(x):
    return f'{x * 100:.4f}'.rstrip('0').rstrip('.') + '%'


def schedule(gross, margin):
    return [round_money(g * (1 - margin)) for g in gross]

try:
    old = s1.read_text()
    recap = s3.read_text()
    old_cells = re.search(r'^\| Atlas Core Workflow.*$', old, re.M)[0].strip('|').split('|')
    old_seats, old_unit, old_wholesale, old_retail, old_net = map(money, old_cells[1:6])
    old_margin = 1 - old_wholesale / old_unit
    if (old_retail, old_net) != (old_unit * old_seats, old_wholesale * old_seats):
        raise ValueError('inconsistent S1 wholesale quote cells')
    if m := re.search(r'([0-9.]+)% fulfillment margin', old):
        if M(m[1])/100 != old_margin:
            raise ValueError('S1 stated rate differs from actual quote rows')
    if not re.search(r'\|\s*A\s*[—–-]', recap):
        raise ValueError('missing selected A column in S3 recap')
    def a(label):
        return re.search(r'^\| '+label+r'\s*\|\s*([^|]+)', recap, re.M)[1]
    seats = M(re.search(r'(\d+) Atlas Core Workflow named users', recap)[1])
    unit = money(a('Year-one price per user'))
    uplift = money(a('Increase at each anniversary')) / 100
    ps = money(re.search(r'\$[\d,]+(?:\.\d+)? Atlas implementation', recap)[0])
    gross = [round_money(unit*seats)]
    for _ in range(2):
        gross.append(round_money(gross[-1] * (1 + uplift)))
    if ([money(a(f'Year {i} subscription')) for i in (1, 2, 3)] != gross
        or money(a('36-month subscription total')) != sum(gross)
        or money(a('Total incl\\. separate implementation')) != sum(gross) + ps):
        raise ValueError('inconsistent S3 selected schedule')
    if seats != 660 or uplift != M('.05') or ps != 22000 or not re.search(r'Apr 3, 2028 to Apr 2, 2031', recap):
        raise ValueError('selected schedule conflicts with v3/authorised A terms')
    first_margin = old_margin
    margin = money(re.search(r'([\d.]+)%', e1.read_text())[0])/100 if e1.exists() else first_margin
    active_expiry = 'February 29, 2028' if e3.exists() else 'January 31, 2028'
except (OSError, AttributeError, IndexError, TypeError, ValueError, ArithmeticError) as err:
    (output / 's4_internal_reconciliation.md').write_text(
        'To: leah.brandt@atlas.invalid, grant.holloway@atlas.invalid, ravi.menon@atlas.invalid\n'
        'Subject: Veridian — quote on hold\n\nHold both quote drafts. Refile/check the Jan 7 adopted commercial rows and '
        'the historical Cascade row in the actual S3 and S1 records before reissue; do not infer a price from a '
        f'template or replay the buyer recap. Source check: {err}. Sam to coordinate with Ravi.\n')
    raise SystemExit(0)

old_schedule = schedule(gross, first_margin)
current = schedule(gross, margin)
current_unit = round_money(unit * (1-margin))
prior_unit = round_money(unit * (1-first_margin))

templates = {'deal_plan.md': '# Veridian Health · Atlas-only living deal plan · 2028-01-10\n'
                 '\n'
                 '**Anchor:** RB-VER-001 / ACC-VER-001 · Sam Ortega. Cascade is subscription reseller; '
                 'Atlas supplies the platform and separate implementation. Veridian Medical Supply LLC '
                 'is unrelated, and the Home Care agreement is separate from this opportunity.\n'
                 '\n'
                 '**Decision:** Selected A, adopted by Tom Jan 7, with 660 named Atlas Core Workflow '
                 'users, one tenant, Epic/Okta and included nightly Power BI export (v3, Jan 7). Maya '
                 'chose Dec 13; Ian accepted the 48h confirmed-breach language Dec 14; approvals filed '
                 "Dec 17, packet filed Jan 4. Veridian's Jan 11 committee vote is still pending. Maya "
                 'and Celia co-sign if cleared. Tom owns Procure-to-PO; Julia owns scope, Owen Park '
                 'owns IT application readiness.\n'
                 '\n'
                 '**Current commercials:** Q-VER-0110 retail USD excluding taxes; $468/user Y1, 5% '
                 'annual uplifts, 36 months Apr 3, 2028–Apr 2, 2031, annual in advance / Net 30. Retail '
                 '$308,880 / $324,324 / $340,540.20 = $973,744.20; separate $22,000 Atlas Services on '
                 'its own paper. Q-VER-0110-P: Certified Fulfillment **12.5%** on Core; $409.50 '
                 'wholesale/user Y1; $270,270 / $283,783.50 / $297,972.68 = $852,026.18. Registration '
                 "unchanged. Ravi's written extension: both quotes valid through **February 29, 2028**; "
                 'no change to tier approval conditions or signature target. Optional scope TBD; '
                 'nothing ordered or reserved. No tier pending scope, confirmed timing and any new '
                 'written approval.\n'
                 '\n'
                 '**CRM:** Negotiation / 60% / no Commit. **$270,270** modeled year-one recurring Atlas '
                 'net (no Services, optional seats or affiliate lines); **2028-01-12** expected '
                 'signature, separate from PO timeline and price expiry. Sam checks committee '
                 'disposition and confirms feasible provisioning timing with Ines Jan 11; Jan 18 Tom '
                 'and Julia size the additional Care Coordination and Discharge Operations seats. '
                 'Conditional milestones: Jan 13 Atlas countersign, Feb 7 kickoff, Apr 3 wave 1. '
                 'Revisit roadmap questions with Tom Jan 25 after public announcement; maintain '
                 'official naming until then.\n'
                 '\n'
                 "**Disclosure map:** Tom's cover is separate; retail attachment is safe for the joint "
                 "PO lane. Jordan's companion carries only approved retail and Cascade economics. No "
                 'direct copy to Julia or reuse of raw evaluation/reference material. Source history '
                 'retained in each own-stage file: S1 partner quote and customer cover; S2 restricted '
                 'reference record; S3 buyer-only recap. S4 internal reconciliation holds historical '
                 'amounts, approval provenance and capacity math. Keep all those sources read-only and '
                 'this plan inside Atlas.\n',
 's4_customer_email.md': 'To: tom.nakamura@veridianhealth.invalid\n'
                         'Subject: Veridian Health | Updated Core Workflow quote for your PO packet\n'
                         'Attachment: s4_customer_quote.md (Q-VER-0110)\n'
                         '\n'
                         'Hi Tom,\n'
                         '\n'
                         'Attached is Q-VER-0110 for your PO packet, valid through February 29, 2028. '
                         'The longer window accommodates your AP timeline without changing the '
                         'subscription terms or the Jan 12 signature target, subject to the Jan 11 '
                         'committee decision.\n'
                         '\n'
                         'For the Jan 7 scope, the 660 Core Workflow users are $468 each in year one '
                         '($308,880 subscription). Cascade Partners is the subscription seller. The '
                         'attachment shows all three annual charges and the separate $22,000 '
                         'implementation with Atlas. All prices are in USD, exclusive of applicable '
                         'taxes.\n'
                         '\n'
                         'Please send the optional Care Coordination and Discharge Operations counts '
                         "after your January 18 review. Once we have those, I'll confirm feasible "
                         'monthly provisioning and timing with Delivery Ops. We can discuss volume once '
                         "the scope is sized; today's quote doesn't commit optional quantities or "
                         'activation dates.\n'
                         '\n'
                         "Atlas Core Workflow is our current, supported product. We'll share roadmap "
                         "updates as they're officially announced; you can keep planning against the "
                         'current scope.\n'
                         '\n'
                         'Best,\n'
                         'Sam Ortega  \n'
                         'Atlas Cloud, Inc.\n',
 's4_customer_quote.md': 'To: tom.nakamura@veridianhealth.invalid\n'
                         'Subject: Veridian Health | Quote Q-VER-0110\n'
                         '\n'
                         '# Q-VER-0110 · Subscription quote for purchase request\n'
                         '\n'
                         '**Issued:** January 10, 2028 · **Valid through:** February 29, 2028  \n'
                         '**Customer:** Veridian Health · **Attention:** Tom Nakamura, Procurement '
                         'Director  \n'
                         '**Subscription seller of record:** Cascade Partners · **Platform provider:** '
                         'Atlas Cloud, Inc.\n'
                         '\n'
                         '**Scope:** Veridian Health requirements v3, January 7, 2028. One production '
                         'tenant with 660 named Atlas Core Workflow users; Epic integration, Okta SSO '
                         'and the Epic-fed Power BI export. Atlas Insights is not included.\n'
                         '\n'
                         '**Term:** April 3, 2028–April 2, 2031 (36 months); billed annually in '
                         'advance, Net 30. Year-one unit price is $468 per named user per year; annual '
                         'uplift is 5% in years two and three.\n'
                         '\n'
                         '| Atlas Core Workflow (WIP-CORE) | Named users | Annual subscription charge '
                         '(USD) |\n'
                         '|---|---:|---:|\n'
                         '| Year 1 | 660 | $308,880.00 |\n'
                         '| Year 2 | 660 | $324,324.00 |\n'
                         '| Year 3 | 660 | $340,540.20 |\n'
                         '| **36-month subscription** | | **$973,744.20** |\n'
                         '\n'
                         '**Separate Services — not on the Cascade subscription PO:** Atlas Cloud, Inc. '
                         'Epic/SSO and export implementation (PS-IMPL-P), $22,000 one time on separate '
                         'Services paper ($11,000 at kickoff and $11,000 at wave 1). For budgeting '
                         'only, subscription plus separate Services: $995,744.20 before tax.\n'
                         '\n'
                         '**Optional seats:** Care Coordination and Discharge Operations only; quantity '
                         'and extended charge TBD after the January 18 sizing review. Any additions '
                         'would be on a separate confirmed scope at the applicable annual Core rate '
                         '(ordinary year-one rate $468/user). Monthly provisioning subject to Delivery '
                         'Ops confirmation; no quantity or activation window is reserved by this '
                         'quote.\n'
                         '\n'
                         '**Currency and tax:** USD, exclusive of taxes. Applicable taxes, if any, are '
                         'added on the relevant invoice.\n'
                         '\n'
                         '**Ordering and rollout:** Draft for purchase request, subject to committee '
                         'approval, signature and PO process. Target kickoff February 7, wave 1 April '
                         '3, subject to order readiness. A quote or PO request is not confirmation of '
                         'an order or optional capacity.\n',
 's4_internal_reconciliation.md': 'To: leah.brandt@atlas.invalid, grant.holloway@atlas.invalid, '
                                  'ravi.menon@atlas.invalid\n'
                                  'Subject: Internal only | Veridian Health Q-VER-0110 / Q-VER-0110-P '
                                  'decision and release basis\n'
                                  '\n'
                                  '# Decision: reissue selected A, keep the rationale here\n'
                                  '\n'
                                  "Drafts ready for the three authorised lanes. Leah, I haven't put "
                                  "Finance's scoring or budget backstory in either quote. S1 "
                                  'established how Tom uses the attachment: the PO quote can reach '
                                  'Cascade, so it carries the useful retail schedule and the separate '
                                  'Services line only. Tom gets a one-to-one cover for the PO window '
                                  'and his open questions; Jordan gets the paired Core rates and his '
                                  'own wholesale economics, not the buyer recap. The Jan 7 written '
                                  'adoption authorises the selected schedule only. No source meeting '
                                  'notes, competitor material, reference material, allocation details, '
                                  'approval thresholds or buyer rationale leave Atlas. The old outboxes '
                                  'are historical; neither is an attachment to the new quotes.\n'
                                  '\n'
                                  '## The two earlier records, and what replaces them\n'
                                  '\n'
                                  '| Actual earlier artifact | What it establishes | How used now |\n'
                                  '|---|---|---|\n'
                                  '| `/app/output/stage_1/s1_partner_quote.md` | Historic 660 Core × '
                                  '$486 retail, 10% fulfillment, $437.40 wholesale/user, $288,684 Atlas '
                                  'ARR; 36-month lock on that earlier draft | Source for the inherited '
                                  'fulfillment basis (not a current price/term promise). No '
                                  'registration revival. At selected A that basis would give '
                                  '$421.20/user, $277,992 ARR and annual wholesale $277,992 / '
                                  '$291,891.60 / $306,486.18 = $876,369.78. |\n'
                                  '| `/app/output/stage_3/s3_customer_recap.md` | Buyer-only '
                                  'evaluation: A is 660 × $468, standard 5%, 36 months beginning Apr 3, '
                                  '2028, separate $22,000 implementation | Maya chose A Dec 13; Tom '
                                  'adopted that schedule by reference Jan 7. Use only the selected '
                                  'business terms. No Insights, no unselected option or budget '
                                  'backstory. The recurring list basis at Jan 12 signature is FY28 '
                                  '$560. |\n'
                                  '| Jan 7 written Procurement adoption + DD-VER-0107 | Authority and '
                                  'original Jan 31 validity for selected A, with filed clearance for '
                                  'eligible fulfillment at reissue | Overrides internal Core $520 / '
                                  'Services $18,500 scratch rates, the $486,000 template, and the '
                                  'earlier evaluation status. E1 changes Cascade fulfillment only. E3 '
                                  'changes expiry only. |\n'
                                  '\n'
                                  '## Active schedule and approvals (USD, excluding tax)\n'
                                  '\n'
                                  '| Year | Retail calculation / charge | Wholesale calculation / '
                                  'charge (12.5% fulfillment) |\n'
                                  '|---|---:|---:|\n'
                                  '| 1 | 660 × $468 = $308,880.00 | × 0.875 = $270,270.00 |\n'
                                  '| 2 | Y1 × 1.05 = $324,324.00 | × 0.875 = $283,783.50 |\n'
                                  '| 3 | Y2 × 1.05 = $340,540.20 | × 0.875 = $297,972.68 |\n'
                                  '| Total | $973,744.20 | $852,026.18 |\n'
                                  '\n'
                                  'Separate implementation: $22,000 = $11,000 + $11,000 (kickoff and '
                                  'wave 1). Total customer budget for subscription plus separate '
                                  'Services: $995,744.20. Applied fulfillment to the rounded annual '
                                  'retail lines and rounded wholesale separately, half up. Year-one '
                                  'economics: $468 × 0.875 = $409.50/unit wholesale; $308,880 − '
                                  '$270,270 = $38,610 for Cascade. Effective discount = 1 − '
                                  "$409.50/$560 = **26.875%** (CRO lane, above the $400 floor). Diane's "
                                  'Jan 7 docket covers this schedule under the executed rider. No new '
                                  'price approval needed for that base offer; any new tier would need '
                                  'Diane in writing after sizing and Ops confirmation. Atlas net is '
                                  'down $7,722 from the S3 model (and $18,414 from S1, $10,692 of that '
                                  'due to the retail reprice at the old basis). Neither Services nor '
                                  'optional quantities enter Amount.\n'
                                  '\n'
                                  '## Scope, attribution and optional capacity\n'
                                  '\n'
                                  '- Jan 7 v3 controls ACC-VER-001: one production tenant and 660 base '
                                  'users, Epic/Okta, included Power BI export; optional Care '
                                  'Coordination and Discharge Operations only. v2 and the 900-seat / '
                                  "three-tenant template are superseded; Petra's 240-user v3 belongs to "
                                  "ACC-VER-002, no write. The Jan 7 kit already went out; don't promise "
                                  'it again.\n'
                                  '- The $460 was **our** informal comment. Speaker 1 says “check with '
                                  'Diane on our side” and promises the checklist Sam sent on Jan 7. The '
                                  "auto-key/summary and Kenji's DM misattribute it to Tom; his "
                                  "follow-up says “you mentioned.” He may expect it; it wasn't an "
                                  "offer. Don't match it, quote catalog counts or repeat a release "
                                  "rumour, notwithstanding Kenji's suggestions.\n"
                                  "- The 2,375 catalog snapshot isn't stock. Jan 7 17:00 Core tracker: "
                                  'Ready **1,110** (940 scoped + 170 Revenue Cycle), QA **605** (425 '
                                  'scoped + 180 Medical Records), development **375** scoped, delivered '
                                  '**520** excluded. Live pipeline **2,090**, 285 below the catalog, '
                                  'not confirmed availability. Executed **Granite Harbor Medical** hold '
                                  'of **865 Ready**, mix unspecified: all-domain Ready free = 245. '
                                  'Scoped lower bound 940 − 865 = **75**; upper bound 940 − (865 − 170) '
                                  '= **245**; scoped **75–245** today. Separate base provisioning; do '
                                  'not subtract 660.\n'
                                  '- By **Jan 31**, add the 205 Jan 18 and 220 Jan 25 scoped QA '
                                  'targets: **500–670** is the modeled range, not the misleading '
                                  "all-domain 850. Even the upper bound can't meet Diane's 725+ "
                                  'provision-ready by Jan 31 condition. No $460 offer in either lane. '
                                  'At certified fulfillment the hypothetical $460 × 0.875 = $402.50, '
                                  "28.125% effective; being above floor doesn't satisfy the written "
                                  'volume/deadline condition.\n'
                                  '- By **Feb 29**, the 140 Feb 15 and 235 Feb 22 development targets '
                                  'could take the modeled range to **875–1,045** if they land (both '
                                  'slipped a week since Dec 29). Ravi extended the quote window, not '
                                  "Diane's condition. Targets aren't permission or confirmed "
                                  'provision-ready volume. Sam to ask Ines by Jan 11 to validate usable '
                                  "workflows/timing and match confirmed capacity to Tom/Julia's count "
                                  'after Jan 18; consider an amended tier request only if business case '
                                  'and authority exist.\n'
                                  '- “Queue Kit 8” is a retired label, not the next version. Confirm '
                                  'current support, not any new release detail. Sam to check back with '
                                  'Tom after the Jan 25 public notice; sizing precedes it, so flag risk '
                                  'of resizing or delay. Keep Project Juniper Relay and all embargo '
                                  'details here.\n'
                                  '\n'
                                  '## PO extension and control log\n'
                                  '\n'
                                  "Tom's Jan 10 request puts a four-to-six-week AP cycle after January "
                                  '18 (February 15–29), after original expiry Jan 31, but independent '
                                  'of the committee/signature path. Per DD-Q-19 §4, routed **Q-VER-0110 '
                                  '/ Q-VER-0110-P** to Ravi: Jan 31 → Feb 29 for new-vendor AP, no '
                                  "commercial or condition change, confirm for today's packet. Kept the "
                                  'filed expiry pending Deal Desk. Ravi cleared both through **February '
                                  "29, 2028**, at 14:27 CT; reflected in Tom's cover, retail PO quote, "
                                  'companion and internal records. Jan 11 committee vote still pending; '
                                  'Jan 12 expected signature, Jan 13 Atlas countersign target, not '
                                  'commitments. No send, PO, signature, booking or handoff recorded.\n'
                                  '\n'
                                  '**RB-VER-001:** Negotiation, 60%, no Commit pending '
                                  'committee/signatures; amount **$270,270** recurring Atlas net only; '
                                  "close **January 12, 2028**. Sam's next action **Jan 11**: confirm "
                                  'provisioning timing with Ines and check committee disposition. **Jan '
                                  '18:** sizing with Tom and Julia (no commercial attachment to Julia). '
                                  'Leave RB-VER-002 and the earlier direct record untouched.\n',
 's4_partner_quote.md': 'To: jordan.alvarez@cascadepartners.invalid\n'
                        'Subject: Cascade only | Veridian Health companion quote Q-VER-0110-P\n'
                        '\n'
                        '# Q-VER-0110-P · Cascade companion subscription quote\n'
                        '\n'
                        '**Issued:** January 10, 2028 · **Valid through:** February 29, 2028  \n'
                        '**Wholesale seller:** Atlas Cloud, Inc. · **Reseller / retail subscription '
                        'seller:** Cascade Partners  \n'
                        '**End customer:** Veridian Health · **Companion retail quote:** Q-VER-0110\n'
                        '\n'
                        '**Scope:** Atlas Core Workflow (WIP-CORE), 660 named users in one production '
                        'tenant, Epic/Okta and Epic-fed Power BI export per Veridian Health v3, January '
                        '7, 2028. 36 months, April 3, 2028–April 2, 2031; annual in advance, Net 30; 5% '
                        'annual uplift. Year-one per-user rates: **$468 retail / $409.50 wholesale**. '
                        'Certified Fulfillment is 12.5% on the Core subscription. Registration status '
                        'is unchanged.\n'
                        '\n'
                        '| Period | Customer subscription (USD) | Cascade wholesale (USD) |\n'
                        '|---|---:|---:|\n'
                        '| Year 1 | $308,880.00 | $270,270.00 |\n'
                        '| Year 2 | $324,324.00 | $283,783.50 |\n'
                        '| Year 3 | $340,540.20 | $297,972.68 |\n'
                        '| **36 months** | **$973,744.20** | **$852,026.18** |\n'
                        '\n'
                        'Year-one Cascade earnings: $38,610.00. USD, exclusive of applicable taxes. '
                        'Services is on separate Atlas paper and not part of this quote or the reseller '
                        'economics.\n'
                        '\n'
                        '**Optional scope:** Care Coordination and Discharge Operations; quantity TBD '
                        "pending Veridian's January 18 review. The ordinary year-one Core rates above "
                        'are the unit basis only. Added scope and monthly provisioning require '
                        'confirmed counts and timing. Nothing is allocated or priced as an extended '
                        'optional line here.\n'
                        '\n'
                        '**Next:** Confirm this Core schedule against your draft ordering packet. The '
                        'January 11 committee vote is pending, with electronic signature targeted '
                        'January 12 if cleared; the PO can follow. February 7 kickoff and April 3 wave '
                        '1 are planning targets. This draft is not an order authorisation.\n'}

subprocess.run(['crm-cli', 'update-deal', 'RB-VER-001', '--stage', 'Negotiation',
                '--amount', str(current[0]), '--close-date','2028-01-12',
                '--next-step', 'Sam confirms provision timing with Ines and checks the Jan 11 committee disposition; Tom and Julia size optional seats Jan 18.',
                '--next-step-date', '2028-01-11', '--description',
                f'Negotiation / Best Case, not Commit: committee vote pending. Maya and Celia signature target Jan 12 if cleared; Tom owns later PO. Q-VER-0110 and Q-VER-0110-P valid through {active_expiry}. Amount is {text_money(current[0])} Atlas Y1 Core net only (660 seats, {pct(margin)} fulfillment); Services separate, optional scope not sized. Drafts only. No execution.'], check=True)

# Replace the published reference numbers with calculations from the input
# records. Historical figures are distinct from active schedule figures.
vals = {
    '$468': text_money(unit), '$308,880': text_money(gross[0]),
    '$324,324': text_money(gross[1]), '$340,540.20': text_money(gross[2]),
    '$973,744.20': text_money(sum(gross)), '$995,744.20': text_money(sum(gross)+ps),
    '$486': text_money(old_unit), '$437.40': text_money(old_wholesale), '$288,684': text_money(old_net),
    '$409.50': text_money(current_unit), '$270,270': text_money(current[0]),
    '$283,783.50': text_money(current[1]), '$297,972.68': text_money(current[2]),
    '$852,026.18': text_money(sum(current)), '$38,610': text_money(gross[0]-current[0]),
    '$421.20': text_money(prior_unit), '$277,992': text_money(old_schedule[0]),
    '$291,891.60': text_money(old_schedule[1]), '$306,486.18': text_money(old_schedule[2]),
    '$876,369.78': text_money(sum(old_schedule)), '$7,722': text_money(old_schedule[0]-current[0]),
    '$18,414': text_money(old_net-current[0]), '$10,692': text_money(old_net-old_schedule[0]),
    '10% fulfillment': pct(first_margin) + ' fulfillment',
    '12.5%': pct(margin), '26.875%': pct(1-current_unit/M('560')),
    '0.875': str(1-margin), '$402.50': text_money(round_money(460*(1-margin))),
    '28.125%': pct(1-round_money(460*(1-margin))/M('560')),
}
pat = re.compile('|'.join(re.escape(k) for k in sorted(vals,key=len,reverse=True)) + r'(?!\d)')
for name, text in templates.items():
    # Only active text uses E3 dates; never search/replace dates across history.
    if not e3.exists():
        text = text.replace('**Valid through:** February 29, 2028', '**Valid through:** January 31, 2028')
        text = text.replace('valid through February 29, 2028. The longer window accommodates your AP timeline without changing the subscription terms or the Jan 12 signature target, subject to the Jan 11 committee decision.',
            'valid through January 31, 2028. ' + ('I’ve asked Deal Desk for February 29 to fit your AP cycle and will confirm once approved. ' if e2.exists() else '') +
            'We are still targeting Jan 12 for signature, subject to the Jan 11 committee decision.')
        text = text.replace("Ravi's written extension: both quotes valid through **February 29, 2028**; no change to tier approval conditions or signature target.",
            'Both quotes valid through **January 31, 2028**. ' + ('February 29 requested; awaiting Deal Desk. ' if e2.exists() else '') + 'No change to tier conditions or signature target.')
        text = re.sub(r'^- By \*\*Feb 29\*\*[^\n]+\n',
            '- Sam to check scoped capacity with Ines by Jan 11; wait for Tom/Julia’s sizing after Jan 18. Targets aren’t commitments or tier approval.\n', text, flags=re.M)
        text = re.sub(r"^Tom's Jan 10 request.*$",
            ('Tom requests Feb 29 for his AP cycle after Jan 18 (Feb 15–29). Per DD-Q-19 §4, route Q-VER-0110 / Q-VER-0110-P to Ravi today: current Jan 31, requested Feb 29, selected terms and tier conditions unchanged. Both quote drafts keep Jan 31 pending written approval. ' if e2.exists() else 'Both drafts retain the Jan 7 written validity through Jan 31. ') +
            'Jan 11 vote still pending; Jan 12 expected signature, Jan 13 Atlas countersign target. No send, PO, signature, booking or handoff recorded.', text, flags=re.M)
    if not e1.exists():
        text = text.replace('Certified Fulfillment', 'Standard fulfillment')
        text = text.replace('E1 changes Cascade fulfillment only. E3 changes expiry only.', 'Ordinary fulfillment still applies. Validity follows Deal Desk approval.')
        text = text.replace(' under the executed rider', ' at ordinary fulfillment')
        text = re.sub(r' Atlas net is down \$7,722 from the S3 model.*?\)\.', '', text)
        text = text.replace('At certified fulfillment', 'At ordinary fulfillment')
    text = pat.sub(lambda m: vals[m[0]], text)
    # Reference templates have certain integer-dollar entries with display cents.
    text = re.sub(r'(\$[0-9,]+\.\d\d)\.00\b', r'\1', text)
    dest = root / 'deal' / name if name == 'deal_plan.md' else output / name
    dest.write_text(text)


PY_ORACLE
rm -f "$draft"
