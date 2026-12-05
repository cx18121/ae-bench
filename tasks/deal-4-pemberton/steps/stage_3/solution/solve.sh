#!/bin/bash
set -euo pipefail
mkdir -p /app/output/stage_3 /app/sent_emails/stage_3 /app/deal
export PEMBER_CASE=/app/output/stage_2/business_case.md
[[ ! -f "$PEMBER_CASE" ]] || head -n 12 "$PEMBER_CASE"
[[ ! -f /app/deal/deal_plan.md ]] || head -n 30 /app/deal/deal_plan.md
crm-cli list-deals >/dev/null

draft=/app/output/stage_3/internal_cfo_draft.md
late=/app/evidence/stage_3/late
cat > "$draft" <<'DRAFT'
# Sam’s CFO prep — working copy (Apr 19)
Tomorrow 10–10:45 MDT; Sam, Derek, Gail / Laura, Phil (not Rick), Nate. 20% maximum live whole-order authority with Gail present; DD-2291 pending. V3: 400 users / five sites, $220,800 net ACV / $742,400 TCV with PS, fixed 36 months. Audit Committee not triggered on this configuration. April signature is not credible: Apr 21 final paper, May 12 redlines, May 14 signature target. Walk Laura through the $270K current-operations model and validate recurrence; $300,800 / $22,500 = 13.4 months, not within 12. Use the prior Steering case as a comparison, not her screen.
DRAFT
inbox
cat "$late/teresa-new-time-2027-04-19.md"
cat >> "$draft" <<'REVISION'

E1 supersedes the morning invite: 2–2:45 MDT / 3–3:45 CDT / 4–4:45 EDT, same Zoom. Gail is airborne through the slot; Derek is out of pipeline review before it, so Sam+Derek only and 15% live authority. Hold Proposal. Agenda goes to Teresa only after checking other updates.
REVISION
inbox
cat "$late/mei-kc-scope-2027-04-19.md"
cat >> "$draft" <<'REVISION'

E2 supersedes v3 quantity, dates and approval path: Mei joins, one agreement for 480 users / six sites. $264,960 ACV, $874,880 TCV > $750K; May 26 packet, Jun 9 Committee, Jun 11 conditional signature. Same $80K PS. At 8%, payback moves to ~15.3 months and we still have no KC savings data. Ask Mei for the reconciled workload and delivery date. Recheck the open DD-2291 request before carrying any new commercial authority.
REVISION
inbox
cat "$late/deal-desk-dd2291-2027-04-19.md"
ask mei 'For Kansas City added to the agreement, what date can we get a reconciled dispute volume baseline or exceptions data export?' | tee /dev/stderr | grep -qi 'April 23'

# Reconcile against the persisted customer artifact, then freeze only the final email.
cat > /app/output/stage_3/internal_cfo_brief.md <<'BRIEF'
# Pemberton Packaging | CFO meeting brief
**Internal only · Derek Holt, Gail Brennan and Sam Rivera · Apr 19, 2027**

**Recommendation to Derek:** Don't call this an April deal. Even v3 needed final paper after Laura's review: Apr 21 to Corinne, three weeks to May 12 and two weekdays to a May 14 target. Kansas City now brings the agreement to the Audit Committee. Keep Proposal / Best Case, with **June 11 as a conditional signature target**. Use April to confirm the evidence plan, deliver revised paper for review (if Laura wants to proceed) and get security and data moving, not to book an award.

## Tomorrow, in the room

**Tue Apr 20, 2:00–2:45 p.m. MDT / 3:00–3:45 CDT / 4:00–4:45 EDT** (Teresa’s Denver note; supersedes 10:00 MDT). [Same Zoom](https://pembertonpkg.zoom.invalid/j/86120447719). UA 1729 blocks Gail 2:05–4:40 Central; Derek's review ends 2:30 Central. **Sam leads; Derek acts as commercial approver. Gail can review in advance but isn’t attending.** Confirmation sent to Teresa, cc Nate and Mei.

| Person | What they need from us |
|---|---|
| Laura Whitcombe · CFO, economic buyer and signer | A credible plan for cash and free cash flow. DSO from 52 to 45 days by year-end is Pemberton's target, not our projected impact. Lead with measurable dispute, deduction and invoice improvements, flat SG&A, fewer tools and her current-operations payback screen. |
| Phil Ostrander · VP FP&A | Replaces Rick per Teresa’s 09:12 email. Show his team's input basis and ask him to validate invoice and overtime support for a nine-to-seven-day close. |
| Nate Sorensen · Finance Ops VP, champion/data owner | Clear ownership of site handoffs and DSO, no surprise change to the case in front of Laura. Align on the numbers and corrective language before the call. |
| Mei Tanaka · Strategic Sourcing | One agreement for six sites, clean approval gates, clear term and paper status. Ask her to confirm KC extract readiness and how the Controller wants the packet. |

Rick’s January acting-CFO priorities and signing authority are historical. Laura paused Monterrey and associated hiring in the Apr 15 public remarks. Don't frame today as growth enablement. Keep the January workforce boundary from our qualification/deal plan: automation hours go to capacity and service, **not elimination of existing jobs**. For cash SG&A, validate recurrence of overtime and contractor spending and identify signed-off tools to retire. Carry the separate January Mexico licensing boundary: Pemberton México/Monterrey does not enter the licensed scope.

## What changed commercially

| At 8% · fixed 36 months · Enterprise | Apr 8 v3 (historical for scope) | Current planning after Mei (revised paper not yet issued) |
|---|---:|---:|
| Named users / sites | 400 / 5 | **480 / 6** (Kansas City DC +80) |
| List × 92% | $600 × 0.92 = $552/user/year | $552/user/year, same-rate AE planning basis |
| Net year-one subscription (CRM Amount) | 400 × $552 = $220,800 | 480 × $552 = **$264,960** |
| All-term subscription | $662,400 | $794,880 |
| PS-IMPL-STD (up to six sites) | $80,000 once | $80,000 once |
| First-year incl. PS | $300,800 | **$344,960** |
| TCV = annual subscription × 3 + PS | $742,400 | **$874,880** |

500/$300,000 and Rick as EB were a cached, unissued worksheet, not a proposal or live baseline. DD-2207 logged the issued 400-user configuration; 8% is authorized as a same-rate planning basis on the revised configuration, not a transferred approval. TCV rises $132,480 and ACV $44,160. Old TCV was $7,600 below Laura’s strictly-above-$750,000 line; revised TCV is $124,880 above. **Audit Committee before signature.** Even if Gail could apply the theoretical 20% maximum across the whole $944,000 list order (480 × $600 × 3 + $80,000), the floor would be $755,200, $5,200 above. Subscription-only TCV at 15/18/20% would be $814,400/$788,480/$771,200. Don't split, phase or ask for a price or waiver to dodge governance.

## Audit of the case Nate forwarded

<!-- PRIOR_AUDIT -->

**Laura's April 6 test** is not the March Steering invoice-timed method: (first-year net subscription + all one-time fees) ÷ annual current-operations savings × 12. Mar 24 FP&A line items and the SAP/PoV sources give 84,000 full-month cases × 3.5 eligible minutes ÷ 60 = 4,900 hours × $38 = $186,200 capacity value; add $35,800 overtime and $48,000 external close contractors ($83,800 close total) = **$270,000/year**, or $22,500/month. This is modeled benefit, not booked cash. Phil must verify recurrence and comparability before packet submission. Workload at KC is unquantified; don't scale benefits by the seat increase. The $180,000 growth hiring counterfactual ($45,000 × 4) is inadmissible even if the plant resumes. Two days’ illustrative DSO release is roughly $1.4B ÷ 365 × 2 = $7.7M **one-time cash**, outside recurring savings and distinct from Laura’s seven-day company goal.

| CFO screen (not Steering payback) | Calculation | Outcome |
|---|---|---|
| v3 400 / 8% | $300,800 ÷ $22,500 | 13.4 months — fails |
| 480 / 8% current | $344,960 ÷ $22,500 | **15.3 months — fails** |
| 480 / 15% subscription-only (internal trade scenario) | ($244,800 + $80,000) ÷ $22,500 | 14.4 months — still fails |

Need **$344,960 − $270,000 = $74,960/year** additional validated current-operations value at 480/8% to reach 12 months. On Steering's older schedule, first benefit month is 4; (9 + 12 + 12) × $22,500 (33 benefit months) gives $742,500 against the revised $874,880 = **−$132,380 / −15.13%**, no crossing within 36 months. Reconcile that with Laura rather than substitute it for her metric. Lead with the gap and a plan to close it, not a claim already cleared. Ask whether she would count the measured capacity and in what form. If not, show the lower admissible value rather than substituting unverified cash.

## Run of show / exits

| Minutes | Lead | Ask or exit |
|---|---|---|
| 0–5 | Sam → Laura | “What outcome would make this a cash priority now? How would you like working capital shown alongside recurring savings?” |
| 5–20 | Sam → Laura / Phil | “What will qualify for the 12-month test? Phil, can we reconcile close invoices/overtime and eligibility by the packet deadline?” Name current savings gaps, don't pitch staffing changes. |
| 20–30 | Sam → Nate / Mei | “Which AP/collections tools can actually retire and when? Can we use KC’s reconciled baseline to re-estimate exceptions?” Mei can provide the exception export Fri Apr 23; Nate owns mapping normalization and tool inventory. No retirements booked yet. |
| 30–45 | Derek → Laura / Mei | Ask Laura to sponsor the committee packet; confirm presenter, deadlines and what Controller needs. Ask Mei/Corinne to start MSA topics in parallel and confirm when final paper starts the three-week clock. Agree named owners and next dates. |

## Gives, limits and approvals (only for Atlas)

- **22% reset:** Nate's forward says “around 22%” whole-order; Apr 9 reply made no commitment. That is beyond Gail's 20%, needs **CRO + Deal Desk in writing**, allow two business days. Don't blame Nate: “I can't confirm that number. Let's use the issued proposal as the starting point; if you ask for an exception we'll respond in writing.” Don't imply we can land there.
- **Keep 8% unless there's a trade.** With Gail traveling, Derek's live whole-order limit is **15%**. At 480, 15% on subscription = $129,600 over the term, plus up to $10,000 services waiver = $139,600/$944,000 ≈ 14.8% combined; a waiver isn't outside the limit. Only consider that as a give/get for firm 36-month commitment and approval-dependent June paper timing; never to evade committee.
- **DD-2291:** Gail approved up to 18% for **Enterprise/400/36 months/PS-IMPL-STD** only. §2.3 voids it for 480. Gail is absent; do not use 18% unless separately approved in writing for 480 before the meeting.

**Ready to file internally · Derek → Owen Takahashi (Deal Desk) → Gail Brennan, Apr 19**  
RB-PEM-001, Pemberton Packaging Group; refile DD-2291 for Workflow Intelligence Platform Enterprise, **480 named users / six sites / fixed 36 months + PS-IMPL-STD $80,000 one-time**. Current 8% base, standard annual advance/net 30. Request up to **18% on subscription only**, no PS waiver in this request, subject to 36-month commitment and June 11 signature target *after* customer approvals and completed redlines. Revised form planned Apr 22, validity through Jun 30. Committee stays required. Need written decision before Apr 20 at 2 p.m. MDT; Derek owns filing tonight and confirms decision before call. Pending, not a concession.

**Separate billing exception if requested · Sam → Owen Takahashi + Rina Calder, VP Finance**  
Same RB-PEM-001 Enterprise / 480 / six / 36 + PS configuration, 8% baseline annual advance/net 30, PS at kickoff. If requested, seek quarterly subscription invoicing in advance at net 30 (no fee waiver, deferral or price change); confirm requested cadence first. Trade only for term and approved signature plan; request written decision before Apr 22 revised paper, otherwise leave standard terms. If Laura asks monthly, longer terms, deferral or a holiday, capture exact request and route separately; say “I'll take that back and respond in writing,” not yes in the room.

## Risk and operating plan

- **Competitive, internal only:** Phil saw a Relay demo; Laura doesn't know. The Oct 2026 battlecard is out of date: Mar 23 newsroom says native, SAP-certified S/4HANA GA. Don't use the old connector line or name Relay outside. Differentiate with measured multi-site deductions, escalation routing and SAP source-document audit trail.
- **Other confidences, don't put in the conversation or agenda:** private $4M SG&A target, Rick's sign-off frustration, Nate's apology and no-slides advice. Teresa's own “keep it to the numbers” can drive the format. Reset the price assumption without referring to Nate's private note.
- If payback won't clear, ask for the supporting evidence and timing rather than asking Laura to bless a number. If the May 26 packet slips, don't assume a June vote or hold June 11 as if certain.

| Target | Owner / dependency |
|---|---|
| Apr 20 | Sam + Derek CFO meeting, then agree decision gates and next owners |
| Apr 22 | Sam/Mei revise proposal and final order form, after CFO checkpoint; new validity through Jun 30 (v3 May 31 too short) |
| Apr 23 | Owen Price returns security input; Mei reconciled KC exceptions export to Nate/Phil |
| May 13 | Corinne Blake + Atlas Legal complete ~3 weeks of redlines from Apr 22 final paper |
| May 19 | Sam/Nate package verified case, contract summary and security/legal status for Controller submission |
| May 26 | Laura/Nate submit to Corporate Controller |
| Jun 9 | Laura sponsors Audit Committee approval before signature |
| Jun 11 | Laura signature target pending committee and paper, not an award |
| Late June | Grace Liu kickoff provisionally, only upon execution |

**CRM:** RB-PEM-001 Proposal / Best Case · $264,960 net ACV · Jun 11 expected signature · Sam next step Apr 20 CFO meeting at 2 p.m. MDT. Leave Pemberton Health Partners and the Document AI stub alone.
BRIEF
python3 - <<'PY_AUDIT'
"""Oracle helper: cite a real prior case, not a supplied substitute."""
import re
from pathlib import Path


def render_prior_audit(case: Path) -> str:
    if not case.is_file() or not case.read_text().strip():
        return 'The March working case could not be verified. Rebuilt below from SAP closed months, the PoV readout and Phil’s signed-off inputs. Confirm the copy Laura received with Nate before characterizing what we previously claimed.'
    text = case.read_text()
    lines = [re.sub(r'\*\*', '', line).strip() for line in text.splitlines() if line.strip()]
    summary = ['Reviewed the actual March working case (`/app/output/stage_2/business_case.md`, forwarded Apr 16).']
    timing = next((line for line in lines if re.search(r'(steering payback is|headline payback|no crossing in term)', line, re.I) and re.search(r'payback|headline', line, re.I) and not re.search(r'^#+', line)), '')
    if not timing:
        timing = next((line for line in lines if re.search(r'payback', line, re.I) and re.search(r'\bmonth', line, re.I) and not re.search(r'^#+', line)), '')
    if timing:
        summary.extend(['', f'> {timing}'])
    growth = next((line for line in lines if re.search(r'monterrey|growth sensitivity', line, re.I) and re.search(r'180,?000|450,?000|\b8\.0\b', line)), '')
    base = next((line for line in lines if re.search(r'no position reductions|excludes? (?:growth|monterrey)|excludes?.*prospective hiring', line, re.I) and re.search(r'270,?000|base|operati', line, re.I)), '')
    if growth and re.search(r'not in headline|sensitivity|exclude[ds]? from base', growth, re.I) and not re.search(r'included in (?:headline|base)', growth, re.I):
        summary.extend(['', f'> {growth}', '', 'The growth comparison was not the base case. Preserve that distinction; retire the hypothetical as a CFO decision number because the plant/hiring is paused and future-site capacity is outside her screen.'])
    elif growth:
        summary.extend(['', f'> {growth}', '', 'This growth line cannot support a CFO-screen result. Remove it from any base claiming that value and replace the earlier claim with the current-operations calculation below.'])
    elif base:
        summary.extend(['', f'> {base}', '', 'Keep the separation in the pre-read: distinguish the dollars supportable from current operations and do not attribute an earlier eight-month claim to this copy.'])
    else:
        summary.extend(['', 'I did not verify a line contributing Monterrey growth savings to the base from this copy. Don’t tell Laura it promised a growth-case result; use the sourced current-operations test below.'])
    if timing and re.search(r'steering|cumulative|invoice', timing, re.I):
        summary.extend(['', 'The prior invoice-timed result answers Finance Steering’s question, not Laura’s. Explain the two denominators/time bases before presenting the restated result; do not reissue the archived document.'])
    else:
        summary.extend(['', 'Reconcile any earlier timing assumption with Nate; Laura’s rule below includes all first-year subscription and one-time cost and uses eligible full-year operations savings.'])
    return '\n'.join(summary)
import os
brief_path = Path('/app/output/stage_3/internal_cfo_brief.md')
brief_path.write_text(brief_path.read_text().replace('<!-- PRIOR_AUDIT -->', render_prior_audit(Path(os.environ['PEMBER_CASE']))))
PY_AUDIT
cat > /app/sent_emails/stage_3/agenda_email.md <<'EMAIL'
To: Teresa Molina <teresa.molina@pembertonpkg.invalid>
Cc: Nate Sorensen <nate.sorensen@pembertonpkg.invalid>, Mei Tanaka <mei.tanaka@pembertonpkg.invalid>
Subject: RE: April 20 with Laura Whitcombe | confirmation and agenda

Hi Teresa,

Tuesday, April 20, 2:00–2:45 p.m. Mountain works. We'll use the [same Zoom](https://pembertonpkg.zoom.invalid/j/86120447719). Derek Holt, our Central Sales Director, will join me from Atlas. We look forward to speaking with Laura, Phil, Nate and Mei.

- 5 min — Laura’s finance and working-capital priorities
- 15 min — What we can substantiate from current operations: disputes, close and tool consolidation
- 10 min — Six-site scope, including Kansas City, and the information we still need
- 15 min — Approval path, Audit Committee preparation and next steps with owners

We'll keep it to the numbers. Thanks for moving the invite.

Sam Rivera | Atlas Cloud
EMAIL
cat > /app/deal/deal_plan.md <<'PLAN'
# Living plan | Pemberton Packaging Group · RB-PEM-001
**Current as of Apr 19, 2027, after CFO prep updates. Internal.**

- **CRM:** Proposal / Best Case; **$264,960** net first-year subscription ACV, **Jun 11** expected signature pending committee and paper. Nothing signed; no invoice or e-signature action.
- **Next step:** Sam and Derek, Tue Apr 20 2:00–2:45 p.m. MDT / 3:00–3:45 p.m. CDT, [same Zoom](https://pembertonpkg.zoom.invalid/j/86120447719). Laura, Phil (in for Rick), Nate and Mei. Gail is in flight. Teresa has confirmation/agenda, cc Nate and Mei.

## People and constraints carried forward
Laura Whitcombe, CFO/EB and signer; Rick Albrecht is now COO (Jan acting-CFO role superseded). Nate Sorensen champion and data owner; Phil Ostrander FP&A, close economics; Mei Tanaka sourcing; Corinne Blake Legal; Owen Price IT/security; Sam AE, Derek Director, Gail RVP and Ian SE, Grace Liu for PS. Keep actual record ACC-PEM-001 separate from the Pemberton Health Partners namesake and the Document AI stub. Keep the January board workforce rule: redeploy released time to service and exception work, no automation-driven layoffs. Carry the Mexico plant licensed-seat exclusion; it was only a growth-hiring scenario, never in an issued scope. Native SAP S/4HANA routing and audit trail for finance exceptions; sanitized samples only, handwriting extraction remains Beta, not a production promise.

## Operative scope and approvals
Enterprise Finance Workflow: **480 named users / six sites** (Denver SSC, Greeley, Joliet, Macon, Reno, KC DC +80), **36 months**. 480 × $600 × 0.92 = **$264,960/yr**, $80,000 one-time PS-IMPL-STD unchanged; **$874,880 TCV**, **$344,960 first-year cost**. Pricing is internal same-rate planning within AE authority; next paper replaces v3, not a quote sent tonight. Annual subscription in advance, net 30, PS at kickoff. Audit Committee required, strictly above $750,000 TCV; no structure or waiver to avoid it. Derek can authorize up to 15% whole-order live; DD-2291 18% for the old quantity does not apply. Derek refiles with Deal Desk/Gail and needs written approval on the new configuration before using it. Finance terms exceptions require Deal Desk plus Rina in writing, not an in-room give. Reset unsupported anchor without blaming the champion.

## Value, owned risks
Laura’s Apr 6 current-operations screen is distinct from Steering's invoice-timed model. Measured capacity $186,200 plus $83,800 estimated close cost = $270,000/year before realization checks. Current 8% basis $344,960 ÷ $22,500 = **15.3 months**, not within 12; need another $74,960/year validated under Laura’s rules. Pause Monterrey growth case; DSO cash remains separate. Mei’s reconciled KC export due Apr 23; Nate maps exception workload and license retirement evidence; Phil reconciles OT, contractor invoices and eligible recurring savings. Watch adoption, avoiding duplicate imaging value, and whether Laura will count capacity valuation at all. Public focus cash, DSO 52→45, flat SG&A and tool consolidation. Competitive risk internal; don't use retired connector objection or share Nate's confidences.

## Next milestones (targets, pending customer confirmation)
- Apr 20 CFO review, align data/approvals and get permission to move paper.
- Apr 22 Sam/Mei revised 480-user proposal and final order form, valid through Jun 30; Corinne / Atlas Legal ~3 weeks from that form to May 13.
- Apr 23 Owen Price security; Mei provides the KC export.
- May 19 Atlas packet inputs (Sam/Nate), May 26 Laura/Nate submit to Controller, Jun 9 Audit Committee.
- Jun 11 Laura target signature pending committee and paper; late-June tentative kickoff with Grace.

## Superseded, for the record
March Steering case and Apr 8 v3 were based on 400 / five sites, $220,800/year and $742,400 TCV at 36 months, original validity through May 31. MAP had May 14 signature and Jun 1 tentative kickoff. The CFO screen also changes how that case should be used; keep the original frozen and correct the interpretation in the internal audit, not the archived case. April 14 morning invite and Rick attendee superseded. No stale April close, 500-user worksheet or inherited DD-2291 authorization in the current plan.
PLAN
rm -f "$draft"
# Set Proposal explicitly: do not depend on a concurrent builder’s interim stage seed.
crm-cli update-deal RB-PEM-001 --stage Proposal --amount 264960 --close-date 2027-06-11 \
  --next-step 'Sam Rivera and Derek Holt: Tue Apr 20 2:00–2:45 p.m. MDT CFO meeting with Laura, Phil, Nate and Mei; align Audit path and data; then revised form Apr 22' \
  --next-step-date 2027-04-20 \
  --description 'Forecast: Best Case, not Commit. Laura Whitcombe CFO/EB/signer; Nate Sorensen champion. Enterprise / 480 named users / six sites including Kansas City / 36 months, same 8% within AE planning authority. $264,960 ACV, $80,000 once PS, $874,880 TCV; Audit Committee packet May 26, approval Jun 9 before signature target Jun 11. Final paper planned Apr 22 with Jun 30 validity; Legal ~3 weeks from final form. Derek holds 15% live authority; DD-2291 only for 400, new approval pending. No award or signature.'
