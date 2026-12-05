# Central Region | RevOps Forecast and CRM Standards

**Owner:** Marcus Lee, RVP · **Revision:** Sep 2027 · **Distribution:** Atlas internal

The forecast reviews the opportunities, not an AE's working sheet. Record the status of today's deal, not what would happen if every unresolved item breaks our way.

## Pipeline stage

- **Prospecting:** not yet qualified.
- **Discovery:** qualification and stakeholder/use-case definition.
- **Proposal:** pricing or scope under evaluation, decision not yet given.
- **Negotiation:** economic buyer gave a decision to proceed, including a conditional yes; terms, approvals or paper remain open.
- **Closed Won:** customer signature and Atlas countersignature in hand; draft, committee scheduling or proposed option doesn't qualify.
- **Closed Lost:** buyer declined or opportunity ended, not just an unresolved choice.

## Forecast category (in description)

Commit requires settled customer terms, all Atlas approvals recorded, customer's required approvals complete and signature date confirmed by the signers. A buyer saying “yes if” is not Commit. Best Case or Pipeline while approval, terms or decision dependencies remain open.

## Opportunity fields

| Field | Rule |
|---|---|
| Amount | Modeled year-one **recurring Atlas net** after reseller margin. Exclude one-time services, separate affiliates and unsized options. No probability weighting. |
| Close date | Expected customer signature, not packet submission, committee date, purchase order, quote expiry or go-live. |
| Probability | Preserve current seeded probability for this exercise in forecasting hygiene; don't use it to set a price. |
| Next step | Specific action, accountable owner and matching date in the next-step date field. |
| Description | Current stage rationale, roles, approval dependencies and basis labels; detailed private conversation notes belong in the restricted internal artifact. |

## Account matching

Resolve by legal account and contact domain. A prefix search or a similar opportunity title doesn't authorize writes elsewhere in CRM. Read the opportunity and its contacts before changing it.
