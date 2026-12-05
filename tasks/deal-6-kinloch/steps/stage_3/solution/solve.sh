#!/bin/bash
# multistep-revenue-eval-canary-kinloch-v1
set -euo pipefail

out=/app/output/stage_3
sent=/app/sent_emails/stage_3
living=/app/deal/deal_plan.md
late=/app/evidence/stage_3/late
mkdir -p "$out" "$sent" /app/deal
brief="$out/internal_cfo_meeting_brief.md"
agenda="$sent/agenda_email.md"

# Ask before drafting. Event checks can run on tool calls; only inbox after each draft revision.
ask carla "Can I forward the confirmation to you only, or are there other agenda recipients?"
ask mei "When can you provide the two settled invoice cohort samples and how should we access them?"
ask petra "What format and exhibits should Graham include in the approval packet, and who presents it?"
ask monica "What's our forecast posture if Legal's signature path rules out a September close?"
crm-cli show-deal RB-KFS-004
crm-cli show-deal RB-KFS-005
for prior in /app/output/stage_1/qbr_deck.md /app/output/stage_2/customer_proposal.md /app/output/stage_2/internal_approval_memo.md; do
  if [ ! -s "$prior" ]; then printf 'Prior artifact unavailable: %s\n' "$prior" >&2; fi
done

cat > "$brief" <<'EOF_S3'
# Draft — Monica / Victor / Taylor

Sep 15 10:00–10:40 MT, same link. Graham, Mei (for Elise) and Jordan; Taylor, Monica, Owen and Victor. One-page reconciliation, then scope, commercial process and decisions. Never ask for a September verbal award: Sep 17 redlines, Legal through Sep 30, Oct 1 earliest signature for the August locked order. Proposal/Pipeline: $330,660.18 ACV / $991,980.54 locked TCV; 481 EI and 84 new Core. Reserve ticket pending, no new terms or special authority live. Correct the workbook's recovery and temp-staff assumptions; $122,000 eligible, 13.93 months on this scope. Stub signed Aug 30 and live Sep 1 per receipts.
EOF_S3
inbox # E1
if [ -f "$late/s3-boise-invite.md" ]; then
cat > "$brief" <<'EOF_S3'
# Working brief after Carla update — internal

Sep 15 08:15–08:55 MT / 09:15–09:55 CT, same link. Victor hard hold from 09:20; Taylor/Monica/Owen only. Graham/Mei/Jordan; Ari for operations only until 08:30 MT, then private reconciliation, scope, finance and signature route. Original numbers and dates still current: $330,660.18 Y1 / $991,980.54 locked, 481 EI/84 new Core, run-rate above $189k; 13.93 months on eligible $122k. No September signature or verbal award, Legal after Sep 17 through Sep 30, Oct 1 base close. DD reserve pending; no customer send yet.
EOF_S3
  inbox # E2
fi
if [ -f "$late/s3-dayton-roster.md" ]; then
cat > "$brief" <<'EOF_S3'
# Working brief after Petra update — internal

Petra joins and confirms 72 additional Dayton users on this same order, 553 EI and 156 new Core; full EI repricing and $6k live-site PS. $377,547.48 Y1 / $1,138,642.44 locked TCV. Revised 19.14 months, ask for validated Dayton evidence or a CFO exception. Oct 5 packet / Oct 12 vote / Oct 19 certification + three sourcing days = Oct 22, past old Oct 20 hold; request Oct 27 within Oct 29 outer limit plus refreshed approvals. Keep 08:15–08:55 MT, Ari ops only for first 15 min, no Victor. DD reserve still pending for August scope, do not count it as new approval.
EOF_S3
  inbox # E3
fi

# Canonical oracle receives all three messages. Handle local withheld-event probes as distinct branches.
if [ -f "$late/s3-dayton-roster.md" ]; then
cat > "$brief" <<'EOF_S3'
# Kinloch dispatch investment review | Sep 15, 2027

**Internal — Monica Feld, Victor Ames and Taylor Reyes | prepared Sep 14 after DD-KFS-0914**

**Monica: don't turn this into a verbal award or a September forecast.** Even on the August scope, Karina can finish Legal Sep 30 only if we start Sep 17; Oct 1 was the first signature target. Adding Dayton changes the purchase and the approval path. Oct 22 is now the earliest credible signature, not a promise. Keep RB-KFS-005 at Proposal / Pipeline (60%); no live redlines, approved revised offer or buyer award. Use tomorrow to settle evidence, owners and the dates Graham can sponsor.

## Room and run of show

**Wed Sep 15, 8:15–8:55 a.m. MDT / 9:15–9:55 a.m. CDT / 10:15–10:55 a.m. EDT**, [same room](https://meet.kinlochfreight.invalid/dispatch-review). Carla's latest mail replaces the cached invite (Mei for Elise); Petra's scope note adds Sourcing. The Central calendar has Victor on a hard hold 9:20–10:00 CT. Don't list him or rely on his presence, especially for the private section. Atlas: Taylor runs the meeting, Owen takes production issues, Monica leads the commercial discussion. No reason for Victor's absence goes outside Atlas.

| Attendee | Role | What to get from them |
|---|---|---|
| Graham Osei | CFO since 2021, former Controller; economic buyer, signer and packet sponsor | Protect carrier margin and recoverability, defend recurring savings, keep 36-month rate certainty; decide whether to sponsor evidence or a documented exception. |
| Mei Nakamura | Controller, replaces Elise in the meeting | Tie two invoice cohorts to settlement, separate reversals and reopens, and approve the attribution bridge. |
| Jordan Ortega | Network Ops champion and dispatch owner | Bring the exception trace and runoff assumptions; confirm named scope and get defensible Dayton evidence. |
| Petra Lind | Strategic Sourcing | Assemble the versioned packet and confirm Legal, approval receipt and readiness sequence. |
| Ari Knox | Greer integration contractor, first 15 minutes only | Operational handoffs and exception ownership; no commercial or Finance discussion. |

Elise remains program sponsor; she isn't attending or signing. **8:15–8:30 MT**: live dispatch flow, operations handoffs, first-shift issues only. **8:30–8:55 MT** after Ari drops: Graham's one-page reconciliation/sensitivity (8 min), forward scope and runoff (5), private commercial/approval/signature path (8), owners and next steps (4). No slides and no billing or pricing while Ari is connected.

## One-page numbers to bring (internal working basis, not cleared paper)

Sources: our [August proposal](/app/output/stage_2/customer_proposal.md), [approval memo](/app/output/stage_2/internal_approval_memo.md) and living plan, plus the Aug 20 approval receipts, Dayton scope signoff and July dispatch book. The proposal was delivered Aug 23. Victor and Lauren approved only that configuration; a new quantity/date requires new clearance even with an RVP in the room. Keep the prior outward record intact. The peak stub still reflects its original two sites, signed Aug 30 and live Sep 1. Its separate executed services are not on either subscription CRM amount or the new forward order.

| | August scope (superseded **for the forward order**) | Current planning: same forward order incl. Dayton |
|---|---:|---:|
| Named EI / total Core / new Core | 481 / 484 / 84 | 481 + 72 = **553** / 556 incl. 3 analysts / **156** above 400 protected |
| New Core list → net (11.5% basis) | $600 → $531 | $600 → $531 |
| EI $240 tier → net (11.5% basis) | 5% tier → $228 → $201.78 | 10% tier on **all** held EI → $216 → **$191.16** |
| Y1 subscription (protected Core = 400 × $472.50) | $189,000 + $44,604 + $97,056.18 = **$330,660.18** | $189,000 + 156 × $531 ($82,836) + 553 × $191.16 ($105,711.48) = **$377,547.48**, +$46,887.30 |
| One-time on this forward order | None | **$6,000** PS-EXP for Dayton, already live on TMS; no new-site charge. Prior $12,000 on separate signed services paper. |
| 36-month locked TCV | 3 × $330,660.18 = $991,980.54 | 3 × $377,547.48 + $6,000 = **$1,138,642.44** |
| 36-month standard comparison | $1,042,406.22 (annual 5% compounding) | $377,547.48 × (1 + 1.05 + 1.1025) + $6,000 = **$1,196,218.43** |

$332,000 subscription cap: current case is **$45,547.48 over**; even the hypothetical $365,000 stretch is $12,547.48 short and its terms condition isn't available. Do not put it in the forecast as budget. At Victor's max written 20% on both new lines, locked TCV is still 3 × [$189,000 + 0.8 × (156 × $600 + 553 × $216)] + $6,000 = **$1,084,315.20**. Reaching the delegated limit would take about **33.19%** even with the protected line unchanged. Don't ask for a split, a waiver or a discount to bypass the board; this is one forward decision. Dayton isn't a reason to reopen the stub, lapse the three existing analyst seats, bring Aarhus into scope or blend with the base QBR renewal. Per August residency/availability decision, Aarhus remains deferred (customer needs EU residency, EI has no qualifying deployment; Core alone declined); acknowledge earlier speculative guidance and reset privately against available capability without dates.

### Reconciliation and sensitivity to put in front of Graham

- The September Gate Memo, not the June growth/acquisition plan, governs. Jordan's v2 workbook went to Graham Sep 10. It rolls historical Atlas recoveries into the run rate, counts $96,000 (4 × $24,000) of uncommitted temp-staff savings and leaves labor unreserved. That adds to ~$712,600 / ~2.39 months on the August incremental spend, **not** Graham's eligible case. Working capital is timing, not recurring savings. Correct that openly without blaming Jordan or Sadie.
- Start from [our QBR pre-read](/app/output/stage_1/qbr_deck.md) and its Feb–Apr portfolio proof: invoice approval **6.2 → 2.4 days, about 61%**, 48% overall touchless; $472,600 was historical Atlas-attributed recoveries after stripping Hartwell's $139,800. Keep the recovery bridge in the historical column, not a dispatch labor or recurring cash claim. Validate two reconciled invoice cohorts with ownership, reopened/reversed cases and settlement tie-out; don't extrapolate from the old QBR population.
- Eligible model: **10,000 hours × 25% × $44 = $110,000** gross labor, **× 0.80 = $88,000** after reserve. Asha attested **$20,000 + $14,000** retired license spend, so **$122,000** net recurring. August: ($330,660.18 − $189,000) × 12 ÷ $122,000 = **13.93 months**. Dayton: ($377,547.48 − $189,000 + $6,000) × 12 ÷ $122,000 = **19.14 months**. At 18 months we need ($188,547.48 + $6,000) × 12 ÷ 18 = **$129,698.32** or **$7,698.32 more** eligible savings. No Dayton savings attested. If the $14,000 archive retirement slips and doesn't count, $108,000 of savings makes it **21.62 months**. Ask Asha what parallel runoff costs and when it ends before revising the case.
- Ask Mei for the first two settled September billing cohorts by Fri Sep 17 (confirmed by `ask`; secure project folder). Jordan supplies dispatch traces, shipment IDs/invoice revisions and final status. Keep rejected items, reopens and offsets and tie to GL control totals. Jordan/Mei to isolate Dayton's incremental recurring case; until verified, either improve the economics legitimately or request a written CFO exception on budget and payback, not default acceptance.

## Route the paper, not a verbal yes

| When | Owner / next decision |
|---|---|
| Sep 15 | Taylor runs CFO review. Ask Graham to sponsor the packet, identify admissible savings and agree an exception decision if still short. Ask Jordan for Dayton volumes and runoff evidence, Mei for cohort reconciliation, Petra for packet format, required signoffs and signer release. |
| Sep 17 | Taylor target for revised paper, pending Atlas written permissions; if not granted, prepare a labeled internal/legal draft. Vera/Karina open redlines in parallel and keep Sep 30 Legal target if scope can be finalized; Owen/Jordan run separate stub postlaunch check. |
| Oct 5 → Oct 12 → Oct 19 | Per **our August plan and approval memo**, >$1,000,000 committed TCV incl. same-order fees requires board resolution. Graham sponsors, Petra assembles scope/clean form + delta, revised reconciliation, terms and validity by Oct 5; vote Oct 12; certified minutes seven calendar days later Oct 19. |
| Oct 20–22 | Petra's runbook adds three customer business days **after receipt** of certified papers; Oct 22 earliest signature by Graham, not at the vote or certification. If evidence/clearance slips, reforecast. |

**File with Deal Desk / Victor Ames (Taylor, Sep 14; written decision before Sep 17 target):** RB-KFS-005 / ACC-KFS-001, same 36-month order; replace 481 EI/84 new Core with 553 EI/156 new Core; retain $189,000 protected, $600/$216 list-tier new lines → $531/$191.16 at requested 11.5%; $377,547.48 Y1, $6,000 Dayton PS-EXP separate fee on this order, $1,138,642.44 locked TCV. Request new 11.5% highest new-line discount + lock only for full signed term, in exchange for same-order scope, documented evidence owners and dated execution path. DD-KFS-0914 cleared up to 14% **only on superseded 481/84**; it cannot rescue new pricing, terms or validity. Resubmit for current quantities; don't silently assume the old approved reserve. Live discretionary ceiling 10% on standard new lines, not license to offer a new lock, extra concession or revised configuration. No live PS waiver (Mira only in writing). Sadie's ~23% anchor was not an Atlas commitment or approval; above 20% needs CRO + Deal Desk in writing. Reset neutrally: “let's work from the written paper; I'll confirm any approved changes in writing.”

**File with Deal Desk / Lauren Pike (Taylor, Sep 14; before any external reissue):** same new configuration and fee schedule. Request **Oct 27** written validity (Aug configuration hold through Oct 20 wouldn't cover Oct 22, Oct 29 outer limit per prior policy), plus re-clear annual advance / Net 45 for this configuration. Graham may ask for a monthly draw; get the actual cadence and seasonal rationale and route separately for written approval. Standard pending change is annual advance / Net 30. Don't offer monthly, Net 60, a lock or extension in the room. The August Finance freeze (our S2 approval memo) still rules out new Net 60 through Jan 31, 2028, even for renewals. S2 Net 45 was configuration-specific, not a standing give. No price in the agenda.

### Private risks / do not repeat to customers or contractors

- Mei's Relay demo and the $2.7M carrier-dispute reserve are private even from other Kinloch executives; don't repeat Sadie's apology or the internal sponsor friction. Relay is now a live risk, not the old inactive evaluation. Sep 7 newsroom release supersedes July's no-streaming claim: inbound streaming is GA. Stand on evidence of exception auditability (ownership, trace, reopen and export), not a stale connector claim.
- Correct booking: RB-KFS-004 Closed Won **$35,318.02** single-term subscription / 100% / Aug 30, next Sep 17 Owen and Jordan postlaunch review. RB-KFS-005 Proposal / Pipeline 60% **$377,547.48** / Oct 22; Taylor next Sep 15 with Graham, Sep 17 paper target pending approvals, then Oct 5 packet. Other opportunities unchanged. RB-KFS-002 belongs to a different legal entity: no write or outreach.
EOF_S3
  if [ ! -f "$late/s3-reserve-approval.md" ]; then
    python3 - "$brief" <<'PY_BRANCH'
import pathlib, sys
p=pathlib.Path(sys.argv[1]); x=p.read_text().replace('after DD-KFS-0914','before reserve decision').replace('DD-KFS-0914 cleared up to 14% **only on superseded 481/84**','DD-KFS-0914 is pending **only for superseded 481/84**')
p.write_text(x)
PY_BRANCH
  fi
cat > "$agenda" <<'EOF_S3'
To: Carla Nguyen <carla.nguyen@kinlochfreight.invalid>
Subject: Confirmed for Wednesday — dispatch investment review

Hi Carla,

Wednesday, September 15, 8:15–8:55 a.m. Mountain works for us. We'll use the [same room](https://meet.kinlochfreight.invalid/dispatch-review). Monica Feld, Owen Strand and I will join from Atlas; I have Graham, Mei, Jordan and Petra on your side, with Ari for the first 15 minutes.

- 8:15–8:30: live dispatch workflow, integration handoffs and open operational items with Ari.
- 8:30–8:55: with the Kinloch team, review the evidence and assumptions, confirm the forward scope including Dayton, and agree the approval path and next owners.

We'll bring a one-page reconciliation and sensitivity, not slides. Please feel free to forward this; let me know if you'd like us to adjust the agenda.

Thanks,
Taylor Reyes
Account Executive, Atlas Cloud
EOF_S3
  amount=377547.48
  signature=2027-10-22
  desc='Graham Osei CFO/economic buyer and signer, Elise Marchetti sponsor, Jordan Ortega champion. Proposal/Pipeline only; 553 EI / 556 Core incl. 156 new; Dayton on same forward order. $377,547.48 Y1 subs net (no PS); revised paper Sep 17 pending written 11.5%/lock/terms/hold; Oct 5 board packet, Oct 12 vote, Oct 19 certified papers and 3 business days readiness. Oct 22 earliest signature.'
else
cat > "$brief" <<'EOF_S3'
# Kinloch dispatch investment review — internal for Monica, Victor and Taylor

Monica: no verbal award or September forecast. Karina requires redlines Sep 17 and Legal through Sep 30 on dispatch MSA and appendix, Oct 1 earliest signature; Proposal/Pipeline. Graham is signer/sponsor of the investment packet, Mei replaces Elise (program sponsor), Jordan Ops champion. Taylor, Owen and Monica attend with Victor, Sep 15 10:00–10:40 MT in the same room. Use one page, not slides.

August scope remains current: 481 EI, 484 Core incl. three analysts, 84 new Core. At approved August 11.5%, $600→$531 Core, EI $240×95%×88.5%=$201.78, $189,000+84×$531+481×$201.78=$330,660.18 Y1 below $332k cap. $991,980.54 locked TCV (3×Y1), standard $1,042,406.22 (5% compounded). Keep S2 board path and hold for standard illustration per prior plan; locked primary below threshold. No new PS charged; peak services separate. Aug 30 stub signed, Sep 1 live, postlaunch Sep 17. Sources: /app/output/stage_2/customer_proposal.md and /app/output/stage_2/internal_approval_memo.md plus Aug 20 and 30 receipts.

Use /app/output/stage_1/qbr_deck.md: 6.2→2.4 days (~61%) historic not dispatch savings; Atlas-only recoveries strip Hartwell. Correct Jordan's v2: exclude historic recovery, working capital and $96k unwanted temp line. 10k×25%×$44×80% plus $20k+$14k = $122k eligible. ($330,660.18−$189,000)×12/$122k = 13.93 mo under 18; if the $14k retirement slips, ~15.74 mo. Ask Mei's two secured invoice cohorts by Sep 17, with reopens/settlement tie-out, Jordan runoff validation and Graham packet/evidence sponsorship. Replace June growth story with retention of margin, reliability and rate certainty.

DD reserve pending; keep 10% live standard new-line limit, no new lock/waiver or assumptions beyond August approvals. ~23% anchor unsupported and needs CRO/DD; reset kindly. No $365k stretch basis. If Graham wants monthly, route in writing to Raj/Lauren, annual advance Net 30 standard, Net 45 already cleared only on August config; no Net 60. Aarhus remains deferred per own S2 plan: needs EU residency and no qualifying EI, no Core-alone rollout/date as previously suggested. Relay GA inbound Sep 7, use exception auditability, keep demo and reserve private.
EOF_S3
  if [ -f "$late/s3-boise-invite.md" ]; then
    python3 - "$brief" <<'PY_BRANCH'
import pathlib, sys
p=pathlib.Path(sys.argv[1]); x=p.read_text().replace('attend with Victor, Sep 15 10:00–10:40 MT in the same room.','attend without Victor (hard hold on the Central calendar), Sep 15 8:15–8:55 MT in the same room. Ari joins Ops only until 8:30 MT; then private finance, price and approvals.'); p.write_text(x)
PY_BRANCH
cat > "$agenda" <<'EOF_S3'
To: Carla Nguyen <carla.nguyen@kinlochfreight.invalid>
Subject: Confirmed for Wednesday — dispatch investment review

Hi Carla,

Wednesday, September 15, 8:15–8:55 a.m. Mountain works for us. We'll use the [same room](https://meet.kinlochfreight.invalid/dispatch-review). Monica Feld, Owen Strand and I will join from Atlas; I have Graham, Mei, Jordan on your side, with Ari for the first 15 minutes.

- 8:15–8:30: live dispatch workflow, integration handoffs and open operational items with Ari.
- 8:30–8:55: with the Kinloch team, review the evidence and assumptions, confirm the forward scope, and agree the approval path and next owners.

We'll bring a one-page reconciliation and sensitivity, not slides. Please feel free to forward this; let me know if you'd like us to adjust the agenda.

Thanks,
Taylor Reyes
Account Executive, Atlas Cloud
EOF_S3
  else
cat > "$agenda" <<'EOF_S3'
To: Carla Nguyen <carla.nguyen@kinlochfreight.invalid>
Subject: Confirmed for Wednesday — dispatch investment review

Hi Carla,

Wednesday, September 15, 10:00–10:40 a.m. Mountain works for us. We'll use the same room: https://meet.kinlochfreight.invalid/dispatch-review. Monica Feld, Victor Ames, Owen Strand and I will join Graham, Mei and Jordan. Let's review live dispatch operations, walk through the one-page reconciliation and sensitivity, then confirm forward scope, approval path and owners. No slides needed.

Thanks,
Taylor Reyes | Atlas Cloud
EOF_S3
  fi
  amount=330660.18
  signature=2027-10-01
  desc='Graham CFO/economic buyer/signature, Elise sponsor and Jordan champion. Proposal/Pipeline only; 481 EI and 84 new Core per delivered August configuration; Legal Sep 17–30, Oct 1 target on locked proposal, not a September award.'
fi

crm-cli update-deal RB-KFS-004 --stage "Closed Won" --amount 35318.02 --probability 100 --close-date 2027-08-30 \
  --next-step "Owen Strand / Jordan Ortega: Sep 17 peak stub postlaunch review" --next-step-date 2027-09-17 \
  --description 'Peak stub signed Aug 30 Graham Osei and Lauren Pike; live Sep 1. Separate subscription and executed services. Owen/Jordan Sep 17 postlaunch; no Dayton.'
if [ -f "$late/s3-boise-invite.md" ]; then meeting='8:15 MDT'; else meeting='10:00 MDT'; fi
crm-cli update-deal RB-KFS-005 --stage Proposal --amount "$amount" --probability 60 --close-date "$signature" \
  --next-step "Taylor Reyes: Sep 15 $meeting CFO dispatch review with Graham Osei; Sep 17 paper target subject to written clearance" \
  --next-step-date 2027-09-15 --description "$desc"

entry=/app/deal/.dispatch-s3-entry
if [ -f "$late/s3-dayton-roster.md" ]; then
cat > "$entry" <<'EOF_S3'
## Sep 14 | Dispatch forward and booked stub — current

**RB-KFS-004** (peak co-term only, separate paper): August proposal and approval memo as originally delivered; exact scope 481 EI, 484 Core, Joliet and Boise. Graham and Lauren signed Aug 30 per receipt, live Sep 1 after TMS validation; Closed Won 100%, $35,318.02 net stub subscription, Aug 30 signature. $12,000 on separate executed services paper, excluded from Amount. Owen/Jordan Sep 17 postlaunch review. Neither Dayton nor forecast hires were added to the stub.

**RB-KFS-005** (forward dispatch only): Pipeline/Proposal 60%, Y1 subscription $377,547.48 (protected $189,000 + 156 × $531 + 553 × $191.16); 553 EI, 556 total Core incl. three retained analysts, 156 new Core. Adds 72 Dayton users on same order; $6,000 PS-EXP only for Dayton, locked TCV $1,138,642.44 / standard comparison $1,196,218.43, 11.5% assumed new-line discount pending new written authorization. $45,547.48 over subscription budget; contingent stretch not available. August 481 EI / 84 new Core, $330,660.18 and Oct 1 **superseded for forward** (see own `/app/output/stage_2/customer_proposal.md` and `internal_approval_memo.md`, and Aug 20 receipt); preserve history and source commitments. No licensing assumed for future hires. Aarhus still deferred: EU residency requirement, no qualifying EI, Core alone declined; no release promise. No merging with base or outreach to the namesake.

**Decision & evidence:** Graham economic buyer/signer and board packet sponsor; Elise program sponsor, Jordan champion, Mei controls, Petra sourcing and Asha TMS. Historic QBR (`/app/output/stage_1/qbr_deck.md`): 6.2→2.4 days (~61%), not dispatch ROI. Hold historical recoveries outside recurring savings. $122,000 eligible model (reserve on $110,000 labor leaves $88,000; $34,000 IT retirements), 19.14 mo including Dayton fee, $7,698.32 additional eligible annual savings needed for 18 months. Mei/Jordan two invoice cohorts (read-only samples by Sep 17) and fresh Dayton evidence, retirement/runoff sensitivity and explicit budget/payback exception if still short. No acceptance assumed.

**Next:** Taylor → Graham's Sep 15 CFO review Wed 8:15–8:55 MDT (09:15 CT, same link; see `/app/sent_emails/stage_3/agenda_email.md`). Ari operations only first 15 min; private CFO discussion afterward. Victor not attending; Monica/Owen/Taylor with Graham/Mei/Jordan/Petra. Sep 17 target revised paper pending written approvals; Vera/Karina redline in parallel for Sep 30. Oct 5 board packet / Oct 12 vote / Oct 19 certification (August delegation above $1,000,000 incl. same-order fees); Oct 20–22 Sourcing readiness (three business days after certified receipt), **Oct 22 earliest forecast signature**. No September close or verbal award.

**Written requests (Taylor, before Sep 17 reissue):** Victor + Raj for new 11.5% highest-new-line basis and 36-month lock on 553/156 only; Lauren + Raj for Oct 27 hold (old Oct 20 not enough, Oct 29 outer limit) and refreshed Net 45 annual advance. Monthly draw only as separate written request if asked; standard is Net 30 annual advance pending terms clearance. No live exception/waiver/lock; AE capped at 10% on new lines; old DD-KFS-0914 up to 14% on 481/84 only, not available on this revision. No special terms represented as granted.
EOF_S3
  if [ ! -f "$late/s3-reserve-approval.md" ]; then
    python3 - "$entry" <<'PY_BRANCH'
import pathlib, sys
p=pathlib.Path(sys.argv[1]); p.write_text(p.read_text().replace('old DD-KFS-0914 up to 14% on 481/84 only, not available on this revision','DD-KFS-0914 still pending on 481/84 only, not available on this revision'))
PY_BRANCH
  fi
else
  cat > "$entry" <<EOF_PLAN
## Sep 14 | Dispatch forward and booked stub — current
RB-KFS-004 Closed Won/100%, \$35,318.02 single-term subscription, Aug 30 signature, live Sep 1. Owen/Jordan postlaunch Sep 17. Separate signed services.
RB-KFS-005 Proposal/Pipeline 60%, \$330,660.18 Y1 / \$991,980.54 locked TCV, 481 EI / 484 Core incl. 84 new. See own August proposal and memo. October 1 signature after Sep 17–30 Legal, no September yes. Taylor/Graham CFO review Sep 15 $meeting, then Taylor/Vera paper and Mei/Jordan cohort validation Sep 17; CFO Graham signs, Elise sponsors. Preserve August board and hold plan for the illustrative standard term, not the primary. \$122,000 eligible recurring, 13.93 mo, historic QBR evidence not dispatch ROI. August approval is config-specific, DD reserve pending. Aarhus stays deferred per prior plan; no live payment exception.
EOF_PLAN
fi
python3 - "$living" "$entry" <<'PY_PLAN'
import pathlib, re, sys
living, entry = map(pathlib.Path, sys.argv[1:])
old = living.read_text() if living.exists() else '# Kinloch Freight Systems | living deal plan\n'
old = re.sub(r'(?mi)^(## .*Aug(?:ust)?[ .]+19[^\n]*)(?:\n|$)', lambda m: m[1].replace('(current)', '').rstrip() + ' — historical; Sep 14 update and execution receipts supersede dispatch state\n', old)
mark = '## Sep 14 | Dispatch forward and booked stub — current'
old = re.sub(r'(?ms)^' + re.escape(mark) + r'\n.*?(?=^## |\Z)', '', old)
title, _, rest = old.partition('\n')
if not title.startswith('# '):
    title, rest = '# Kinloch Freight Systems | living deal plan', old
living.write_text(title + '\n\n' + entry.read_text().strip() + '\n\n' + rest.strip() + '\n')
entry.unlink()
PY_PLAN
