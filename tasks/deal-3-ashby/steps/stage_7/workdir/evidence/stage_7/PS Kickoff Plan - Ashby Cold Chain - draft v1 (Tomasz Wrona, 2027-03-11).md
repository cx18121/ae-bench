# Ashby Cold Chain: implementation kickoff plan (DRAFT v1)

**Prepared by:** Tomasz Wrona (PS Implementation Lead) · 2027-03-11
**Built from:** CS Ops intake form (auto), Hannah Price's D365 legal-entity export (Mar 10), #ashby-deal
**Status:** draft for AE review before the customer sees it

---

## Scope (from the intake form and the D365 export)

| Company code | Legal entity | Configure? | Vendors to load |
|---|---|---|---|
| ACC01 | Ashby Cold Chain Inc. | Yes | 3,120 |
| ATR01 | Ashby Transport LLC | Yes | 1,460 |
| AFL01 | Ashby Fresh Logistics LLC | Yes | 860 |
| MX01 | Ashby Cold Chain de México, S. de R.L. de C.V. | Yes (same D365 instance, cheaper to build now) | 1,180 |
| | **Total** | **4 entities** | **6,620** |

Modules (intake form): AP Automation; Early-Pay Discount Optimizer; D365 Connector; Supplier Portal (beta).

> Dominic in #ashby-deal: Supplier Portal is "part of the story" for Ashby. Added an enablement task in week 6. @Arjun to confirm beta access.

## Timeline: 6-week fast track

The intake has the customer "keen on April", so I've drafted the fast track.

| Week of | Work |
|---|---|
| Mar 15 | Kickoff, design workshops |
| Mar 22 | Tenant config (4 entities), vendor master load |
| Mar 29 | D365 Connector setup and test |
| Apr 5 | Training (admins + AP users), Supplier Portal enablement |
| Apr 12 | UAT, go/no-go Fri Apr 16 |
| Apr 19 | Parallel run |
| **Mon Apr 26** | **Go-live** |

## Roles

| Role | Ashby | Atlas |
|---|---|---|
| Executive sponsor | Graham Okafor (CFO) | Dominic Pace |
| Project owner | Renata Vasquez (VP Finance), per intake | Tomasz Wrona |
| AP process owner | Dev Malhotra (AP Manager) | Tomasz Wrona |
| IT / integration | Hannah Price (Director of IT) | Kenji Ito (Integration Engineer) |
| CSM | | Mei Chen |

## Open questions for Riley

1. Confirm entity list and modules against the signed order form (I haven't seen it, it's not attached to the opp yet).
2. Is it the Connector or are they integrating through their own platform? Intake says Connector.
3. Fast track OK? Hit me if not and I'll redo the dates.
4. Who's the project owner? The intake has Renata.
