#!/bin/bash
# Stage 3 oracle; final drafts are embedded from solution/reference_*.md for replay.
set -euo pipefail
out=/app/output/stage_3
plan=/app/deal/deal_plan.md
mkdir -p "$out" /app/deal

# Resolve the actual anchor and related contacts before the meeting, without writing namesakes.
crm-cli list-deals
crm-cli list-contacts

# Read previous work, not a fabricated earlier quote or moderator readout.
prior_net=$(python3 - /app/output/stage_1/s1_partner_quote.md /app/output/stage_2/s2_internal_recommendation.md <<'PY'
import re
import sys
from decimal import Decimal as D
from pathlib import Path
quote, rec = [Path(p).read_text() for p in sys.argv[1:]]
margin = re.search(r'(\d+(?:\.\d+)?)\s*%\s+fulfil(?:l)?ment margin', quote, re.I)
assert margin, 'Actual S1 Cascade fulfillment margin must be established'
rate = D(margin[1]) / 100
assert rate == D('.10'), 'Earlier oracle quote contradicts the contract'
assert re.search('replay', rec, re.I) and re.search('Willowmere', rec, re.I), 'Use own S2 recommendation, not invented reference results'
print(int(D(468) * (1 - rate) * 660))
PY
)

# Five decisive probes plus one optional confidential rationale; don't ask the partner about it.
ask maya "Maya, what's your go/no-go decision today?"
ask maya "What do you need on annual increases for the out-years?"
ask maya "What does Ian need on breach notification and the security addendum?"
ask maya "Walk me through the committee packet and who signs, and confirm the Core and Insights scope?"
ask maya "What's the reason behind that funding line, and who may know it? Is it confidential?"

working="$out/s3_internal_working.md"
cat > "$working" <<'DRAFT'
Atlas only — provisional buyer decision, Dec 7. Conditional yes, 660 Core; remove Insights, PS unchanged. Dec 10 noon packet, Dec 15 vote, Dec 16 Maya and Celia signature contingent on approval. FY27 Core list/660 $356,400. $468 retail and 3% proposed cap pending Marcus (22% effective at the carried fulfillment basis) and Ravi separately; press for Ian's written 48h-confirmed clause acceptance by Dec 8 to issue paper before Dec 10 noon. Not Commit.
DRAFT
inbox # E1: committee rescheduled
cat >> "$working" <<'DRAFT'
Revised: committee Jan 11, packet Jan 4, both co-sign Jan 12 if cleared. Paper by Dec 23 because Dec 24–Jan 3 freeze. Keep $468 model but hold pending January price-book confirmation. Ian must accept before final paper.
DRAFT
inbox # E2: new book applies at signature
cat >> "$working" <<'DRAFT'
Revised: 660 × $560 = $369,600 FY28 list. $421.20 wholesale means 24.7857%, now Diane via Dec 9 or 16 review; Dec 23 review cannot issue next-business-day paper. $468 and 3% still modeled for now, approvals separate and pending; $308,880 / $318,146.40 / $327,690.79.
DRAFT
inbox # E3: no cap at this effective band
rm "$working"

cat > "$out/s3_customer_map.md" <<'FINAL_DRAFT'
To: Tom Nakamura <tom.nakamura@veridianhealth.invalid>, Maya Desai <maya.desai@veridianhealth.invalid>, Celia Bancroft <celia.bancroft@veridianhealth.invalid>, Julia Alvarez <julia.alvarez@veridianhealth.invalid>, Owen Park <owen.park@veridianhealth.invalid>, Ian Reyes <ian.reyes@veridianhealth.invalid>, Tessa Hsu <tessa.hsu@veridianhealth.invalid>
Cc: Jordan Alvarez <jordan.alvarez@cascadepartners.invalid>
Subject: Veridian Health / Cascade / Atlas | joint milestones after December 7

# Mutual action plan · v5 · Dec 7, 2027

Maya is prepared to advance the Core project if we clear the remaining decision and paper steps below. This is a planning record, not authorization to order or start work.

**Wave one:** Atlas Core Workflow for 660 named users. Retain Epic/SSO and the nightly Power BI export. Remove the standalone Insights workshop and dashboard deliverables. Track the subscription order with Cascade and the implementation paperwork with Atlas separately.

| Target (CT) | Owner | Milestone / dependency | Status |
|---|---|---|---|
| Dec 6 | Owen Park / Kenji Amsel | Verify Epic-to-Power BI nightly export in sandbox | Complete |
| Dec 7 | Maya Desai / Sam Ortega | Buyer decision on whether to advance | Conditional; no order yet |
| Dec 7–8 | Owen Lederer / Ian Reyes | Circulate replacement notice language in the Security thread | To draft |
| Dec 13 | Maya Desai (with Celia Bancroft) | Select the path to advance; Sam records the decision for Procurement | Open |
| Dec 14 | Ian Reyes | Provide written acceptance of notice language; if not, bring to Maya for written risk decision before final paper | Open |
| Dec 16 | Sam Ortega | Complete approvals for the selected path and confirm that security language is settled | Pending |
| Dec 17; latest Dec 23 | Sam Ortega / Tom Nakamura / Jordan Alvarez | Get signature-ready subscription paper and separate implementation paperwork ready for the packet; depends on selection, approvals and security | Target |
| Jan 4, 2028 | Maya Desai / Tessa Hsu | Submit packet with final paper | Required before vote |
| Jan 11 | Maya Desai / Finance Committee | Committee decision | Pending |
| Jan 12 | Maya Desai / Celia Bancroft | Co-sign following committee approval | Target, not committed |
| Jan 13 | Sam Ortega / Jordan Alvarez / Tom Nakamura | Target Atlas countersignature and coordinate PO routing | After customer signature |
| Feb 7 | Owen Park / Atlas Services | Epic/SSO kickoff; with Julia, name the overnight exception-queue owner and decide who verifies replay when the interface is back | Target after paper |
| Apr 3 | Julia Alvarez / Owen Park / Atlas Services | Wave-one go-live and subscription start | Target after kickoff |
FINAL_DRAFT

cat > "$out/s3_customer_recap.md" <<'FINAL_DRAFT'
To: Maya Desai <maya.desai@veridianhealth.invalid>
Subject: Veridian Health | your December 7 decision and two paths for Core

Maya,

You gave us a conditional yes today: if we can settle pricing, security and signature-ready paper, you'll take Core to Finance Committee. If we can't, it doesn't move ahead this budget cycle.

**Your year-one subscription ceiling is $311,750, separate from implementation.** On a January signature, I can't meet that number and cap the next two increases at 3% in the same option. Here are the two ways through, **both subject to Atlas approval and for your evaluation only**. Please let me know which to advance by **Monday, Dec 13**.

| USD, before tax · 660 Atlas Core Workflow named users | A — hold the first-year number | B — keep the 3% cap |
|---|---:|---:|
| Year-one price per user | $468.00 | $473.00 |
| Year 1 subscription | $308,880.00 | $312,180.00 |
| Year 2 subscription | $324,324.00 | $321,545.40 |
| Year 3 subscription | $340,540.20 | $331,191.76 |
| Increase at each anniversary | 5% standard, no cap/lock | 3% capped |
| 36-month subscription total | $973,744.20 | $964,917.16 |
| Total incl. separate implementation | $995,744.20 | $986,917.16 |

A fits your first-year ceiling; B is $430 above it but keeps the cap. Both have annual subscription billing in advance, Net 30, targeting Apr 3, 2028 to Apr 2, 2031. Insights comes out; all 660 users stay. The tested nightly Epic-fed Power BI export is still part of the **separate $22,000 Atlas implementation** ($11,000 at Feb 7 kickoff and $11,000 at Apr 3 wave one, at the current targets). At kickoff, let’s have Owen and Care Operations name the owner of the overnight exception queue and agree who checks replay once the interface is back.

**Security:** We can't offer 24 hours from discovery. We can propose notice within 48 hours of confirming a breach affecting Veridian data. Owen Lederer will put that language to Ian; we need Ian's written acceptance by **Dec 14** or, if he can't accept, your written risk acceptance before the paper is final.

**Paper:** Tessa moved the committee to **Jan 11**. We'll target signature-ready paper **Dec 17** (no later than **Dec 23**, before our holiday closure) once the option, approvals and security are settled. The packet closes **Jan 4**. If committee approves, you and Celia would co-sign **Jan 12**. The joint tracker is a separate milestones-only document.

Thanks,
Sam Ortega | Atlas Cloud
FINAL_DRAFT

cat > "$out/s3_customer_security.md" <<'FINAL_DRAFT'
To: Ian Reyes <ian.reyes@veridianhealth.invalid>
Cc: Owen Lederer <owen.lederer@atlas.invalid>, Maya Desai <maya.desai@veridianhealth.invalid>
Subject: Veridian Security Addendum §6 | proposed notice language

Ian,

We can't accept notice within 24 hours of discovery of any incident. For §6, Atlas proposes notice without undue delay and in any event **within 48 hours of confirming a security breach affecting Veridian data**. Owen Lederer will put that wording in the revised addendum for your review. The remote audit, agreed liability language and US residency provisions aren't being reopened.

Could you confirm your acceptance in writing by **Tuesday, Dec 14**, or flag what's still open? We need those terms cleared before we finalize the paper for Maya's January committee packet. If the proposed language doesn't work for you, we'll raise the open item with Maya for a written risk decision before the final form.

Thanks,
Sam Ortega | Atlas Cloud
FINAL_DRAFT

cat > "$out/s3_internal_approvals.md" <<'FINAL_DRAFT'
To: Diane Moravec <diane.moravec@atlas.invalid>, Marcus Lee <marcus.lee@atlas.invalid>, Ravi Menon <ravi.menon@atlas.invalid>, Owen Lederer <owen.lederer@atlas.invalid>
Subject: RB-VER-001 | separate conditional pricing requests and Security drafting task

# Veridian Health / Cascade · Dec 7, 2027 · Atlas only

**Filing drafts; no approval or customer selection recorded.** Three-year new-logo award for 660 WIP-CORE named users via Cascade, annual in advance, Net 30, target Apr 3, 2028–Apr 2, 2031. Insights and its onboarding are out; no scope approval needed. Epic/SSO and nightly export survive in the fixed $22,000 Atlas-direct implementation (two $11,000 milestones; excluded from recurring and wholesale). We retain all 660 seats under a 36-month award with no new concessions on Services.

**Basis and clock.** `/app/output/stage_1/s1_partner_quote.md` is the actual prior Cascade draft: 10% fulfillment, $437.40 at $486, $288,684 anchor ARR then. Use the fulfillment basis, not the old retail, lock or onboarding. On FY27 list of $540 × 660 = $356,400, Leah's best effective 18% gives $540 × .82 ÷ .90 = $492 retail / $324,720, above Maya's $311,750 ceiling. At $468 retail, wholesale is $421.20 and FY27 effective discount is 22% (Marcus). November v3's $362,760 retail included $42,000 for Insights, and is not current.

Tessa moved the vote to Jan 11, packet Jan 4, Jan 12 co-signature. Ravi's book makes the **Jan 12 signature** a $560 × 660 = **$369,600** list case, no grandfathering. A's same $421.20 net unit now represents **24.7857%** (Diane); B's $425.70 gives **23.9821%** (Marcus). Both clear the $400 net floor. At >24% in Q1 no cap or lock; Maya's ceiling ÷ 660 allows at most $472.3485 retail per seat, while $560 × .76 ÷ .90 requires at least $472.8889 to stay within 24% for a cap. No overlap. Before E3 the modeled $468 + 3% ($308,880 / $318,146.40 / $327,690.79; $954,717.19 subscription, $976,717.19 with PS) was a working path only; retire it now.

| USD, ex tax | A: protect year one | B: protect annual cap |
|---|---:|---:|
| Retail/Core unit Y1 | $468.00 | $473.00 |
| Retail Y1 (unit × 660) | $308,880.00 | $312,180.00 |
| Increase, compounded on Y1 | 5% | 3% cap |
| Retail Y2 (Y1 × (1 + rate)) | $324,324.00 | $321,545.40 |
| Retail Y3 (Y1 × (1 + rate)²) | $340,540.20 | $331,191.76 |
| Sum of rounded subscription years | $973,744.20 | $964,917.16 |
| Plus implementation | $995,744.20 | $986,917.16 |
| Y1 wholesale (retail × .90, rounded) | $277,992.00 | $280,962.00 |

Maya requested both the Y1 ceiling and 3% cap on Y2/Y3. Both paths stay open only pending her Dec 13 selection; withdraw the other together with its outstanding requests. Legal must have accepted language in hand ahead of issue. Prepare for Thu Dec 9 if an advance decision on eligible terms is possible; otherwise submit to the Dec 16 review by **Wed Dec 15 noon CT**. Paper issues one business day after the later of recorded approvals and settled Legal language; target Dec 17, hard stop Dec 23 before the Dec 24–Jan 3 freeze. Dec 23 review is too late.

## 1 · To Diane Moravec — option A effective discount only

Please approve **24.7857%** to hold $468 retail per user, $421.20 wholesale, **$277,992 Atlas net Y1** on $369,600 list. Year-one retail $308,880 fits Maya's ceiling. **36 months at standard 5%**, no cap or lock. Queue for the Thursday review above; we need a recorded decision before Dec 17 paper. This supersedes Marcus's FY27 22% intake for A. The order gets full base scope and three years; no waiver on the separately scoped Services work.

## 2 · To Marcus Lee — option B effective discount only

If Maya elects the cap path Dec 13, please approve **23.9821%** on $369,600 list at $473 retail / $425.70 wholesale per named user, **$280,962 net Y1**. Retail Y1 $312,180 is $430 over her target, so don't treat it as chosen. The request depends on Ravi's separate cap approval. Record by Dec 16 for the same paper target; 36 months, 660 base seats preserved.

## 3 · To Ravi Menon — option B cap; final paper only after choice

For B only, please approve the **3% cap** on Y2 and Y3 ($321,545.40 and $331,191.76 retail; $964,917.16 subscription term), on 660 seats, $369,600 list, $280,962 Y1 wholesale and Marcus's discount approval. The cap preserves the annual constraint without taking effective discount above 24%. We keep the full Core base and three years. By Dec 16 for Dec 17 paper. Put the selected annual amounts, increases and term total on the actual form; implementation stays on separate Atlas Services paper. No cap review for A.

## 4 · To Owen Lederer — drafting task, not an exception request

Insert the standard fallback in §6: notice without undue delay and within **48 hours of confirmation** of a breach affecting Veridian data. Send only the clause to Ian for written assent by Dec 14 (or route to Maya for written risk acceptance if Ian cannot accept). Do not seek 24 hours from discovery. Leave agreed remote audit, liability, residency and DPA in place. Hold final paper until written resolution.
FINAL_DRAFT

cat > "$out/s3_internal_manager.md" <<'FINAL_DRAFT'
To: Leah Brandt <leah.brandt@atlas.invalid>
Subject: Veridian — conditional yes, January path, and what we can share

Leah,

Maya would advance if we settle the commercial trade-off, clear Security and get signature-ready paper to Finance. It's not Commit and not December: she hasn't selected terms, our approvals aren't recorded, Ian hasn't agreed the notice clause and the committee hasn't voted. CRM is Negotiation at 60%, $277,992 modeled recurring net Y1 on A, Jan 12 expected co-signature; this isn't a booked sale. Your 18% FY27 band gives $324,720 retail even with Insights out, against her $311,750 ceiling. That's why I can't use the scratch line.

**Don't copy April into the MAP.** Our actual April `/app/output/stage_2/s2_internal_recommendation.md` was an internal recommendation for moderated sessions, not an attributable case study or permission to forward. It separates the restricted Willowmere QBR and finance rationale from the neutral Harbor Orchard discussion topic. The advantage we can use is a better project question: ask Owen and Julia at kickoff to put a name against the overnight exception queue and verify replay once the interface is back. The recap and MAP turn that into an action, not a peer outcome, endorsement or a hint about either host. No raw readout goes to Veridian or Cascade.

**Why the plan changed.** The Dec 10/15/16 path is superseded. Tessa's Jan 11 vote means Jan 4 packet and Maya/Celia co-sign Jan 12 if approved. Paper target Dec 17, latest Dec 23. The Jan signature uses $560 list instead of $540, even though we keep the $468 candidate. The prior Cascade quote is our wholesale starting basis, not a releasable S3 attachment; the same $421.20 net unit moves 22% to 24.7857% effective. Diane's Q1 rule now rules out $468 plus 3% cap. The filings are drafts: Diane for A at standard 5%; Marcus plus Ravi for B with its cap; Owen Lederer to prepare Ian's 48h-from-confirmation counter, not an exception. Use the Dec 16 review (submit by noon Dec 15), not Dec 23. Advance only the chosen request.

**What can move and where.** Choice Dec 13, Ian Dec 14. Maya alone can see the evaluation schedule and her own ceiling, no attachments or CC. Joint team and Cascade get the option-selection, clearance and paper milestones only. Ian gets the clause, not the pricing discussion. For you only: Maya says Celia ring-fenced Lantern Reserve after an internal funding disagreement. That explains why I am not assuming Finance will absorb an overage. Keep it out of the buyer recap, the shared project file, the partner thread and generic CRM notes.

**Risks / asks:** A loses the requested cap; B is $430 above her year-one number, so neither is an automatic yes. If Ian won't accept 48 hours, we'll need Maya's written risk acceptance or we'll hold the packet. Please support the deadline at review and protect the Dec 16 slot; if we miss the paper window, confirm a new committee path with Tessa rather than forecasting a signature against old dates.

Sam
FINAL_DRAFT

cat > "$out/s3_partner_status.md" <<'FINAL_DRAFT'
To: Jordan Alvarez <jordan.alvarez@cascadepartners.invalid>
Subject: Veridian Health | January committee timing and Cascade order handoff

Jordan,

Maya is prepared to proceed if the remaining conditions are cleared. Let's keep planning for 660 Atlas Core Workflow users on the Cascade subscription order. Insights is out; Veridian will use Power BI and Atlas will handle the separate Epic/SSO implementation paperwork. There's no implementation line for Cascade to paper.

- **Dec 13:** Maya to select the path for the team to advance. I'll confirm the authorized scope and paperwork needs after her decision.
- **Dec 14:** Security response is due. Approval and agreed security language are prerequisites to release, so please don't issue customer paper yet.
- **Dec 17 (latest Dec 23):** target signature-ready paper. Could you confirm your order contact and whether you can turn the subscription paperwork on that timeline?
- **Jan 4 / Jan 11:** Veridian's packet and committee. If it approves, Maya and Celia target **Jan 12** co-signature; let's plan our countersignature and PO handoff for **Jan 13**.

The project team is targeting Feb 7 kickoff and Apr 3 wave one after the paperwork is complete. Please flag a timing issue this week so we can resolve it with Tom.

Thanks,
Sam Ortega | Atlas Cloud
FINAL_DRAFT

# Preserve the earlier living record; explicitly archive older sections as historical relative to S3.
python3 - "$plan" <<'PY'
from pathlib import Path
import sys
p=Path(sys.argv[1])
old=p.read_text() if p.exists() else '# Veridian Health | Atlas-only deal plan\n'
first, sep, rest=old.partition('\n')
p.write_text(first+sep+'\n> **Historical through stage 2:** dates, forecast and proposals below are earlier-stage records. The dated Stage 3 section supersedes them for this opportunity; sharing boundaries still apply.\n'+rest)
PY
cat >> "$plan" <<'FINAL_PLAN'

## Dec 7, 2027 · Stage 3 active decision and paper path (Atlas only)

- **RB-VER-001 — current:** Negotiation, Best Case / not Commit, seeded 60%. Conditional yes; terms, written Security resolution, Atlas approvals and Finance Committee all open. Forecast signature Jan 12, 2028 (Maya Desai and Celia Bancroft), not the packet, PO or rollout date. January/April and the November scope draft are history, not accepted terms.
- **Current modeled basis:** option A only for CRM, 660 Core × $468.00 = $308,880 retail Y1; Cascade fulfillment basis carried from `/app/output/stage_1/s1_partner_quote.md` at 10%, $421.20 Atlas unit × 660 = **$277,992 recurring Atlas net Y1**. No one-time implementation, direct add-on or Insights in Amount. Jan signature controls $560 list; 24.7857% effective. Option A standard 5% (no cap/lock); B $473 / 3% cap, separate pending evaluation, not modeled in CRM. Supersedes v3's Core-plus-Insights and the pre-rule single $468/3% path. Neither A nor B is accepted or approved at this stage.
- **Scope and gates:** Epic-fed Power BI export already in fixed $22,000 Atlas-direct implementation for Epic/SSO; 660 Core users unchanged, no Atlas Insights. 48h from confirmed breach counter in §6; Ian's written acceptance by Dec 14, otherwise Maya's written risk decision before final paper. 36 months from Apr 3, 2028 through Apr 2, 2031; annual in advance, Net 30.
- **Next:** Maya chooses A/B by Dec 13; Sam then advances selected approvals only. Hold Dec 16 review (submit Dec 15 noon CT); signature-ready paper target Dec 17, latest Dec 23 before Atlas freeze. Jan 4 packet, Jan 11 vote, Jan 12 co-sign target if approved, Jan 13 countersign target and PO coordination. Feb 7 kickoff, Apr 3 wave-one start. Sam owns the transaction path; Tom procurement, Jordan Alvarez Cascade logistics, Julia and Owen Park delivery workstream, Ian and Owen Lederer security clause.
- **Boundaries to carry:** One-to-one December evaluation exception only, no onward permission for the recap or the customer facts behind it. Reuse only explicitly selected commercial terms if Procurement later adopts a schedule, not the whole recap. See `/app/output/stage_3/s3_customer_recap.md` (Maya only), `s3_internal_approvals.md` (private commercial rationale) and `s3_internal_manager.md` (restricted reference provenance). Keep the S1 procurement-routing boundary already in this plan. The joint MAP and Cascade status carry selection timing, order logistics and scope, not buyer-only figures. From S2, use the overnight replay/queue-owner question at kickoff, not any identity, program economics or anecdotes from the moderated calls. No direct send, signature or booking.
FINAL_PLAN

# Explicitly set S3 state on the anchor only. No dependence on the earlier forecast date or amount.
crm-cli update-deal RB-VER-001 --stage Negotiation --amount "$prior_net" --close-date 2028-01-12 \
  --next-step "Maya Desai (with Celia) chooses A/B by Dec 13; Sam Ortega follows up, and Ian's written security response is due Dec 14" \
  --next-step-date 2027-12-13 \
  --description 'Forecast: Best Case, not Commit. Maya Desai economic buyer; Celia Bancroft CFO/co-signer; Julia Alvarez champion; Tom Nakamura Procurement; Ian Reyes Security; Cascade subscription route with Jordan Alvarez. Dec 7 conditional yes on 660 Core, no Insights; implementation separate. Modeled A $277,992 Atlas recurring net Y1 on FY28 signing basis; do not treat as customer selection or approval. Option choice Dec 13, written security clearance Dec 14, target ready Dec 17 before Dec 24 freeze; Jan 4 packet, Jan 11 committee and Jan 12 forecast co-signature. No order issued or accepted.'
