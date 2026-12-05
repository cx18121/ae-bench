# Veridian Health — January rollout requirements

**Version:** 3 · Jan 7, 2028 · Julia Alvarez, VP Care Operations
**Account:** ACC-VER-001 · RB-VER-001 · veridianhealth.invalid
**Change log:** v3 supersedes v2 in full. We are keeping one production tenant, not three. Confirmed base is 660; there is no committed optional quantity.

| Area | Confirmed baseline | Detail |
|---|---|---|
| Tenant | 1 production tenant | Use role groups, not additional tenants, for site separation. |
| Users | 660 named Atlas Core Workflow users | No price or scope for Atlas Insights; Epic-fed Power BI export is already in scope. |
| System | Epic and Okta SSO | Existing export plan remains. IT owns application group mapping. |
| Rollout | Feb 7 kickoff; Apr 3 wave 1 target | Conditional on paper and implementation readiness. |
| Additional seats | Care Coordination and Discharge Operations only | Counts TBD, staffing review Jan 18. No other departments authorised for this sizing exercise. |
| Batch policy | Monthly optional provisioning batches | Subject to viable capacity; no advance assurance for a specific batch. |

### Working notes

- Queues covered: care coordination, payer authorisation and discharge exceptions. Workflow entitlement in the base doesn't imply new optional cohorts in all workflows.
- Implementation: Epic integration, Okta SSO, included export. Services paper is separate from the subscription; no new Services scope in this version.
- No need to include counts of training logins. A named production user = one eligible seat; do not count shared or dummy access in the expansion review.
- Success measures belong in the implementation plan, not in AP's order file. Julia signs off scope, Owen verifies integration, Tom owns commercial paperwork.

**Distribution:** Care Ops, IT Apps and Procurement. File older working copies in archive; do not use them for ordering.
