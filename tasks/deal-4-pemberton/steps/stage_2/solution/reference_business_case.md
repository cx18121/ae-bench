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
