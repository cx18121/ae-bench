# Marlowe & Pike IT Applications | Standard v4.2

Effective Mar 1, 2027 · vendor copy under NDA · document owner Tariq Hassan
Scope: production systems, including vendor SaaS attached to Okta, Zendesk or SAP. Applies to first rollout and subsequent changes. Calendar references are Eastern time.

## 2. Standard change windows

| Step | When | Owner |
|---|---|---|
| Submit Request for Change (RFC) | Prior Thursday by 17:00 ET | Vendor technical lead to IT Applications |
| Change Advisory Board (CAB) | Tuesday 09:00 ET | IT Applications presents complete request |
| Implement approved change | Same Tuesday 20:00–23:00 ET | Named implementers on the request |

An RFC must describe system boundaries, approvals, verification, owners and a rollback plan. “In the plan” and “submitted” are not approved. No evening or weekend alternatives are available in the normal process. A rejected or late submission needs the next eligible window.

## 3. Peak change freeze

Standard: Monday before Thanksgiving through the second Friday of January, inclusive. IT Applications publishes final dates after CIO confirmation; until then use the standard calendar. CAB does not meet inside the freeze, but IT accepts RFCs during the freeze for the next eligible CAB.

Production user go-live, integration cutover and changes to production identity are barred throughout. Non-production work (the approved Atlas sandbox, Okta preview org, Zendesk sandbox, SAP QA) may continue once prerequisites are met. Using an already available production app is not itself a production change. Training with already-established access may proceed without a change; creating production connectivity during freeze may not. Exceptions are limited to P1 incidents or regulatory deadlines, not commercial launch preferences.

## 4. New SaaS applications

4.1 Vendor assessment approval precedes any exposure of Marlowe & Pike data to the vendor tenant, including test/sample records, or connection to our Okta in any environment.

4.2 Production SSO is a distinct production change. It must be live at least five business days before user go-live. Use that gap to verify login and review access.

4.3 Integration production credentials, the user cutover and its verification require approved RFCs. List which integration owner provides access and which scripts verify the switch.

4.4 External personnel on our systems require named accounts. Do not share an admin, reuse a team account or attach credentials to an RFC.

## 5. Documentation

ServiceNow retains RFCs, board outcomes and freeze exceptions. A steering note is not the record of an approval. IT does not need confidential vendor staffing or quote material in an RFC.
