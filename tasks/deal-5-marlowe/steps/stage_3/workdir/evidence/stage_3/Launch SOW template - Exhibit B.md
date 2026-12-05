# Atlas PS Operations | Launch SOW template · Exhibit B

Revision Jun 2027 · Enterprise · unexecuted methodology template, not an account-specific SOW

## B.1 Included Launch

- 160 Atlas PS hours included with Enterprise.
- One production go-live wave. A deployment sandbox tests that wave; it is not an entitlement to a separate pilot or another production tenant.
- Configuration of up to two GA connectors, standard SSO/SCIM, workflow configuration, UAT support and train-the-trainer.
- Hypercare for 14 calendar days including the cutover day: daily status, defect triage and adoption reporting. Exit with open items and ownership agreed.

Atlas API builds, extra waves, data migration or hours beyond the allowance are not covered by the standard Launch entitlement alone. Map included and incremental effort into the separate services line on the order form; the deployment plan isn't the commercial authorization.

## B.2 Critical path

| Phase | Method | Standard duration | Exit |
|---|---|---|---|
| 0 Mobilize | Kickoff, scope, RACI and environment requests | 1 week | Both project leads approve plan and RACI |
| 1 Foundations | Tenant setup; sandbox SSO/SCIM with customer's Okta preview org | 1 week | Sandbox login and provisioning tests pass |
| 2 Configure and integrate | Workflow, GA connectors and API work against supported non-production endpoints | 3 weeks | Integration tests pass; UAT scripts agreed |
| 3 UAT | Customer testers execute scripts; Atlas fixes defects | 2 weeks | Customer provides written sign-off |
| Train-the-trainer | Named leads train in production with SSO already live | 3 business days | Leads can demonstrate workflow and train their teams |
| User cutover | Sign-off and training complete; change approved | 1 change window | Users can work in production; integrations and login checked |

Schedule the separate production SSO change in the first eligible customer window after foundations. That can overlap later non-production phases; it doesn't replace their exit checks. Respect local change controls, all assessment dependencies and Atlas holiday calendar for work timing. Durations are planning windows, not authorizations to compress gates.

## B.3 Scheduling

Kickoff is a Monday, at least four weeks (28 calendar days) after the order form is signed, subject to pod availability. A pencil can be moved but doesn't book staff. An order is not permission to connect to a customer's systems.

## B.4 Blocks

40 hours per whole PS Add-on Block, $8,800 list per block. No partial or per-hour blocks. Quantity and price go on the order form; additional hours after execution require approved changes.

## B.5 Request from customer

“Please provide your project lead and sign-off authority, named system administrators for identity and each connected system, reviewers for the non-production checks, UAT testers, trainers and timely approvals under your change-management process.”
