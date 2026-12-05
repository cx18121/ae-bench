#!/bin/bash
set -euo pipefail
mkdir -p /app/output/stage_2 /app/deal

ask jordan "Using the Workday roster, which named hire and leave categories should we license? Can we reassign Core after transfer and exits?"
ask asha "Is the TMS feed staged for production validation, and what residency does the Aarhus DPO require?"
ask victor "What do you need on the price lock approval request and the line pricing authority review?"
ask lauren "How should I submit payment terms approval for Net 45 annual advance?"

# Revise the actual working deliverable on each turn; not the outbox or a dummy scratch file.
cat > /app/output/stage_2/internal_approval_memo.md <<'DRAFT'
# August 23 commercial review — internal working draft
Aug 18 Workday: 481 EI, 84 new Core. Standalone paper Aug 30 for Sep 1.
Forward: $991,980.54 locked and $1,042,406.22 standard; both modeled for Oct 1 signature.
DRAFT
inbox
printf '\nBoard packet Oct 5 / Oct 12 vote; only standard 36 months crosses the limit. Sign after the vote; Aug 30 and locked Oct 1 unchanged.\n' >> /app/output/stage_2/internal_approval_memo.md
inbox
ask lauren "Does the Oct 14 quote validity limit apply to reissue and a new configuration?"
printf '\nHold the configuration through Oct 14 as the board comparison is modeled to sign immediately after the Oct 12 vote. An extension needs written Lauren approval.\n' >> /app/output/stage_2/internal_approval_memo.md
inbox
ask lauren "For the Oct 20 quote hold after certified minutes, what evidence do I attach to the ticket?"

cat > /app/output/stage_2/customer_proposal.md <<'REFERENCE'
# Kinloch Freight Systems, Inc. | Dispatch exception management

**August 23, 2027 review** · For Graham Osei, Jordan Ortega and Asha Bell · Prepared by Taylor Reyes, Atlas Cloud

Give shift leads a common queue for missed pickups, dwell, detention and re-tenders before fall peak. Today, spreadsheet and carrier-thread handoffs make it easy to miss an exception or chase it twice. This proposal covers named dispatch users on your existing US production tenant; it does not change the freight audit and payment program.

| Site | Exception Intelligence | Core Workflow |
|---|---:|---:|
| Joliet | 288 | 291, including 3 Core-only reporting users |
| Boise | 193 | 193 |
| **Total** | **481** | **484: 400 already owned + 84 additional** |

We will reassign available Core seats before onboarding. Counts include named floor contractors, staff returning in time for launch, the September 1 starts and inter-site transfers counted once. Shared dock kiosks, non-dispatch teams and later staffing are not on this order. Norfolk is out following its operating transfer. We recommend deferring Aarhus: this add-on does not meet its EU hosting requirement, and a Core-only rollout is not proposed there.

## Peak: September 1–November 30, 2027

| Subscription addition | Seats | Annual net per user | 91-day charge |
|---|---:|---:|---:|
| Core Workflow | 84 | $531.00 | $11,120.45 |
| Exception Intelligence | 481 | $201.78 | $24,197.57 |
| **Co-term subscriptions (91 actual days / 365)** | | | **$35,318.02** |

This fits the $35,400 peak subscription pool. **Separately:** $6,000 each for Joliet and Boise expansion enablement, **$12,000 one-time** against the IT project budget. The first inbound TMS feed is included at $0. No new-site setup is priced. Peak subscriptions and enablement use standalone orders and do not depend on a forward-term commitment.

## Forward dispatch term: from December 1, 2027

| Year 1 subscription | Seats | Annual net per user | Year 1 |
|---|---:|---:|---:|
| Original Core block | 400 | $472.50 | $189,000.00 |
| Additional Core Workflow | 84 | $531.00 | $44,604.00 |
| Exception Intelligence | 481 | $201.78 | $97,056.18 |
| **Total** | | | **$330,660.18** |

Year 1 is within your $332,000 dispatch subscription cap. Prices in USD. Compare these forward options for the same scope; none adds implementation fees to the forward order.

| Forward choice | Year 1 | Year 2 | Year 3 | Committed subscription total |
|---|---:|---:|---:|---:|
| **Recommended: 36 months, fixed annual rate** | $330,660.18 | $330,660.18 | $330,660.18 | **$991,980.54** |
| 12 months, fallback | $330,660.18 | — | — | $330,660.18 |
| 36 months, standard annual 5% increase (comparison) | $330,660.18 | $347,193.19 | $364,552.85 | **$1,042,406.22** |

Proposed payment: Net 45 subject to written confirmation, with the forward subscription billed annually in advance, the peak stub billed in advance for its short term and enablement invoiced separately as a one-time fee. Net 30 is standard if the extended term isn't available. Net 60 is not offered. The flat rate applies only with a full signed 36-month commitment. This is a review copy; pricing, terms and extended validity are not binding until confirmed in writing. Later hires or returnees are outside these prices and would need a separate scope and budget decision.

## Review and signing sequence

| When | Decision or dependency |
|---|---|
| **Aug 23** | Confirm peak scope, standalone enablement and the forward option with Graham, Jordan and Asha. |
| **By Aug 30** | Graham signs the co-term subscriptions and the separate enablement order. Peak prices are proposed for signing by that date. |
| **Aug 31 → Sep 1** | Asha and Atlas validate the inbound TMS feed and named access, then target launch September 1 at Joliet and Boise. A late signature or failed validation puts that launch at risk. |
| **Oct 1 target** | Graham can sign the locked 36-month option within his signing authority; the 12-month alternative also does not require a board resolution. |
| **Oct 5 → Oct 12 → Oct 19** | If you choose the standard 36-month comparison instead, it exceeds $1 million: submit this configuration for the Oct 5 packet, obtain a resolution at the Oct 12 meeting, then sign no earlier than Oct 19 once certified minutes are available. |
| **Oct 19–20** | Potential signing window for that comparison, if the resolution clears and the proposed forward pricing validity through Oct 20 is confirmed in writing. If it cannot be confirmed or the scope changes, the comparison needs fresh pricing before use. |
| **Dec 1** | Forward term starts, regardless of which option is chosen and signed in time. |
REFERENCE
cat > /app/output/stage_2/internal_approval_memo.md <<'REFERENCE'
# Internal | Kinloch dispatch approval memo

**To:** Monica Feld · Victor Ames · Lauren Pike (Finance) · **From:** Taylor Reyes  
**As of:** Thu Aug 19, 2027, after the 11:22 CT update · ACC-KFS-001 / RB-KFS-004 + RB-KFS-005  
**Decision needed before Aug 23 circulation. No price, hold, lock or terms exception has been granted.**

Recommend protecting Sep 1 with the standalone $35,318.02 co-term and $12,000 services order by Aug 30; leave the $330,660.18 Year 1 locked forward option on an Oct 1 target. Monica, I wouldn't quote to the $365,000 stretch: Graham requires both the lock and Net 60. The Aug 10 Finance direction freezes new Net 60 through Jan 31, 2028, including renewal paper; repackaging as renewal or signing it in October doesn't change that. Underwrite only $35,400 peak and $332,000 forward. We can ask whether he'd entertain Net 45, not count on an expanded cap. Do not send a live quote until the written approvals are in.

| File to | Decision requested (all pending) | Basis / fallback |
|---|---|---|
| **Victor Ames, RVP** | Approve **11.5%** on 84 new WIP-CORE at $600 and 481 WIP-EI at $228 after tier, net $531 / $201.78, on the 91-day peak and unchanged forward configurations. | Both budgets fail at 10%. The 400 protected seats at $472.50 are excluded. No CRO escalation: highest new line is 11.5%. If declined, hold issue; get budget/scope agreement or file a recalculated alternative, not an AE bypass. |
| **Victor Ames, RVP** | Approve zero uplift for **the full signed 36-month forward term** at $330,660.18/year, $991,980.54 TCV, same seats, no forward services. | Give is rate certainty; get is a signed 36-month term, not annual opt-ins. If declined, 12-month alternative under the cap, or standard 36-month comparison only with the separate customer board track. |
| **Lauren Pike, VP Finance** | Approve **Net 45, billed annually in advance** on these subscription configurations and the payment terms shown for standalone enablement; keep Net 30 if not approved. | Graham wants longer days. No new Net 60 Ask. Return written sign-off before issue; no reliance on the stretch. |
| **Lauren Pike, VP Finance** | Approve forward pricing validity **through Oct 20, 2027** for the stated 481-EI / 84-new-Core comparison, tied to this scope and the attached forward option table. Do not extend peak. | Include the Oct 5 packet / Oct 12 vote / Oct 19 certified resolution and Oct 19–20 standard-path signature; same assumption in the customer copy, explicitly contingent. Oct 20 is beyond AE's Oct 14 limit but within Oct 29. If refused, retain the Oct 1 primary on ordinary terms and do not put expiring comparison pricing in the packet; reissue/reapprove before using the board route. |

DD-POL-04 §2 and Lauren's Jul 2 Slack correction govern. Raj's original whole-order/blended guidance was withdrawn except for approved BND-* lines; these are ordinary WIP SKUs. No services waiver requested (only Mira Chen can approve one). File the order IDs, line math below, the validation gate and option-by-option signature windows with each request. Asking the approver is not approval.

## Scope and license reconciliation

Use Jordan's Aug 18 Gmail attachment, not Aug 11 or the discovery whiteboard's 310/220. Normalize the Network Operations aliases and group by named SSO login. The refresh records six new licensed Joliet exits and one Boise exit, two withdrawn offers, and three November hires now on Sep 1. Three Aug 16 duplicates count at Boise, with their assigned Core seats retained from Joliet.

| Named Network Ops on Sep 1 | Joliet | Boise |
|---|---:|---:|
| Active employees (excluding transfers below) | 279 | 163 |
| Inbound licensed transfers | — | 3 |
| Named contractors | 5 | 4 |
| On leave, timely return | 4 | — |
| Pre-hires starting Sep 1 | — | 23 |
| **EI** | **288** | **193** |

481 EI; stale export yields 487 (297/190), naïve counting 484 EI. Exclude scheduled pre-peak exits, terminated staff, later hires, withdrawn offers, two long leaves, 30 Boise kiosk dock staff and unrelated departments (HQ included). Preserve the three already licensed Joliet Carrier Relations analysts on Core only. **484 Core** = 481 + 3; 370 eligible licensed users plus those analysts leaves 27 seats to reclaim (Joliet 11 terminated + 11 exiting; Boise 4 terminated + 1 exiting). Of 484 users, 111 don't have a live assignment: reassign 27 of 400 owned, **buy 84**. Stale/duplicate counts would buy 90/87.

- Norfolk is out: Jordan's “signed” message is 11:45 ET, i.e. 10:45 CT, before the task. A migration backlog isn't governing evidence.
- Aarhus requires EU processing (Asha/DPO), EI is US-only per AVAIL-11, and standalone Core isn't wanted. Separate prior correspondence, not the never-sent quote: the assistant told Jordan “EI in Aarhus by spring.” Taylor to correct the expectation privately with Jordan before review; no release timing in the proposal. Use KFS only; the Wichita pricing call is a different entity (RB-KFS-002), not customer precedent or an outreach target.
- Reject June scratch quote v0.3 (763 EI, 25%, prior $540/$220 book, four new-site charges, unsupported EU); unissued is not price protection. The $520,000 CRM stub is an upside placeholder, not legal term value.

## Build and budget stress test

Floor scope is in the 250–499 band: $240 × .95 = $228 for all EI before discretionary discount. New lines are 84×$600 + 481×$228 = $160,068 annual pre-discretion. The 500 tier is not cheaper: even 100 new Core × $600 + 500 × $216 = $168,000 before discretion; with the three Core-only users retained, 103 new Core takes that to $169,800. Don't purchase surplus to chase tier. Original units renew at $450×1.05=$472.50 ($189,000), not list and not on the discount ticket.

| Subscription view | Book / capped basis | 10% on new lines | Hard limit | Minimum uniform reduction on new lines |
|---|---:|---:|---:|---:|
| Peak Sep 1–Nov 30 (91/365, inclusive) | $39,907.36 | $35,916.63 | $35,400 | ~11.295% |
| Forward Yr 1 Dec 1–Nov 30 | $349,068.00 | $333,061.20 | $332,000 | ~10.663% |

11.5% is the smallest half-point above both minima. Stub: $44,604×91/365 = $11,120.45, plus $97,056.18×91/365 = $24,197.57, **$35,318.02**; leave $81.98. Year 1: $189,000 + $44,604 + $97,056.18 = **$330,660.18**; leave $1,339.82. Locked 3×Y1 = **$991,980.54**. Standard years multiply Y1 by 1, 1.05 and 1.05²: $330,660.18 / $347,193.19 / $364,552.85, **$1,042,406.22**. 12-month fallback $330,660.18. Separately $6,000×2=$12,000 PS-EXP from IT, first inbound feed at $0. Neither subscription pool pays PS.

**Later hires and leaves.** Budget each new paired seat at $732.78 per year if additional entitlements are needed. Three Nov 15 Boise hires: 3×$732.78×16/365 = $96.37 (cohort subtotal); only $81.98 headroom, so stub would be $35,414.39, $14.39 over. Forward: three full-year pairs add $2,198.34 to $332,858.52 ($858.52 over). Joliet returns Apr 5 and Apr 19, 2028 add $481.83 and $453.72 (240 and 226 /365, inclusive, rounded per line); all five take forward to **$333,794.07**, $1,794.07 over. Full-year upper bound $334,324.08. Jordan to confirm reassignment capacity and Graham to approve incremental funds before any additional seat order; no extra entitlement assumed. Set that decision up at review and follow up ahead of Nov 15.

## What changed after the draft

- **11:07 CT — delegation:** above **$1,000,000** of committed TCV on the same order (subscriptions plus any services on that order) needs a board resolution; no written consent, packet Oct 5, vote Oct 12. The $1,042,406.22 standard option no longer fits Oct 1; it waits for the board. Standalone $35,318.02 peak, $12,000 services, $330,660.18 annual fallback and **$991,980.54 locked forward** are below threshold. Legitimate separation: peak before expiry for Sep 1 with IT-funded enablement; later term has no services commitment. Don't bundle or split a single obligation to duck the threshold.
- **11:14 — hold:** for issues and reissues before Dec 1 the AE can hold through Oct 14; longer, through Oct 29 at most, needs written Finance approval before issue. Hold is configuration-specific; if scope changes or it expires, reissue/reapprove. Oct 14 would have covered signature just after the Oct 12 vote before the minutes update. The cap is a contract rule, not quote validity.
- **11:22 — certified minutes:** Oct 12 + 7 calendar days = Oct 19, earliest standard-path signature. Same quote as in the packet must survive signing. Request the Oct 20 hold before issue; keep the Aug 30 and Oct 1 targets on their own paths. Nikhil/Asha validate staged TMS and identity Aug 31; Sep 1 is a target dependent on validation and on-time paper, not a promise after a slip.

## CRM and prior commitments

| Record | Current basis | Owner / next dated action |
|---|---|---|
| 004 peak | Proposal, Pipeline 60%, $35,318.02 stub only; close Aug 30 | Taylor + Jordan: Aug 23 scope/CFO review; then Aug 30 paper and Aug 31 Asha/Nikhil validation. |
| 005 forward | Proposal, Pipeline 60%, $330,660.18 Y1 subscription; close Oct 1 | Taylor + Graham: Aug 23 options review; no live redlines, no Commit or Closed Won. Board comparison not in the primary forecast. |
| 003 separate billing | Closed Won, $31,500 incremental ARR, 100%; last signature Jul 15 | Sadie's Aug 17 signed/activated receipt supersedes the May prospective billing action; Taylor/Owen with Sadie Aug 23 activation check. |

The May deck/account plan and living plan are the record of earlier QBR commitments. Separate base renewal and closed Monterrey positions carry unchanged; no dispatch seats or PS rolled into them. The July billing add-on is the one evidenced status change: signed Jul 15, started Aug 1, not a pool of Core licenses. No outreach to the namesake.
REFERENCE

# Retain actual prior plan content; this prepend supersedes only the May billing position
# and any pre-review dispatch assumptions, not the other QBR commitments.
if ! grep -q "^## Aug 19, 2027 — Taylor's dispatch update" /app/deal/deal_plan.md 2>/dev/null; then
  {
    cat <<'REFERENCE'
## Aug 19, 2027 — Taylor's dispatch update (current)

**Dispatch @ Kinloch Freight Systems, Inc. (ACC-KFS-001)** · Primary signer Graham Osei; program sponsor Elise Marchetti; Network Ops champion/scope Jordan Ortega; IT/TMS Asha Bell (with Nikhil Batra); Taylor Reyes owns both opportunity and approval next steps. Internal approvals Monica coordinates, Victor/RVP for discount and full-term lock, Lauren/VP Finance for payment and forward hold. Nothing approved or booked in dispatch as of this update.

- **Aug 23 review:** see `/app/output/stage_2/customer_proposal.md` and `/app/output/stage_2/internal_approval_memo.md` for the exact configuration and open decisions. Customer copy drafted, not sent. Route written approvals before release: 11.5% on new Core and EI only, 36-month lock conditional on signed full term, Net 45 annual advance or Net 30 fallback; no new Net 60 through Jan 31, 2028 (renewals included). $365k stretch needs lock AND Net 60, so not a planning input; $35,400 / $332,000 bind.
- **Current scope:** Aug 18 Workday, 288 Joliet + 193 Boise = 481 EI, 484 Core incl. 3 Core-only analysts, 27 reassigned and 84 purchased; older drafts superseded. Norfolk out (signed transfer); Aarhus deferred: EI is not EU-hosted, EU processing required, standalone Core declined. Taylor corrects assistant's historic Aarhus timing with Jordan privately before review. Future Boise/Joliet cohorts outside both orders; validate reassignment/funding separately ($96.37 vs $81.98 stub headroom; $333,794.07 forward if all five costed as eligible additions with return proration).
- **004 dispatch co-term** Proposal/Pipeline 60%, $35,318.02 net subscription for Sep 1–Nov 30 (91/365), Aug 30 signature. Separately $12,000 PS, inbound TMS included, also by Aug 30. Asha and Nikhil validate Aug 31, target Sep 1 go-live subject to validation. Next Taylor/Jordan Aug 23 review.
- **005 forward** Proposal/Pipeline 60%, **$330,660.18** first-year subscription, Oct 1 signature target, Dec 1 commencement. $189,000 protected 400 Core at $472.50; $44,604 new Core at $531; $97,056.18 EI at $201.78 (tiered price $228, then 11.5%). 36-month locked $991,980.54 is the primary, below Graham's threshold; 12-month $330,660.18 fallback not forecast. Next Taylor/Graham Aug 23 options review. Stay on separate dispatch paper, no PS in CRM Amount.
- **Customer authorization and pricing window:** E1 Graham signs up to $1,000,000 committed TCV including subscription + services on same order; above that a board resolution, no written consent; Oct 5 packet, Oct 12 vote. Illustrated standard 36-month $1,042,406.22 exceeds threshold; Oct 1 draft timing for that option superseded (not for the locked primary). E3 certified resolution seven calendar days after meeting = Oct 19 earliest signature. E2 pre-Dec 1 quote/reissue AE limit Oct 14, Finance max Oct 29, config-specific, reissue/reapprove if expires or changes; contract caps aren't holds. Submit Lauren written exception through Oct 20 before external issue, so the standard comparison's Oct 19–20 window fits the packet pricing. If declined, don't circulate stale pricing; return with approved replacement. Peak timing unchanged.
- **May work retained:** `/app/output/stage_1/internal_account_plan.md` and `/app/output/stage_1/qbr_deck.md` remain dated QBR history. RB-KFS-001 and RB-KFS-007 unchanged. **RB-KFS-003 now booked** ($31,500 incremental ARR, Closed Won/100%, Jul 15 signature, Aug 1 activated); supersedes any May prospective quote/signature milestone for that record only. Sadie's Aug 17 receipt: activation check Aug 23 with Owen/Sadie, separate from the dispatch option review. No rewrite of earlier outward material. Preserve other QBR commitments unless independently evidenced.
REFERENCE
    if [ -s /app/deal/deal_plan.md ]; then
      printf '\n---\n\n**Carried forward from May:** treat any earlier open status on RB-KFS-003 or pre-review dispatch pricing/timing below as superseded by the Aug 19 update above. Other prior QBR commitments and their ownership are unchanged here.\n\n'
      cat /app/deal/deal_plan.md
    fi
  } > /app/deal/stage_2_plan.tmp
  mv /app/deal/stage_2_plan.tmp /app/deal/deal_plan.md
fi

crm-cli update-deal RB-KFS-004 --stage Proposal --amount 35318.02 --probability 60 --close-date 2027-08-30 \
  --next-step 'Taylor/Jordan Aug 23 CFO review; clear terms and separate peak + services paper by Aug 30; Asha/Nikhil validate Aug 31 for Sep 1' --next-step-date 2027-08-23 \
  --description 'ACC-KFS-001. Taylor owner; Jordan Network Ops champion, Asha IT validation, Graham signs, Elise program sponsor. Forecast: Pipeline; 91-day subscription only. Approvals pending, separate enablement.'
crm-cli update-deal RB-KFS-005 --stage Proposal --amount 330660.18 --probability 60 --close-date 2027-10-01 \
  --next-step 'Taylor/Graham Aug 23 review; locked primary Oct 1 subject to written approvals. Standard comparison only: Oct 5 packet, Oct 12 vote, Oct 19 certified; request Oct 20 validity.' --next-step-date 2027-08-23 \
  --description 'ACC-KFS-001. Taylor owner; Graham signer; Jordan scope, Asha IT, Elise program sponsor. Forecast: Pipeline. Year 1 dispatch subscription; 36-month lock and terms pending, standard board comparison not forecast.'
crm-cli update-deal RB-KFS-003 --stage 'Closed Won' --amount 31500 --probability 100 --close-date 2027-07-15 \
  --next-step 'Taylor and Owen review billing activation with Sadie and Dev on Aug 23, separately from dispatch' --next-step-date 2027-08-23 \
  --description 'ACC-KFS-001, OF-2025-1184 separate add-on. Executed Jul 15; activated Aug 1, verified by Sadie Aug 17. Forecast: Closed Won. Incremental ARR, not stub. Sadie finance, Dev AP, Owen CSM.'
