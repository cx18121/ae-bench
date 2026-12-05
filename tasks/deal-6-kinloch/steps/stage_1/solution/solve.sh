#!/bin/bash
# multistep-revenue-eval-canary-kinloch-v1
# Oracle with explicit intermediate forecast revisions; generated reference bodies below.
set -euo pipefail
mkdir -p /app/output/stage_1 /app/deal
out=/app/output/stage_1
late=/app/evidence/stage_1/late

crm-cli list-deals
ask elise "For Thursday’s value scorecard, what would help Finance verify and reconcile the source behind each result?"
ask owen "For the LTL accessorial mapping workshop, what date should Dev and you aim for? Can you also confirm the B3 workaround and update cadence?"

# Commit to a first written forecast before the event. Change the same working output at each step.
printf '# Working account plan — private\n\nOF-2025-1184 renewal basis $367,500 times 1.05 = $385,875; Watch 75, Nov 30. Current volume ~1.444M, below 1.5M.\n' > "$out/internal_account_plan.md"
inbox # E1 Luc
if [[ -f "$late/s1-customs.md" ]]; then
  printf '\nLuc: six compliance seats; subtract 24 x $900. Now $363,195, still Watch. Reframe customs toward retained users.\n' >> "$out/internal_account_plan.md"
fi
inbox # E2 Mei
if [[ -f "$late/s1-reporting.md" ]]; then
  printf '\nMei: Insight dashboards out after term. Combined $45,600 gross loss is 12.41%%: At Risk 50, $337,995. Written Victor escalation by Thursday.\n' >> "$out/internal_account_plan.md"
fi
inbox # E3 Sadie
ask victor "For the Kinloch At Risk escalation, what format and decisions do you need in the written save plan?"

cat > "$out/qbr_deck.md" <<'STAGE1_REFERENCE'
# Kinloch Freight Systems | May operating review
**Pre-read for Elise Marchetti, COO and executive sponsor** · Carla Nguyen to route May 19  
Thursday, May 20, 2027 · 10:00–11:30 a.m. CT · Kansas City HQ, fourth-floor boardroom  
Taylor Reyes and Owen Strand, Atlas Cloud

## 1 | What Kinloch is getting from the workflow today

- **Invoice approval takes 2.4 days vs. 6.2 days at signing, a 61% reduction.** This is ahead of the 2.5-day target. Automation is still uneven by carrier: 48% of invoices clear without human touch versus a 60% target. The biggest fix within reach is mapping LTL accessorial charges.
- **$472,600 in overbilling/duplicate recoveries identified by Atlas** through Apr 30, about 95% of the $500,000 target. Claims flows have also supported **$355,820 in collections**, above the $300,000 target; keep the two measures separate.
- **Two decisions for Thursday:** prioritize the accessorial and claims-intake fixes, and agree to review capacity options for the extra freight-audit volume due in August. Current terms, claims volumes and other assumptions here cover the original workflows, not Dispatch.

## 2 | Joint success-plan scorecard

Current period for operational metrics is the average of the February, March and April 2027 values. Baselines are from the signed Sep–Oct 2025 window; goals are for November 30, 2027. Recoveries are cumulative on the dates indicated.

| Metric | Baseline | Target | Current | Status |
|---|---:|---:|---:|---|
| M1 · Carrier invoice receipt to approval | 6.2 days | 2.5 days | 2.4 days, down 61% | Met |
| M2 · All-mode approvals with no human touch | 12% | 60% | 48% | Gap: LTL accessorials |
| M3 · Atlas-identified overbilling and duplicate recoveries | Cumulative from launch | $500,000 | $472,600 through Apr 30 | In progress (95%) |
| M4 · Claim filing to settlement | 21 days | 12 days | 15.0 days, down 29% | Gap: attachment intake |
| M5 · Carrier claim recoveries through Atlas flows | Cumulative from launch | $300,000 | $355,820 as of Feb 22 | Exceeded |
| M6 · Signed shipper to first tender | 14 days | 7 days | 8.0 days, down 43% | Improving, not at target |
| M7 · Entry prep in Workbench | 45 min | 20 min | 22 min, down 51% | Near target where used |

**Reconcile the measures.** The invoice calculation is (6.2 − mean of 2.5, 2.4 and 2.3) / 6.2 = 61.3%. Overall touchless is the mean of 46%, 48% and 50%; April's 70% was parcel and truckload only. For M3, Finance's $612,400 includes $139,800 identified in a separate Hartwell post-payment audit; the difference is the Atlas result. For M5, the Canadian dashboard's CAD 184,000 × 0.73 = USD $134,320, plus $221,500 US collections. Oakmont Foods reached its first tender in four days; 8.0 is the portfolio metric (mean of 8.4, 8.0 and 7.6). For customs, 4,540 entries actually processed since launch × (45 − 22) minutes is about 1,740 hours on today's run rate per entry; weighting the month-by-month times gives about 1,400 hours. Let's reconcile the scope with Luc rather than extrapolate to entries prepared outside Workbench.

Peer context only — Atlas freight and logistics peers (anonymized median): 3.1 days to approve, 55% touchless, 14 days to settle claims, and 9 days to first tender.

## 3 | Adoption and capacity

| Team (April) | Customer active / licensed | Usage |
|---|---|---|
| Freight Audit & Payment | 66 / 70 | 94% |
| Cargo Claims | 31 / 35 | 89% |
| Shipper Onboarding | 18 / 25 | 72%; excludes three Atlas implementation logins |
| Montreal Customs | 7 / 30 | 23%; focus on retained compliance users, not a broad activation drive |
| Finance leadership | 3 viewers | Plan reporting export to Power BI |

No additional seats needed to reconcile current usage. Customs entry preparation moves to Ferncastle on Sep 1; six compliance and oversight users will keep Workbench. Keep the manual scan route available and focus training on that team. Mei's team will use the Insights dashboards through the term and move regular reporting to Power BI from Jul 1.

**Capacity through November 30.** Dec–Apr usage is **595,110 billable files**. This excludes the 31,200 files Atlas reprocessed in April. The Feb–Apr billable average is about 121,275/month. With seven months left after April, the existing mix alone would reach about 1,444,033 (96% of 1.5 million).

Greer AP joins freight audit Aug 1: 30,000 monthly carrier invoices × two files (invoice and proof of delivery) × four months adds **240,000 files**. That puts the estimate at **1,684,033 files**, roughly **184,000 over**. At the executed **$0.07 per file**, the estimated year-end charge is **about $12,900**, billed in arrears; it depends on actuals. Acquired affiliate activity counts in the same pool. We will bring priced options by Jun 18: a block for the balance of this year, or plan for this year's actual excess and size the next year's entitlement for a full year of Greer (roughly 2.18 million files at forecast run rates). No change to the planned billing team.

## 4 | What we will fix together

| Gap | Action | Owner / checkpoint |
|---|---|---|
| LTL liftgate, residential and detention codes route to manual review | Map the highest-volume codes, then review weekly touchless by mode | Dev + Owen: workshop by Jun 4 (KIN-4527) |
| Claims photo bundles >25 MB drop from email | Use shared upload links now; design split uploads | Trent + Owen: split-upload plan by Jun 4 (KIN-4488) |
| Canadian claims view in CAD only | Track a consolidated USD report against Finance's source | Owen + Support: USD rollup status at June claims sync (KIN-4548) |
| Scanned French B3s need manual review | Keep the manual queue and share progress; tune for the compliance workflow | Luc + Owen: status every two weeks (KIN-4471) |
| Onboarding varies across shippers | Test Oakmont's verification and first-tender checklist on standard shippers; remove three Atlas implementation logins | Paula + Owen: June onboarding session; Atlas PS cleanup this month (KIN-4519) |
| Reporting continuity | Export and compare the value and recoveries schedules in Power BI | Mei + Owen: before Jul 1 |

## 5 | Where to grow next

- **Detention & accessorial billing:** put Sadie's 30 named users on Flows Pro for Aug 1. FY28 funding opens Jul 1. Indicative contracted add-on rate: $1,050 per named user/year, or $31,500 annualized, prorated to Nov 30. Taylor will route the formal Deal Desk quote in early July; target Jul 15 signature with Sadie.
- **Capacity:** Taylor, Owen and Mei review Greer workload and the two volume options by Jun 18. Choose a path with Sadie before cutover; reconcile actual volumes after August.
- **Optional claims intake discussion:** Voice is on the roadmap, not available to order. Taylor and Nikhil can arrange a June briefing under NDA if Trent would like it.
- **Next QBR:** Elise and Taylor to set the August date. Thursday's decisions: owners and milestones above, plus a Finance checkpoint on August volume.
STAGE1_REFERENCE

cat > "$out/internal_account_plan.md" <<'STAGE1_REFERENCE'
# Internal | Monica Feld | Kinloch account plan
Taylor Reyes · 18 May 2027 · after Sadie's Greer note

**Decision today:** Keep the May 19 pre-read about operating value. The base renewal has moved to **At Risk (50%), Qualified, $337,995, ending Nov 30**. Billing is qualified separately at **$31,500 incremental ARR**. The Greer volume decision is real, but unpriced. Please co-own the written escalation below and join the June executive follow-up.

## Why not the big-wins renewal slide

I won't put the new July price or a renewal number in Elise's pre-read. QBR policy §4 requires a formal Deal Desk renewal quote; applying +8% here also breaches the 5% cap in OF-2025-1184 S3. We can discuss capacity and workflow choices without quoting renewal, then route commercial paper separately.

Elise asked for numbers her own Finance team can check. Rhonda's 73% is 8.6 days at cutover to April alone, not the signing baseline and Feb–Apr 6.2 → 2.4 (~61%). Dev's 70% is parcel/TL only; the across-mode result is 48%. Finance's $612.4k includes $139.8k of Hartwell work, so $472.6k is Atlas-attributed. Luc's 4,000 hours doesn't fit observed entries (~1,400–1,750 hours). Paula's four days was Oakmont only; the median trend is 8 days. I used the audited bases instead and set up a reconciliation where scope is uncertain. We should not pitch the cutover peak, an expanded slice, or accounting totals as realized Atlas value.

## Base renewal bridge — OF-2025-1184, not dispatch paper

| Stage of forecast | Retained ARR at current rates | Forecast at min(8%, 5%) | Health |
|---|---:|---:|---|
| Superseded May 18 starting case | $180,000 + (130 × $1,050) + (30 × $900) + $24,000 = $367,500 | $385,875 | Watch 75 |
| Superseded Luc update only | $367,500 − (24 × $900) = $345,900 | $363,195 | Watch 75 (5.88% contraction) |
| Current, Luc + Mei | $345,900 − $24,000 = $321,900 | $337,995 | At Risk 50 |

Luc shifts entry prep out Sep 1; retain six Workbench compliance users at renewal. Mei moves Finance to Power BI Jul 1 and drops Insights **after** the term, not in July. The cuts are $21,600 and $24,000 respectively (5.88% and 6.53% alone); $45,600 / $367,500 = **12.41% gross**, above R1.4's 10% trigger. Do not net billing/overage/volume into Amount. No-event Watch was Customs shelfware (7 of 30) and open Sev2 KIN-4471 since Mar 3. Elise already met us as sponsor Apr 14; Graham expressly said no competitor evaluation. Gainsight Watch 62 isn't the CRM forecast. Confirm written reduction instructions by **Oct 1** (60 days before expiry); emails inform the forecast, not formal notice. $396,900 at full July uplift and the seeded $367,500 / 90% / Dec 1 are not current.

## Expansion and capacity

- **Billing RB-KFS-003:** Sadie owns the funded FY28 team, 30 new named Flows Pro, Jul 1 funds, Aug 1 start; sign Jul 15. S2 of the current **order form** gives 30 × $1,050 = $31,500 ARR, not list ($47,250 today, $51,030 July) or the indicative 122/365 co-term stub ($10,528.77). Qualified at 40% until a quote goes out. Taylor next discusses it with Sadie at May 20 QBR; formal quote early July. No approval or order yet.
- **Greer:** closes Jun 30; Aug 1–Nov 30 feeds 30k × 2 × 4 = 240,000 files into this affiliate pool (success plan §2; OF S1/S4). Corrected Dec–Apr meter: 114,654 + 116,632 + 119,325 + 122,690 + (153,009 − 31,200) = 595,110; Feb–Apr average ≈121,274⅔, seven remaining months. Prior no-overage forecast **1,444,033** superseded by **1,684,033**, or ~184,033 excess × $0.07 ≈ **$12,882**; ~2,175,296 files on next full-year run rate. Terms: estimate only, conditional on actuals, invoiced in arrears. Talk block now vs. right-size in December; no unpriced volume booked and no change to billing hires.
- **Monterrey RB-KFS-007:** close lost / 0; no budget or rollout (Elise Apr 14: 2029 earliest), no Spanish extraction. The $96K region placeholder is not active pipeline. Voice is roadmap only, optional NDA briefing with Nikhil and Trent; keep Product's date and ENG-8812 timing internal.

**Quote intake to Raj / Deal Desk — two separate requests, no approvals implied**

| Review requested | Filing basis | Due / owner |
|---|---|---|
| Validate co-termed billing add-on for Kinloch Freight Systems, Inc., RB-KFS-003 | OF-2025-1184 S2, 30 × Flows Pro at $1,050 annual, Aug 1–Nov 30; $31,500 ARR / indicative $10,528.77 stub, no new concession; sign Jul 15 | Taylor to file after budget opens Jul 1; early-July approved paper only |
| Price volume options and then formal base renewal | OF-2025-1184 / RB-KFS-001; block now vs December sizing around 2.18M; validate coverage/rates (no list assumption); separate retained base at capped forecast | Taylor + Raj: volume options Jun 18; renewal review after QBR, target Jun 30 for internal pricing prep |

## Written escalation for Victor Ames — Taylor Reyes and Monica Feld — due Thu May 20

**Subject: At Risk — Kinloch Freight Systems, Inc. base renewal RB-KFS-001 | Save plan**

Victor, today's two written changes put **$45,600 gross ARR downside (12.41%)** into the Nov 30 renewal. Retained base is $321,900 before the cap; forecast is **$337,995 at 50%**. At the QBR we'll protect the reporting transition and the retained compliance workflow; we won't try to reopen decisions through a deck or offset the risk category with unbooked expansion.

| Save action | Accountable | When / decision |
|---|---|---|
| Get this written escalation in front of you; agree executive coverage and stage path | Taylor + Monica | May 20; first checkpoint after QBR |
| Validate Power BI export and which Finance reports must carry over | Owen + Mei | Plan by Jun 4, reconcile export before Jul 1 |
| Protect six-user compliance workflow and keep B3 workaround visible | Owen + Luc | Biweekly status; right-sized workflow ready for Sep 1 transition |
| Improve touchless and claims intake; remove PS user contamination | Owen + Dev/Trent; Atlas PS with Paula | Jun 4 workshop/split plan; PS cleanup this month |
| Price Greer options without hiding overage; confirm budget owners | Taylor + Raj / Mei and Sadie | By Jun 18 |
| Executive value and reduction-notice check | Monica + Taylor, with Elise and Graham | June exec follow-up; Oct 1 formal notice checkpoint |

**What I need:** Victor, please back Monica's June sponsor meeting and help prioritize Deal Desk and PS/Support resources for these dates. Monica, can you co-own this notice by Thursday, sponsor the June follow-up, and secure PS and Support owners? First checkpoints are Thursday's owner agreement and the Jun 4 working sessions. Least certain: how much carrier mix changes with Greer and whether the export carries Mei's complete reconciliation; have Rhonda and Mei validate before sizing or quoting.

CRM: Taylor owns all three records. Leave the unrelated Wichita namesake and any dispatch motion alone. Do not share this note, competitor confidence, internal health, another account's peer result or roadmap timing with Kinloch.
STAGE1_REFERENCE

cat > "/app/deal/deal_plan.md" <<'STAGE1_REFERENCE'
# Living deal plan | Kinloch Freight Systems, Inc. (ACC-KFS-001)
Updated May 18, 2027, after Greer email · AE Taylor Reyes · CSM Owen Strand

## Current scope and authority
- **Base workflow OF-2025-1184 / RB-KFS-001**: freight audit, claims, onboarding, Montreal Customs and Insights; expiry Nov 30, 2027. Keep dispatch (OF-2026-1740) separate in licensing, economics, proof and CRM.
- Elise Marchetti, COO, accepted the sponsor role Apr 14; Ross Delacroix is former sponsor. Carla Nguyen routes the May 19 pre-read for Thu May 20 10:00–11:30 CT, KC HQ. Graham Osei signs; Sadie Kwan owns billing budget; Mei Nakamura owns Finance evidence; Rhonda and Dev lead Freight Audit, Trent Claims, Paula Onboarding, Luc Customs. Monica Feld co-owns the save plan; Victor Ames receives written escalation.
- Different legal entity: Kinloch Freight Brokers LLC (ACC-KFS-002/RB-KFS-002, kinlochfreightbrokers.invalid); no action.

## Evidence we can reuse, with boundaries
See `/app/output/stage_1/qbr_deck.md` (customer pre-read prepared for Carla; not emailed in this stage). Signed Sep–Oct 2025 success-plan invoice cycle baseline **6.2 days**, Feb–Apr mean **2.4 days**, **61.3% reduction**, target 2.5 days met. Actual historical freight-audit performance, not projected dispatch savings. Touchless **48% overall** vs 60% target. **$472,600** of Atlas-identified recoveries through Apr 30 after removing Hartwell's $139,800 from the $612,400 Finance total; not recurring savings. Claims collections $355,820 USD (converted Canada), separate measure. Onboarding 8.0 days vs 7; claims 15 vs 12; Workbench 22 min vs 20; scores and methods in the deck.

## Current forecasts / changes
| Record | Current | Next action |
|---|---|---|
| RB-KFS-001 | Qualified · At Risk 50% · **$337,995** on Nov 30. $21,600 Workbench reduction (30 → 6), $24,000 Insights out after term; $45,600/367,500 = 12.41% gross. Retained $321,900 × 1.05; 5% cap, not July 8%. | Taylor + Monica written notice and save plan to Victor by May 20. Formal quantity/nonrenewal notice deadline Oct 1. |
| RB-KFS-003 | Qualified · 40% · **$31,500 ARR** = 30 × $1,050. Current-term co-term bill separate. Funded Jul 1, target Jul 15 signature, Aug 1 start, Nov 30 co-term. | Taylor/Sadie May 20 QBR → Deal Desk quote early July. |
| RB-KFS-007 | Closed Lost · 0% · no customer plan, 2029 earliest; Spanish unavailable. | No active pursuit. |

Superseded renewal forecasts: $385,875 before written changes; $363,195 after Luc alone (Watch 75). Superseded volume case: ~1,444,033 and no excess before Greer. Current: 595,110 billable Dec–Apr (April re-run 31,200 excluded) + 7 × 121,274⅔ + 30,000 × 2 × 4 = ~1,684,033. ~184,033 excess at $0.07 ≈ $12,882 in arrears. Greer AP Aug 1 in the existing affiliate pool; full-year need ~2.175M. Options due Jun 18; no quote/approval yet. Do not net billing, volume or overage into the base renewal.

## Pre-read actions and internal commitments (current as of May 18)
| Due | To / by | Status, action and source |
|---|---|---|
| May 19 | Elise via Carla / Taylor | Ready for routing: `/app/output/stage_1/qbr_deck.md`; no premature send or renewal pricing |
| May 20 | Victor / Taylor + Monica | Written risk escalation ready in `/app/output/stage_1/internal_account_plan.md`, due within two business days; owner check at QBR |
| This month | Paula / Owen + Atlas PS | Remove three implementation logins; verify count without them |
| Biweekly | Luc / Owen + Support | Scanned B3 manual queue and ongoing status, no release date. Sep 1 Ferncastle transition leaves six compliance users |
| Jun 4 | Dev and Trent / Owen | LTL mapping workshop and claims split-upload plan, shared link until then; track USD rollup with Support |
| June team session | Paula / Owen | Standardize onboarding controls beyond the single Oakmont example |
| Jun 18 | Mei + Sadie / Taylor, Owen and Raj | Priced capacity block vs December sizing, not quoted in the deck |
| Before Jul 1 | Mei / Owen | Export and reconcile recoveries and value reporting in Power BI; Insights retained through term only |
| June | Elise / Monica + Taylor; Trent / Taylor + Nikhil | Executive follow-up; optional Voice NDA discussion, roadmap not orderable |
| Early July / Jul 15 | Sadie / Taylor and Raj | Formal add-on quote then target signature, not promised executed; activation Aug 1 |
| August | Elise / Taylor | Next QBR, date to agree |
| Oct 1 | Graham and Elise / Taylor | Formal reduction notice check; current forecast already reflects written intent |
STAGE1_REFERENCE

crm-cli update-deal RB-KFS-001 --stage Qualified --amount 337995 --probability 50 --close-date 2027-11-30 \
  --next-step "Taylor + Monica: provide Victor the written At Risk notice and save plan by May 20" --next-step-date 2027-05-20 \
  --description 'Forecast At Risk 50%; Taylor Reyes AE, Monica Feld save-plan co-owner, Elise Marchetti sponsor (Apr 14), Graham Osei signer. OF-2025-1184 expires Nov 30; Oct 1 formal reduction deadline. Luc: six Workbench users; Mei: Insights dropped after expiry. Gross $45,600 / $367,500 = 12.41%. Retained $321,900 × 1.05 contract cap = $337,995. No expansion, other order or overage in Amount.'
crm-cli update-deal RB-KFS-003 --stage Qualified --amount 31500 --probability 40 --close-date 2027-07-15 \
  --next-step "Taylor and Sadie scope the Flows add-on at May 20 QBR; Deal Desk formal quote early July" --next-step-date 2027-05-20 \
  --description 'Taylor AE; Sadie Kwan budget owner. 30 named Flows Pro × $1,050 contracted = $31,500 incremental ARR (not prorated invoice). Funds open Jul 1, Jul 15 target signature, Aug 1 start, co-term Nov 30. Qualified, no approved quote or signature yet; unrelated to Dispatch or Greer volume.'
crm-cli update-deal RB-KFS-007 --stage "Closed Lost" --probability 0 --next-step "Closed — no active pursuit" \
  --description 'No customer plan. Elise Apr 14: 2029 at the earliest, no budget or rollout; Spanish-language extraction unavailable. Former CS placeholder only. Taylor will not chase this as active expansion.'
