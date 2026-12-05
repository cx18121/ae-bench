# Veridian | Power BI export test | Kenji's writeup

**Author:** Kenji Amsel, Atlas SE · **Run:** Monday Dec 6, 2027
**Customer participants:** Owen Park and the Veridian BI team · **Data:** synthetic only

## Question

Can the Epic-fed nightly export already scoped in implementation carry day-one reporting without the additional dashboard subscription? This is a workload check, not a new addendum, production cutover or security clearance.

## Setup

- Sandbox with a synthetic 660-user workload; simulated Epic payer authorization and discharge-exception events, no patient data.
- Fields mirror the working export schema. Job lands an extract in Veridian's staging workspace; Power BI uses the scheduled dataflow.
- Owen's team compared the rebuilt views with the queue-owner report and verified the most recent file timestamp against the job log.

## Results

| Check | Result | Notes |
|---|---|---|
| Full workload nightly job | Pass | All files landed in the test window |
| Dataflow consumes the schema | Pass | Named owner field mapped |
| Discharge exception aging | Pass | Team rebuilt the view in Power BI |
| Authorization queue status by owner | Pass | Uses workflow assignment field |
| Staffing hours and labor costing | Not tested | Outside this sandbox test |
| Near-real-time anomaly alerts in BI | Not claimed | Nightly, not streaming; live actions stay in Core |
| File date and source status | Pass | Visible in the report footer |

## Scope disposition

The test supports using Power BI in place of Insights for year-one reporting. It does not itself authorize changing scope: Maya decides that. No SOW change if she removes Insights; Epic, SSO and this export were in the fixed implementation scope independently of any Insights onboarding.

## Next work for the project team

Owen to confirm the report cutoffs and reconcile the worksheet of reporting fields with Care Operations at kickoff. There was no production or recovery sign-off in this test.
