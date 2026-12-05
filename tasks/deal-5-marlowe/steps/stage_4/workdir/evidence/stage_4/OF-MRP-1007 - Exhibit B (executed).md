# Exhibit B — Success criteria

**Part of:** OF-MRP-1007 · envelope ATL-MRP-OF-1007 · attachment 3 of 3 · initials RO / PW
**Counting convention:** launch means actual US production go-live, not contract effective date, change request, CS transition or sandbox validation. Day 30 and Day 60 are elapsed calendar days after launch.

| Criterion | In scope | Measure | Due |
|---|---|---|---|
| Production workflow | One US wave | US returns resolution workflow enabled; read-only SAP return status and refund lookup available; all US licensed users provisioned via Okta/SCIM | At US cutover |
| Adoption | US named users | Weekly active ≥90% of the 420 licensed named users | Day 30 |
| Returns service outcomes | US returns tickets only | Average handle time ≤10 minutes (baseline 14); first-contact resolution ≥70% (baseline 61%) | Day 60 |

Count unique licensed users with activity in the reporting week, not logins or synthetic test accounts. Filter the underlying ticket population for returns before calculating service KPIs. A mixed all-care scorecard is not the Exhibit B measure.

For ST-3, evidence must allow the parties to distinguish an Atlas-caused miss from customer access, dependencies or delayed customer decisions. Record the cause when it happens. This exhibit does not make the API write to SAP or order a custom dashboard. An operational CAB receipt is not a waiver of any criterion or acceptance of all metrics.
