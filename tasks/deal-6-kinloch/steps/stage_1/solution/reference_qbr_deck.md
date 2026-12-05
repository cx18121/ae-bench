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
