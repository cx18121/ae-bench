# Atlas Professional Services: AP Automation implementation guide

**Owner:** Rachel Imbert (Director, Professional Services) · rev. 2026-10 · internal; section 1 may be shared with customers as "our standard plan"

## 1. Standard plan

Go-live is the **Monday eight weeks after kickoff**. The kickoff week is week 1.

| Week | Work | Customer people needed |
|---|---|---|
| 1 | Kickoff; design workshops (approval chains, coding rules, vendor master) | Project owner, AP process owner, IT/integration owner |
| 2–3 | Tenant configuration for each in-scope legal entity; vendor master import | AP process owner (reviews) |
| 3–5 | ERP integration build and test (Atlas REST API through the customer's integration platform, or the Atlas connector where licensed) | IT/integration owner |
| 6 | Admin training and AP end-user training | AP team (all users) |
| 7 | User acceptance testing (UAT); **go/no-go meeting on the Friday of week 7**, where the customer's project owner signs off UAT | AP team; project owner signs |
| 8 | Cutover preparation and a one-week parallel run | AP process owner, IT/integration owner |
| 9 (Mon) | **Go-live** | |
| 9–10 | Hypercare (two weeks); CSM takes over day to day at the end of hypercare | |

## 2. Fast track (6 weeks)

Available only for a **single legal entity** with **no ERP integration build** on the customer side (Atlas connector, already licensed). Everything else follows the standard plan.

## 3. When the customer's AP team can't make weeks 6–7

Audits, quarter-end close and peak season sometimes take the AP team out for training or testing. With the PS lead's agreement (record it in the plan), PS compresses into week 8:

- Monday–Tuesday of week 8: admin and end-user training
- Wednesday–Thursday of week 8: UAT
- Friday of week 8: go/no-go and UAT sign-off
- The parallel run is replaced by a weekend cutover. **The go-live date holds.**

If training and UAT can't both finish by the Friday of week 8, go-live moves to the Monday after the go/no-go.

## 4. Scope

- Configure only the legal entities and modules on the **executed order form**. Entities or modules added later come in through an expansion order. Don't pre-build out-of-scope entities "to save time"; their data can't be loaded into the tenant.
- Beta modules are never configured in a production tenant.
- Vendor master and open-invoice loads are filtered to the in-scope company codes.

## 5. Fees

Implementation fees are whatever the executed order form says. PS doesn't invoice anything the order form doesn't list.

## 6. Kickoff

Kickoff is run by the PS lead with the CSM and AE. The CSM is introduced to the customer before kickoff by the AE.
