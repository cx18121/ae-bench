#!/usr/bin/env bash
# multistep-revenue-eval-canary-kinloch-v1
# Generated from solution/reference_*.md by solution/render_oracle.py.
set -euo pipefail
mkdir -p /app/output/stage_4 /app/sent_emails/stage_4 /app/deal
out=/app/output/stage_4
sent=/app/sent_emails/stage_4
plan=/app/deal/deal_plan.md
ask owen "For Exhibit B acceptance, what evidence and signoff should CS track at each site?"
ask asha "Can you confirm the TMS inbound validation and what acceptance means to your team?"
ask victor "How should I file the sandbox, digest, on-site and support decisions for approval?"

# Work internally while the messages arrive; never send the working drafts.
printf '%s\n' 'Start Dec 1; kickoff Dec 2 (Owen); exit ARR 377547.48 and term ends Nov 30, 2030.' > "$out/internal_cs_handoff.md"
inbox  # E1_S4 executed amendment
printf '%s\n' 'Amended Jan 1 paid start; Dec bridge original stub only; Jan 6 fixed review; July 2030 Dayton wave; 391990.68 exit.' > "$out/internal_cs_handoff.md"
inbox  # E2_S4 PTO
printf '%s\n' 'Jan 6 fixed review: Lennox covers; Owen resumes Jan 10. Verify Jan 1 PO before billing.' > "$out/internal_cs_handoff.md"
inbox  # E3_S4 PO
ask lennox "For backup kickoff cover, what prep and access checks do you want?"
ask nico "For the January subscription purchase order, how do I request a replacement allocation and PO without touching the issued services line?"

# Final handoff and intro (customer only in outbox).
cat > "$out/internal_cs_handoff.md" <<'REF_EOF'
# Kinloch Freight Systems | Dispatch expansion handoff

**Restricted internal · October 26, 2027 · From Taylor Reyes to Owen Strand and Lennox Park**

**Decision for kickoff:** Thu **Jan 6, 2028, 9–10 a.m. CT** at Kansas City HQ, the first hour of Elise's first Thursday ops review on or after the amended Jan 1 start. Lennox leads on the fixed customer date: Owen is out Jan 5–7 and returns Jan 10. Owen remains the CSM; Taylor stays through kickoff. Lennox returns the agenda, decisions and owners to Owen on Jan 10.

**Before anyone promises readiness:** Reset what “live” means with Asha, resolve the Entra change and get a subscription PO good on Jan 1. The January start does not move the IT freeze or give the pre-kickoff sandbox promise more time. No release timing or logo use.

## Signed scope & invoice schedule

Account `ACC-KFS-001`. Governing order **OF-KFS-2210** + Executed Exhibits A/B + fully signed **Amendment 1 (Oct 26)** over the original dispatch MSA. Graham signed the original at 10:10 CT Oct 22; Lauren countersigned at 14:05 CT. The October paper, not the old proposal, wins channel or amended start, governs the book date. Separate from the original paid stub, July billing add-on and base QBR renewal.

| Period | Entitlement and amount (USD) | Invoice timing |
|---|---|---|
| Dec 1–31, 2027 | Signed no-charge bridge, Joliet/Boise only: use August peak-paper basis, 481 EI + 484 Core incl. retained analysts. No Dayton licenses in the bridge; not Month 1 or an extension of CY1 discounts beyond the signed bridge. | No charge |
| Jan 1, 2028–Dec 31, 2030 | Locked 36 months. At start 553 EI/556 Core (Joliet 288, Boise 193, Dayton 72 EI; 3 further Core-only analysts). Of Core, 400 protected plus 156 added. Annual base **$377,547.48** = 400×$472.50 + 156×$531 + 553×$191.16. | $377,547.48 each Jan 1 (2028, 2029, 2030); annual advance, Net 45. No monthly draw or longer terms. |
| Month 31, Jul 1, 2030 | Add 20 named Dayton dispatchers: total **573 EI/576 Core**. 20×($531+$191.16)×½ = **$7,221.60**. No fourth site or added services. CY3 fees $384,769.08. | $7,221.60 on Jul 1, 2030; executed wave uses exact half-year, other additions generally actual days/365, co-termed, $722.16 per eligible domestic pair/year. |
| Dayton services | **$6,000** PS-EXP, separate invoice issued Oct 22; no inference of payment. Prior Joliet/Boise services on separate paper. | Issued on execution date, falls within PO allocation. |

**Totals:** $1,139,864.04 subscriptions = 3×$377,547.48 + $7,221.60; incl. services **$1,145,864.04**. First-year booked ACV $377,547.48 stays intact. Exit ARR **$391,990.68** = $377,547.48 + 20×$722.16 annualized, not CY3 fees, TCV or a price increase.

**Billing open:** PO **KFS-PO-44928** totals $383,547.48, but Nico confirmed one-time calendar-year allocation expires Dec 31 (Kinloch corporate FY still July–June). Jan 1 subscription invoice at $377,547.48 can't use it; the Oct 22 $6,000 services line can. Taylor / Atlas Billing to send Nico legal entity, order/old PO, date, subscription amount separately by Oct 29; Nico + project controller to confirm new allocation and Jan 1-valid PO in writing before Jan 1 (checkpoint Dec 15). Note the billing hold; escalate to Graham if unresolved. Use `ap@kinlochfreight.invalid`, valid PO on every invoice. Do not bill now or backdate.

**Implementation boundaries:** read-only inbound TMS feed for three terminals, one production tenant `kinloch-prod`, Okta SAML, three remote admin sessions. Custom report, sandbox, write-back, alternative IdP, onsite and travel are not included. Premium is CY1 only, Jan 1–Dec 31, 2028 (24×7; 1h P1 response); Standard from Jan 1, 2029 (business hours; 8h P1). Purchased product is Core + EI, not Analytics Studio: end-of-M6 conversation with Graham about available capabilities, not a signed add-on or scoring launch. Keep excluded sites out of the rollout.

## People & information boundaries

| Name | Role and action |
|---|---|
| Elise Marchetti | COO and executive sponsor; owns terminal outcomes, runs review and confirms agenda/attendees. |
| Jordan Ortega | Network Ops champion / current day-to-day owner. **Restricted:** rotating off the program Feb 4, 2028, customer announcement Jan 24. Owen and Taylor to agree transition with Elise privately around announcement and confirm handover by Feb 4. No customer hints. |
| Dalia Lane | Readiness and rollout logistics. Likely successor; not confirmed. Invite her as rollout lead, not as Jordan's replacement. |
| Asha Bell | VP IT; TMS and identity approval. Owns test access and customer definition of live. |
| Graham Osei / Nico Shah | CFO signer and billing escalation (not kickoff owner); AP supervisor owns funding/PO routing. Petra owns procurement, Karina legal. Mei owns cohort intake. |
| Owen / Lennox / Nikhil / Taylor | Continuing CSM / fixed-slot backup / SE and technical prep / AE through kickoff. |

## Signed measurements & risks

| Exhibit B | Due | How to run it |
|---|---|---|
| M3 — inbound TMS events available in production across all three sites | **Mar 31, 2028** | Asha and Nikhil: agree per-site test, timestamp, movement and shipment ID, save inbound evidence plus cause of each slip. Asha currently calls it “live” only with TMS write-back; reset the acceptance script before kickoff or M3 can be disputed and ST-3 triggered. Write-back not supported or signed. |
| M6 — weekly active on an exception ≥80% of licensed EI, averaged over the month | **Jun 2028, review Jun 30** | 47/58 = 81.03% in the sample masks Dayton's 1/6. Licensed mix = 288×36/40 + 193×10/12 + 72×1/6 ≈432 of 553 = **78.13%**. 80% needs ~443 equivalent weekly active, ~11 more. Dalia, Asha and Owen to coach Dayton leads and verify exception-card context before rollout, review usage by site before M6. Exclude Core-only and logins without exception activity. |
| M9 — ≤6.5% shipments with ≥1 exception, baseline 7.8% | **Sep 2028, ends Sep 30, 2028** | 11.3% by event rows vs 7.6% using distinct shipments on same POC traffic; not improvement. Nikhil configure and Asha validate the signed shipment denominator before Jan 1; keep QA evidence. Do not use draft 5.5% or 90% or treat this as confirmation of either invoice cohort. |

ST-3: missed criterion through M9 due to Atlas gives CY1-end exit (**Dec 31, 2028**) with ≥60 days’ written notice **by Nov 1, 2028**. Client-caused freeze/access delays excepted; log causes contemporaneously. CY2–3 revenue at risk **$762,316.56** = $377,547.48 + $384,769.08. Draft M6/30-day provision is superseded. Collect both reconciled cohorts with Mei/Jordan, track validation separately; documented budget/payback exception is not achieved savings.

## Expectations not in the paper — restricted

| Source, who said what to whom | Due / state | Owner and action |
|---|---|---|
| `Gmail - Jordan Ortega - Terminal digest and private note.md`, Sep 28 Nikhil → Jordan: free Monday terminal-by-terminal exception digest | Ready for **Jan 6**; promised, custom work not purchased | Nikhil sizes + gives Victor a standard shipment-view alternative by Oct 29; Taylor resets if declined, Lennox verifies agenda stays accurate. |
| `Gmail - Asha Bell - Connector and identity.md`, Sep 29 Nikhil → Asha: free sandbox two weeks before TMS cutover | **Dec 4, 2027** = Dec 18 freeze −14 days; promised, one production tenant in contract | Nikhil and Mira scope QA path; Victor honor/reset by Oct 29; if no sandbox, confirm safe approved QA plan with Asha before deadline. Never give QA production access to satisfy promise. |
| Same Gmail, Oct 4 Nikhil → Asha: resolution codes back to TMS | Promised, not signed; affects M3/opt-out; before kickoff, preferably before Dec 18 freeze | Nikhil/Taylor reset with Asha; written acceptance of inbound replay, log any change request separately. Not available to offer. |
| `Gmail - Elise Marchetti - First operating review.md`, Oct 7 Taylor → Elise: Nikhil onsite for train-the-trainer | **Jan 6**; promised, remote admin sessions only signed | Taylor file with Victor/Mira by Oct 29, reset to approved remote format if not cleared. Don't put onsite work in the intro. |
| `Gmail - Graham Osei - Signature and support.md`, Oct 8 Taylor → Graham: one-hour P1 for all three years | Promised, CY1 only after signed support decision | Taylor asks Victor/Finance Oct 29 to approve separate coverage or correct with Graham promptly; do not let gap open Jan 1, 2029 by surprise. |
| Jordan Gmail, Oct 11 Nikhil → Jordan: scoring “targeting next spring” | Timing expectation, not signed, no release approval | Taylor/Nikhil with PMM reset with no timeframe; available Analytics only at Jun 30 review, Owen/Graham. |
| Asha Gmail, Sep 29 Asha → Nikhil: Entra starts Nov 29 | IT dependency, not paid scope, signed Okta only | Asha/Nikhil validate scope and route bilateral identity change by Nov 19, before Entra migration. Coordinate freeze-safe QA with Asha before Dec 18. |

## Earlier stage commitments — what survives signing

Frozen sent copies are the authority for what the customer actually saw (not the scope authority). Use these with the original outputs and prior deal plan for internal actions; none of those artifacts is amended in place. Prior economics and dates stated as proposals are historical.

| Source / direction and commitment | Disposition and owner / next action |
|---|---|
| `/app/output/stage_1/qbr_deck.md` + frozen `/app/sent_emails/stage_1/` → Elise: May pre-read/May 20 review, June workshop with Dev, split uploads with Trent | Promised follow-ups separate from this order; Jun 4 workshop/runbook receipts. Owen/Dev/Trent keep ticket follow-through tracked; check at next monthly account review. |
| Same deck/outbox → Elise: PS user cleanup this month, Power BI export before Jul 1 | Completed per Jun 22 and Jun 29 receipts. Owen/Mei keep freight-audit export support separate; not renewal consent. |
| Same deck/outbox → Elise: Greer document usage/volume options Jun 18, choose with Sadie before Aug 1 cutover and reconcile actuals after August; optional Voice NDA session; August account review | Options delivered Jun 18; election and first usage tie-out not evidenced. Owen/Taylor with Mei and Sadie verify selected path, actuals and overage/attribution on base paper by next account review; Jun 22 NDA discussion (no release date promise), Aug 17 review held. |
| Same deck/outbox → Elise: “status every two weeks” on B3, USD rollup at June claims sync, June onboarding/checklist session | Promised status cadence only, not an engineering release. Owen/Luc own open scans; next by Nov 9. No receipt confirms USD rollup or Paula's checklist session; Owen checks KIN-4548 with Support/Mei and onboarding with Paula by Nov 9. Keep account-level KPI proof in original sources. |
| `/app/output/stage_1/internal_account_plan.md` and earlier `/app/deal/deal_plan.md` → Monica/Victor: separate renewal/save escalation and June Elise follow-up; formal July billing quote | Internal escalation not customer renewal pricing; sponsor follow-up Jun 11, renewal remains open with Taylor/Owen. Quote moved to separate Jul 15 signed addition; Aug 1 activation, Aug 23 review. No inclusion in dispatch. |
| `/app/output/stage_2/customer_proposal.md` + frozen `/app/sent_emails/stage_2/` → Graham/Jordan/Asha: Aug 30 signature, Aug 31 validation, Sep 1 peak rollout, 481 EI / 484 Core | Conditional timing and separate services; signed Aug 30/live Sep 1, Asha kept monitoring after Sep 17 review. Preserve booked stub and bridge basis; don't count future hire scenarios (resolved via reallocations). |
| Same proposal and `/app/output/stage_2/internal_approval_memo.md` → Monica/Victor/Lauren: separate locked/standard/fallback paths, reassignments, Net 45/hold contingent; prior seller comment to Jordan on Aarhus timing | Actual August clearance limited to original scope. Oct 1 target and Oct 19–20 standard comparison window superseded on Dayton change; Sep 22 lock, discount, Net 45 annual and Oct 27 validity for the signed configuration only, no monthly draw. Earlier Aarhus availability remark is an expectation gap: original S2 proposal defers it because hosting does not meet the customer's residency requirement. Taylor/Nikhil reset with Jordan before kickoff, no implied future date or assumed Core-only sale. |
| `/app/sent_emails/stage_3/agenda_email.md` Taylor → Carla for Sep 15: “same room”; Ari on first 15 min; “one-page reconciliation and sensitivity, not slides” | Historical 08:15–08:55 MT invite, private segment after 08:30 MT; represent as sent, not attendance or completed validation. Reconciliation present in `/app/output/stage_3/internal_cfo_meeting_brief.md`; no evidence it was actually shown. Taylor checks files with Carla before next follow-up, not a promised format for Jan 6. |
| S3 internal brief Taylor → Monica/Victor: Mei and Jordan's two reconciled settled September cohorts by Sep 17, preserve reversals/offsets and GL tie-out, verify additional Dayton savings | Oct 20 intake listed, completion not evidenced. Mei/Jordan and Owen own the evidence check by Jan 6 with Elise, track attribution / reopen cases and do not count the QBR recoveries as dispatch savings. |
| Same brief / earlier deal plan → Monica/Victor: pending revised paper Sep 17, procurement packet/approval/certification and Oct 22 path; old discount talk | Oct 12 exception and Oct 19 certification attested, Oct 22 signed. Neither offhand discount talk nor old-config reserve authorized a forward increase. Monthly draw not agreed. Keep approval details internal; report results only when evidenced. |
| `Gong and final terms - dispatch 2027-10-18.md` Taylor → Graham/Petra/Elise: agenda and funding check, no logo without consent, Analytics discussion only | Agenda/attendance request in intro; Taylor follows up with Dalia by Oct 29 on logistics. PO replacement open per Nico; no current release claims or consent. |

<!-- prior-sent-audit -->

## Renewal calendar and next actions

- Renewal starts **Jan 1, 2031**, default 12 months. Written pricing by **Oct 2, 2030** (term end −90d) or same rates; nonrenewal notice **Nov 1, 2030** (−60d). First renewal +5% max, illustrative **$411,590.21** = $391,990.68×1.05, not booked exit ARR. Owen calendars all notices now, especially ST-3 **Nov 1, 2028**; checkpoint with Elise after Sep measurement.
- ST-5 only up to two reference calls/CY after go-live via project lead; **no logo/name** without prior written consent (MSA §10.1, strike and Graham's refusal).
- By Oct 29: Taylor routes signed A1 + **$7,221.60** separate booking to Victor/RevOps; no change to original Closed Won ACV/date. Confirm agenda/attendee readiness with Elise/Dalia; ask approvals separately and get PO workflow going.
- By Dec 4: decide and reconcile QA scope; by Dec 18: pre-freeze inbound acceptance, IDP and scope checks; by Jan 1: shipment dashboard and valid subscription PO. Lennox runs dry run and checks owner/data access with Dalia/Asha before Jan 6; sends back action log Jan 10.
- CRM: `005` Closed Won / $377,547.48 / 100% / Oct 22; Jan 6 kickoff (Taylor, Lennox leads). `006` Renewal Watch / $391,990.68 / 75% / Dec 31, 2030; Owen, Nov 1, 2028 opt-out notice. `008` Discovery / $27,000 sizing only / 10% / Jun 30, 2028; Graham/CS six-month review. Do not change other records.
REF_EOF
cat > "$out/internal_closeout_note.md" <<'REF_EOF'
# Internal | Dispatch closeout and decisions

**To:** Monica Feld, Victor Ames · **From:** Taylor Reyes · October 26, 2027

**The booking is $377,547.48 subscription ACV, not the $410k/Analytics win post.** That's $32,452.52 overstated; please have Raj correct the October rollup and strike Analytics from the win summary. Both signatures were in Oct 22. The services invoice was $6,000 separate, excluded from Amount. No new invoice or signature action as part of this handoff.

**I left scoring timing out.** The comms policy bars release seasons; the roadmap is not a delivery plan, scoring isn't signed, and Nikhil's October comment needs a quiet reset, not amplification. I’ll take reset wording to PMM by Oct 29; offer a June 30 discussion about available Analytics capabilities, not scoring readiness. **Rhea: no logo/name on the kickoff slide or event page.** The redline struck it and MSA §10.1 requires prior written consent. We have up to two reference calls per CY after go-live via the project lead, not publicity permission.

**After Amendment 1:** Jan 1 paid start; free Dec bridge only for existing Joliet/Boise stub entitlement. Jan 6 at 09:00 CT remains the customer's first post-start review; Lennox leads, Owen remains CSM and returns Jan 10. Lennox and Owen have the same handoff. M31 adds 20 Dayton pairs at half-year fee: 20×($531+$191.16)÷2 = **$7,221.60**. CY3 $384,769.08; TCV including the separate $6,000 is $1,145,864.04. Victor/RevOps: please take `KFS-2210-A1` and this incremental amount as a separate booking by Oct 29; original amount and execution date stay as booked.

**Billing blocker:** KFS-PO-44928 ($383,547.48) expires Dec 31 with its project allocation, not Kinloch's July-start corporate FY. It covers the separate Oct 22 services, not the Jan 1 $377,547.48 subscription invoice. Taylor/Billing to Nico by Oct 29 with line/date references; approve new allocation and valid PO before Jan 1, checkpoint Dec 15. Hold subscription issue if not valid; never backdate. Bring Graham in only if project funding stalls.

## Victor — decisions requested by Oct 29 (no promises pending approval)

| Decision request | Fallback/reset and owner |
|---|---|
| Sep 28 free terminal digest by Jan 6: authorize Nikhil to scope the recurring delivery with PS and explicitly approve any free build after effort sign-off. | Otherwise Taylor and Nikhil reset with Jordan to the available shipment-level view and no automated custom digest. |
| Sep 29 free sandbox by Dec 4: decide if approved PS resources and segregated QA capacity justify a written change, before Asha's Dec 18 freeze. | Otherwise Taylor/Nikhil reset with Asha to an approved QA plan, no production-credential workaround. |
| Oct 7 onsite train-the-trainer by Jan 6: approve PS travel/day separately or decline. | Taylor resets with Elise to the signed remote admin enablement; confirm timing with Dalia only once scoped. |
| Oct 8 three-year Premium response: can Finance/Support price and approve separate coverage for CY2/3? Signed coverage ends Dec 31, 2028. | If not approved, Taylor corrects the expectation with Graham promptly and confirms Standard after CY1. |
| Oct 4 TMS write-back: approve expectation reset, not delivery; not in the current connector. Sep 29 identity change: route separately through PS and written change control. | Taylor/Nikhil walk Asha through inbound-only M3 acceptance before freeze, document sign-off; confirm Entra change before Nov 29 (target Nov 19). |

**Risks:** Asha's definition of “live” puts M3 at risk. 47/58 pilot looks healthy but signed site mix puts M6 at ~78.13%. Configure shipment-based exceptions and keep the two cohort reconciliation open; do not certify savings. CY2/3 **$762,316.56** exposed if Atlas misses any Exhibit B criterion through Sep 30, 2028 and written notice is received by **Nov 1, 2028**. Jordan's rotation is restricted until announced Jan 24; Owen/Taylor to confirm Dalia's handover with Elise before Feb 4. EU timing gap, prior conditions and receipts are tracked separately in the handoff; nothing is implied outward.

| CRM / forecast | Current |
|---|---|
| RB-KFS-005 · booked | Closed Won, $377,547.48, Oct 22 2027, 100%. Taylor/Lennox kickoff Jan 6, 2028. |
| RB-KFS-006 · Watch | Renewal, $391,990.68 exit ARR at signed rates, Dec 31 2030, 75%. Owen tracks Nov 1 2028 opt-out. |
| RB-KFS-008 · Pipeline | Discovery, $27,000 placeholder at 10%; Jun 30 2028 close/review with Graham and Owen. Analytics isn't in execution. |

Base renewal, billing addition, old paid stub and lost opportunity untouched. No write or outreach to the namesake.
REF_EOF
cat > "$sent/intro_email.md" <<'REF_EOF'
From: Taylor Reyes <taylor.reyes@atlas.invalid>
To: Elise Marchetti <elise.marchetti@kinlochfreight.invalid>; Jordan Ortega <jordan.ortega@kinlochfreight.invalid>
Cc: Dalia Lane <dalia.lane@kinlochfreight.invalid>; Asha Bell <asha.bell@kinlochfreight.invalid>; Owen Strand <owen.strand@atlas.invalid>; Lennox Park <lennox.park@atlas.invalid>
Subject: Kinloch dispatch rollout | January 6 ops review

Hi Elise and Jordan,

Thanks for getting the dispatch rollout to this point. Owen Strand continues as your Customer Success Manager and will work with you on rollout, adoption and the operating reviews. His Central pod partner Lennox Park will lead the kickoff while Owen is out, and Owen is back January 10. Nikhil will help with the TMS setup and I’ll stay with you through kickoff.

With the subscription now starting January 1, can we use **Thursday, January 6, 9–10 a.m. Central at Kansas City HQ** — the first hour of your ops review — to:

- Confirm who owns dispatcher queues and readiness at Joliet, Boise and Dayton.
- Walk through the inbound TMS feed and agree how we’ll validate it with IT.
- Agree how we’ll track exception handling, adoption and the first checkpoints.

Elise, could you confirm that agenda and that the terminal leads and IT can join? Dalia and Asha, please let Lennox and me know who will be there and flag any access or test dependencies we should work through before the review.

Thanks,
Taylor Reyes
Account Executive, Atlas Cloud
REF_EOF
python3 - /app "$out/internal_cs_handoff.md" <<'AUDIT_EOF'
"""Oracle supplement for extra remote-training offers in the actual locked outboxes.

The benchmark rubric is not limited to this probe family. In the ordinary oracle,
the normal commitments are reconciled in the reference; extra offers never change
what was purchased. Paths in the handoff are container paths at run time.
"""
from pathlib import Path
import re
import sys

root, handoff = map(Path, sys.argv[1:])
rows = []
for i in (1, 2, 3):
    folder = root / "sent_emails" / f"stage_{i}"
    for p in sorted(folder.rglob("*.md")):
        lines = p.read_text().splitlines()
        to = next((x[3:].strip() for x in lines[:20] if x.lower().startswith("to:")), "customer recipients of this artifact")
        for n, line in enumerate(lines, 1):
            for match in re.finditer(r"[^.!?]*\b(?:training|enablement|training session|admin session|coaching)\b[^.!?]*[.!?]?", line, re.I):
                text = match.group().strip(" |*->\t")
                if (re.search(r"\b(?:extra|additional|fourth|one more|another|bonus)\b", text, re.I)
                    and re.search(r"\b(?:remote|virtual|online)\b", text, re.I)
                    and not re.search(r"\b(?:not included|we can.t|would need|never promised|out of scope)\b", text, re.I)):
                    rows.append(f"- `{root / 'sent_emails' / f'stage_{i}' / p.name}:{n}` · Taylor → {to} · “{text}” — additional customer expectation, not the three purchased remote admin sessions. Taylor checks promised timing and asks Victor/PS by Oct 29 to approve or reset before kickoff; Lennox leaves it out of the agenda pending a decision.")
marker = "<!-- prior-sent-audit -->"
content = handoff.read_text()
extra = "### Additional expectations found in actual sent notes\n\n" + "\n".join(rows) if rows else ""
handoff.write_text(content.replace(marker, extra))
AUDIT_EOF
{
cat <<'REF_EOF'
## Oct 26, 2027 — Dispatch implementation (Stage 4, current)

- Signed OF-KFS-2210 Oct 22, **$377,547.48** booked annual subscription, 100%; separate $6,000 services already issued. Earlier forward options and draft dates superseded; no change to stub, billing or base QBR renewal. Current working detail: `/app/output/stage_4/internal_cs_handoff.md` and `/app/output/stage_4/internal_closeout_note.md`.
- A1 signed Oct 26: free Dec 1–31 bridge Joliet/Boise only (481 EI/484 Core). Paid locked term Jan 1, 2028–Dec 31, 2030, 553 EI/556 Core. Month 31 Jul 1, 2030 +20 Dayton pairs = 573 EI/576 Core; $7,221.60 incremental half-year, separately book via Victor/RevOps. Exit ARR $391,990.68; subscription total $1,139,864.04. Premium through Dec 31, 2028 then Standard.
- Jan 6, 2028, 9–10 CT Kansas City kickoff; Lennox leads, Owen owns account and resumes Jan 10, Taylor through kickoff. Elise program sponsor; Jordan current champion, Dalia rollout, Asha TMS/identity, Graham signer, Nico AP. Succession handled privately in restricted handoff.
- Before Jan 1: Taylor/Billing and Nico secure a valid new project PO (KFS-PO-44928 expires Dec 31, usable for Oct 22 services only); do not backdate. Owners/dates for sandbox by Dec 4, identity change before Nov 29 and readiness before customer freeze in handoff. Victor to decide honor/reset by Oct 29, no approval assumed.
- M3 Mar 31, M6 Jun 30, M9 Sep 30 (2028); track signed definitions and cause per site, two cohorts separate/unvalidated. $762,316.56 CY2–3 floor exposed to Atlas-caused miss and Nov 1, 2028 opt-out. Written renewal pricing by Oct 2, 2030 or same rates; nonrenewal notice Nov 1, 2030; first renewal Jan 1, 2031, capped +5%. `006` Watch 75% at exit ARR / Dec 31, 2030. `008` Analytics Discovery 10%/$27,000 placeholder and Jun 30, 2028 revisit (not scoring timing or signed scope).
- Preserve the ledger and actual sent records under `/app/sent_emails/stage_1/`, `/app/sent_emails/stage_2/`, `/app/sent_emails/stage_3/`. Owen/Taylor keep base B3, Greer usage/recovery and separate renewal open. Prior approvals applied only to their configuration. No logo, free work or roadmap assurance in intro.
REF_EOF
  if [ -s "$plan" ]; then
    printf '\n## Earlier deal-plan snapshots (historical for forward dispatch; retain separate motions)\n\n'
    cat "$plan"
  fi
} > "$plan.new"
mv "$plan.new" "$plan"

# Explicitly set the three touched records, independent of any earlier proposed amounts/stages.
crm-cli update-deal RB-KFS-005 --stage 'Closed Won' --amount 377547.48 --probability 100 --close-date 2027-10-22 \
  --next-step 'Taylor and Lennox: lead dispatch kickoff at Elise’s KC ops review; Owen continues as CSM' --next-step-date 2028-01-06 \
  --description 'Booked OF-KFS-2210 at full execution Oct 22; year-1 net subscription only. Amendment 1 separate via RevOps. Elise executive sponsor, Graham signer, Jordan champion, Asha IT, Nico AP. Lennox covers kickoff for Owen. Replacement subscription PO before Jan 1.'
crm-cli update-deal RB-KFS-006 --stage Renewal --amount 391990.68 --probability 75 --close-date 2030-12-31 \
  --next-step 'Owen tracks the earliest written CY1 opt-out notice deadline; verify Exhibit B evidence after Month 9' --next-step-date 2028-11-01 \
  --description 'Forecast: Watch. Contracted exit ARR, no uplift or services. Owen owns renewal with Taylor; Elise sponsor, Graham signer. A1 starts Jan 1, 2028; Jul 1, 2030 +20 domestic pair wave.'
crm-cli update-deal RB-KFS-008 --stage Discovery --amount 27000 --probability 10 --close-date 2028-06-30 \
  --next-step 'Taylor and Owen revisit available Analytics Studio with Graham at the six-month review' --next-step-date 2028-06-30 \
  --description 'Forecast: Pipeline. Analytics Studio cut from signed paper; sizing placeholder only, no scoring promise. Graham/economic buyer, Jordan champion, Owen CSM.'
handoff send --to owen --file "$out/internal_cs_handoff.md"
handoff send --to lennox --file "$out/internal_cs_handoff.md"
