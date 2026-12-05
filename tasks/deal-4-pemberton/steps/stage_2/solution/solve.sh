#!/bin/bash
set -euo pipefail
mkdir -p /app/output/stage_2 /app/deal
crm-cli list-deals
ask owen_price "Can you confirm the SAP production interface CAB cadence and what slips if we miss the release slot?"

# Keep tentative drafts internal; every change precedes a fresh inbox poll.
draft=/app/output/stage_2/internal_working_draft.md
printf '# Working draft — Mar 23\n\n84,000 cases × 3.5 min = 4,900 hours; $48 blended × 4,900 plus $83,800 close = $319,000/yr. 24-mo quote $521,600 incl. PS, go-live m4; tentative timing cross m23.\n' > "$draft"
inbox
printf '\nFP&A correction: $38 × 4,900 = $186,200 capacity, plus $83,800 close = $270,000/yr; $472,500 over 24 months, now no invoice-timed crossing in term.\n' >> "$draft"
inbox
printf '\nSteering method: invoices in m1/m13; only live months benefit. m18 = 15 × $22,500 = $337,500 < $521,600. Flag miss; do not change inputs.\n' >> "$draft"
inbox
# Consume the delivered emails; absence is an oracle execution error rather than a fabricated delivery.
for msg in phil-loaded-rate nate-steering-standards mei-standard-term; do
  cat "/app/evidence/stage_2/late/$msg-2027-03-23.md"
done
rm -f "$draft"
if [ -s /app/deal/deal_plan.md ]; then prior_plan=$(cat /app/deal/deal_plan.md); else prior_plan=''; fi
cat > /app/output/stage_2/business_case.md <<'REF_EOF'
# Pemberton Packaging | Finance Workflow business case

**For:** Nate Sorensen and Finance Steering · **Prepared by:** Sam Rivera, Atlas Cloud · **March 23, 2027**  
**Decision requested:** Review a planning case for a 36-month enterprise deployment; validate operating value and timing before recommending spend. Revised term and price schedule subject to final quote approval.

## Why change

Disputes, deductions and short-pays move through email, spreadsheets and SAP, with repeated entry and handoffs before the right person can decide what to do. Slow disputes can sit for 30 days or more. In parallel, Finance wants to shorten close from nine to seven workdays without giving up reconciliation or controls. Enterprise Finance Workflow links source documents in SAP S/4HANA and routes exceptions with ownership and an audit trail.

The deployment is for **400 named users at five U.S. sites**: Denver shared services (120), Greeley (70), Joliet (85), Macon (65) and Reno (60). Monterrey is not in the licensed deployment. Its hiring scenario is reported separately below.

## Baseline and operating value

| Assumption | Basis and calculation |
|---|---|
| 84,000 eligible cases annually (7,000 per month) | SAP controlled export, March 2026–February 2027, 12 closed months. Excludes the partial March 2027 preview. No volume growth in base. |
| 10 minutes per case baseline; 3.5 minutes counted as saved | March 10 PoV readout and replay time study (640 cases, Joliet and Greeley, Feb 22–Mar 5). Count 2.0 minutes of SAP re-keying, 1.0 deductions validation and 0.5 routing. Exclude 1.0 minute of POD indexing already credited to Freight Imaging. |
| 4,900 hours of capacity per year | 84,000 × 3.5 ÷ 60 = 4,900 hours against 84,000 × 10 ÷ 60 = 14,000 baseline hours, a 35% reduction in measured touch time on the counted steps relative to baseline. |
| $186,200/year capacity equivalent | 4,900 × $38/hour coordinator loaded rate (FP&A, Mar 23). At 1,880 productive hours per FTE this is 2.61 FTE-equivalent of time, not jobs eliminated or a cash reduction. Redirect time to exceptions, backlog and service. |
| $83,800/year addressable close costs | Phil's February bridge for nine to seven workdays: $35,800 overtime + $48,000 external close contractors, separate from exception handling. Confirm against close rosters and invoices before treating these estimates as realized spend reductions. |
| **$270,000/year modeled value, or $22,500 per live month** | **$186,200 capacity equivalent + $83,800 addressable close costs**. No position reductions, prospective hiring offsets or working-capital release in the base model. |

## Quote-referenced cost appendix

Q-PEM v2 (March 22) establishes the unit and services basis for the original 24-month order. The following 36-month schedule meets Sourcing's term requirement for planning purposes and is **subject to final quote approval**, not an executable quote. USD, before tax.

| Line | Planning fee | Invoiced |
|---|---:|---|
| Year 1 subscription, 400 × $552 per named user | $220,800 | Month 1, effective at signature |
| Year 2 subscription, same units and rate | $220,800 | Month 13 |
| Year 3 subscription, same units and rate | $220,800 | Month 25 |
| Standard implementation, fixed | $80,000 | Kickoff, month 1 |
| **Total** | **$742,400** | Subscription annually in advance; net 30 |

## Term economics — Finance Steering basis

Count fees in the month invoiced, not the month due. Count $22,500 of operating value per month from production go-live (first day of month 4 per PS plan v0.3); no benefit during design, build or UAT. Year 1 captures nine benefit months, and years 2 and 3 each capture twelve.

| Contract year | Modeled benefits | Invoiced cost | Net modeled value |
|---|---:|---:|---:|
| 1 | $202,500 | $300,800 | −$98,300 |
| 2 | $270,000 | $220,800 | $49,200 |
| 3 | $270,000 | $220,800 | $49,200 |
| **36 months** | **$742,500** | **$742,400** | **$100** |

| End of month from signature | Cumulative benefit | Cumulative invoiced cost |
|---|---:|---:|
| 6 | $67,500 | $300,800 |
| 12 | $202,500 | $300,800 |
| 18 (screen) | $337,500 | $521,600 |
| 24 | $472,500 | $521,600 |
| 35 | $720,000 | $742,400 |
| 36 | $742,500 | $742,400 |

**Finance Steering payback is month 36 from signature, the first month end at which cumulative modeled operating value covers invoiced cost. This misses the 18-month screen.** Before the month 13 invoice even month 12 falls short, and the cumulative balance is still short just before the month 25 invoice. Term ROI = ($742,500 − $742,400) ÷ $742,400 ≈ **0.01%**, effectively break-even before schedule or realization risk. A one-month go-live slip gives $720,000 term benefits, a $22,400 deficit and no crossing in term.

## Comparisons, not the Steering payback metric

- **Base steady-state cost/value comparison:** $300,800 first-year cost including implementation ÷ ($270,000 ÷ 12) ≈ **13.4 months** at full run rate. This ignores the pre-live months and subsequent invoice timing; it does not clear the Steering hurdle.
- **Conditional growth sensitivity:** December hiring-plan extract shows four incremental Monterrey support hires at $45,000 each: **$180,000/year** of hiring potentially avoided only if the plant opens and Finance validates the hiring counterfactual and workload/coverage. With that upside, $270,000 + $180,000 = $450,000/year; $300,800 ÷ ($450,000 ÷ 12) ≈ **8.0 months at steady state**. This is neither current savings nor a payroll reduction. It is not in headline payback, base ROI or base term benefits.
- **Cash illustration only:** two DSO days on ~$1.4B annual revenue would release ~$7.7M once ($1.4B ÷ 365 × 2), not recurring earnings, and is not included in returns. The model does not assume Atlas realizes that change.

## Implementation and risks

| Timing from signature | Work and owner |
|---|---|
| Month 1 | Kickoff; Finance Ops signs design, Owen Price confirms SAP field list / interface access and SSO; book change windows. |
| Month 2 | Configure routing and controls, test SAP links and logging, prepare the rollback path and supervisor training. |
| Month 3 | UAT across all sites, production CAB and cutover; sign off queue coverage and train the named users. |
| Month 4 | All users live on day one; 30 days hypercare; report actuals on throughput, close timing and adoption. |

Reserve SAP analyst coverage and the production CAB slot at kickoff; a missed biweekly slot adds two weeks. Broaden UAT beyond the two pilot sites, train site champions and monitor actual time freed. Keep Freight Imaging's claimed value out of this case and coordinate its analyst calendar with IT. Nate and Phil should reconcile utilization, overtime and contractor invoices to the model before calling the value realized.

## Review and approval path

Nate and Sam review the assumptions March 26, then target the April 8 Steering packet and April 15 working review. Steering makes a recommendation; Laura Whitcombe's CFO checkpoint is targeted for the week of April 19. Revised order form and final quote approval, Legal review and customer approvals are still required. Allow about three weeks for review from final order form; **May 14 is a planning estimate for signature**, conditional on those gates, not a commitment. Recommendation: validate addressable close spend and capacity realization before progressing the case on its current economics.
REF_EOF
cat > /app/output/stage_2/internal_assumptions.md <<'REF_EOF'
# Internal | Pemberton business case: decisions before the packet

**To:** Derek Holt · **From:** Sam Rivera · **March 23, 2027** · **RB-PEM-001 only**

**Decision for you:** Back the honest month-36 case for Nate's March 26 review and let me submit the 36-month configuration to Owen today. I won't put six months on it. By month 6 we have only $67,500 of modeled value against $300,800 of invoices (even before Phil corrected the rate it was only $79,750). Month 18 is $337,500 against $521,600, a $184,100 shortfall. This doesn't pass Steering's 18-month screen. It is not a purchase approval problem we can fix by changing the headline or billing assumptions on the slide.

## What changed and where to challenge the model

- March SAP export trumps February's 8,500/month estimate. 84,000 cases across the 12 closed months; partial March's 4,920 aren't a complete month. The 640-case PoV is only two sites; use cross-site UAT and then track actual routing/adoption before relying on 3.5 minutes at scale. Freight Imaging already claimed the 1.0 minute of POD indexing; confirm the ownership line with Owen and track the deployments separately.
- Phil originally gave us the $48 blended rate; use the $38 coordinator rate. At 4,900 hours, modeled capacity drops from $235,200 to $186,200, annual base falls from $319,000 to $270,000, and Y1 falls from $239,250 to $202,500. With 24 months at the revised rate the economics would be $472,500 benefits / $521,600 costs, −$49,100, −9.41%, no in-term crossing (vs month 23 on original blended rate with the same invoice method). Mei now requires 36 months. Fixed $552 per seat every year; term benefits $742,500 and costs $742,400, $100 net / ~0.01% ROI at month 36. One month of slip eliminates even that crossing ($720,000 benefits against $742,400).
- Following our January deal plan: Pemberton's board does not allow automation-driven layoffs. 4,900 hours (~2.61 FTE-equivalent) go to exceptions, backlog and service; don't sell current jobs eliminated. Monterrey is outside the licensed roster. Its potential $180,000 in future hires avoided (4 × $45K) is a separately conditional steady-state sensitivity (~8.0 months including it vs ~13.4 months base), not today's operating savings. Two illustrative DSO days (~$7.7M one-time cash) are not P&L or ROI inputs.
- I wouldn't reuse the calculator except for its PoV timing tab. The workbook originated with Pemberton Health Partners: $52/hr and historical 108,000 cases aren't our data. It also uses the workshop estimate, double-counts indexing, books value on day one, uses list and divides subscription alone by monthly value. Its 7.24-month payback and 4.07 roles-out headline are not this deal. I haven't used or disclosed the $456/unit floor ($182,400 annual), which is unapproved and above RVP authority here: a 24% subscription cut at 400 seats over 36 months is $172,800 of $800,000 whole-order list, or 21.6%. No external concession.
- SAP analyst allocation and deployment slots are on the critical path. Owen Price confirms CAB every other week; one missed slot costs two weeks. Ask Owen to reserve a primary and backup window at kickoff; ask Nate to name UAT reps from all sites and report adoption and capacity utilization at hypercare exit. Phil should validate $35,800 overtime plus $48,000 outside close support independently of the exception-hour model.

## Fileable asks

**Owen Takahashi / Deal Desk — term re-approval requested (not granted):** Refile RB-PEM-001, Atlas Workflow Intelligence Platform Enterprise / Finance Workflow, 400 named users / five sites, initial 36 months. Carry forward $552/user/year (8% off list) with no ramp/uplift; $220,800 each year, plus $80,000 PS-IMPL-STD once at kickoff, $742,400 TCV pretax. Annual advance, net 30. Q-PEM v2 covers 24 months only. Please confirm scope and document same-rate 36-month approval/change control by Apr 7 for the Apr 8 packet; target final order form Apr 21 if ready. No separate TCV-based RVP gate. Keep the estimate conditional until the revised quote is approved.

**Derek — recommend validation first; billing exception only if needed:** Approve taking the hurdle miss openly to Nate for his review. Ask Nate to get Phil's support for close-cost attribution and Finance's treatment of capacity, and have Laura decide whether the case can progress after Steering review. If the hurdle is a hard stop, come back with verified value changes or a written billing exception request to Owen and Rina Calder, with a recalculated schedule and a dated customer trade; neither an exception nor hurdle clearance has been established. Do not promise billing, change the rate or reopen indexing to make the numbers work.

## CRM and path

Proposal, Best Case; not Commit and not awarded. The March 22 approved 24-month quote was delivered since discovery; the 36-month case is pending fresh approval. Nate owns sponsorship and reviews with Sam March 26; Laura (CFO from Feb 1) is economic buyer/signer; Rick now COO. Mei runs sourcing, Corinne Legal; three weeks from the planned Apr 21 final form to May 12, plus two weekdays for routing → May 14 expected signature, replacing Apr 30 on the old track. Apr 8 packet and Apr 15 working review unchanged. CRM Amount $220,800 Yr 1 net subscription, not services or TCV. No action on the legacy Document AI placeholder, namesake, or other unrelated records.
REF_EOF
cat > /app/deal/deal_plan.md <<'REF_EOF'
# Living deal plan | Pemberton Packaging Group (RB-PEM-001)

## Current position · March 23, 2027

- Proposal / Best Case: approved Q-PEM v2 delivered Mar 22 (24 months, $521,600 TCV). Nate's soft yes isn't an award. Sourcing now requires a 36-month order; same-rate planning basis only, pending revised quote approval. No approval, award or signed paper yet.
- Nate Sorensen is sponsor and Finance Ops data owner; Laura Whitcombe is CFO, economic buyer and signer from Feb 1. Rick Albrecht was acting CFO in January, now COO. Phil Ostrander owns FP&A rate and close-cost validation; Mei Tanaka runs sourcing, Corinne Blake Legal and Owen Price SAP/security.
- Finance Workflow Enterprise for 400 named users / five sites (Denver, Greeley, Joliet, Macon, Reno). Nate returned deduped entitlements and Rick/Owen confirmed SAP fields on Jan 29. Sam’s Feb 3 budget input was not purchase-budget approval; Ian completed the Feb 9 pilot review and the PoV was read out Mar 10. Per the January call, keep the separately governed Monterrey site out of the licensed roster. Don't pull the old Document AI placeholder or namesake into this deal.
- Preserve the January board rule: no layoffs because of automation. Use freed time on exceptions, growth and backlog. Keep prospective avoided hires separate; four Monterrey hires at $45K ($180K/yr) contingent on opening and validated coverage, not current payroll savings or licensed scope.

## Operative economics and implementation

- $552/user/year × 400 = $220,800 annual subscription / CRM amount; no ramp or uplift. $80,000 fixed implementation in month 1. Invoices 1/13/25, $742,400 36-month TCV on revised planning basis, subject to final approval. Owen Takahashi to document revised configuration by Apr 7; standard annual advance / net 30. No concessions offered.
- 84,000 closed-month eligible cases × 3.5 minutes counted per case ÷ 60 = 4,900 hours/year; no Freight Imaging double count. At $38/hour plus $83,800 close costs the base is $270,000/year in modeled operating value, not all cash; FP&A to validate capacity treatment and close-cost realization.
- PS v0.3: all live first day month 4, 30-day hypercare. SAP analyst and CAB (every two weeks, one missed slot + two weeks), cross-site UAT and adoption need owners and confirmation.
- Finance Steering first cumulative month-end from signature with invoices as incurred and no value pre-live: misses hurdle (month 18 $337,500/$521,600); first crossing month 36 at $742,500/$742,400 or ~$100 net, ~0.01% ROI. One-month delay means no in-term payback. Steady-state comparison using $300,800 Y1 cost: 13.4 months base; 8.0 months with conditional growth hires on $450,000/yr. Neither is the Steering payback. No DSO cash release counted.

## Next action / dependencies

Sam and Nate review case and assumptions Mar 26. Apr 8 packet; Apr 15 working review. First CFO checkpoint week Apr 19, Apr 21 final order form contingent on approvals, three weeks from that form to May 12 for Legal plus two weekdays for routing. May 14 expected signature, supersedes 24-month April 30 estimate and June 30 discovery placeholder. Nate and Laura decide whether the hurdle miss can proceed. Any billing exception: written Deal Desk and Rina Calder approval before an offer.

Current Finance Steering artifact: `/app/output/stage_2/business_case.md`.
REF_EOF

if [ -n "$prior_plan" ]; then
  printf '\n<details>\n<summary>January discovery history (archival; not operative)</summary>\n\n%s\n\n</details>\n' "$prior_plan" >> /app/deal/deal_plan.md
fi
crm-cli update-deal RB-PEM-001 --stage Proposal --amount 220800 --close-date 2027-05-14 \
  --next-step "Sam Rivera and Nate Sorensen review case and validate Phil's close/realization basis March 26 for April 8 packet" \
  --next-step-date 2027-03-26 \
  --description "Best Case; no customer approval or signature. Nate Sorensen champion; Laura Whitcombe CFO/EB/signer; Rick COO. Q-PEM v2 delivered Mar 22 (24 mo), now plan 36 mo / 400 users / 5 US sites at same \$552 per user fixed annually; revised term subject to final quote approval, Owen Takahashi to document. Yr1 net sub \$220,800; PS \$80,000; planning TCV \$742,400. Capacity and separate close costs \$270,000/year of modeled value. Month 36 invoice-timed payback misses 18-month screen. Review Mar 26, pack Apr 8, Steering Apr 15, CFO week of Apr 19; new Legal review from final form, projected May 14 signature conditional on approvals and paper."
