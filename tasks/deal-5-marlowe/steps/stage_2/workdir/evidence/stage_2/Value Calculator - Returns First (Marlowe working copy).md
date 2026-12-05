# Atlas Value Calculator | Returns First

*Spreadsheet export · v4.2 · copied by SE · last edit 2027-08-23 16:11 ET*  
*Workbook owner field is inherited; tables are flattened. Some formulas were pasted as values.*

---

## Cover

| Field | Value |
|---|---|
| Prepared for | Gannet Ridge Outfitters |
| Prepared by | Atlas Solutions Engineering |
| Scenario | Retail care workflow |
| State | Local working copy |
| Scenario switch | Base (no ramp) |

---

## Inputs

| Cell | Assumption | Value | Unit | Origin |
|---|---|---|---|---|
| I1 | Returns per month | 17,000 | cases | July scratch deck |
| I2 | Minutes saved | 5.0 | min / case | Time study total |
| I3 | Loaded labor | $44 | per hour | Gannet Ridge comp lookup |
| I4 | Productive hours | 1,880 | per FTE / year | Planning default |
| I5 | User count | 505 | named | US and EU in sizing v1 |
| I6 | Unit fee | $600 | user / year | Catalog |
| I7 | Additional services | $0 | one-time | "Launch covers everything" |
| I8 | Start factor | 100% | month one | Hardcoded |

---

## Time study | August synthetic PoV (640 cases, Aug 9–20)

| Step | Before (min) | With Atlas (min) | Saved minutes |
|---|---:|---:|---:|
| Return-status/refund lookup | 4.5 | 2.5 | 2.0 |
| Zendesk re-keying | 3.5 | 2.3 | 1.2 |
| Queue routing | 3.0 | 2.2 | 0.8 |
| Label normalization | 3.0 | 2.0 | 1.0 |
| Total across timed steps | 14.0 | 9.0 | 5.0 |

Observation: all scenarios were isolated Atlas fixtures. Rows summarize the screen-flow time study, not realized savings. See readout notes for attribution and coverage.

---

## Benefits

| Line | Formula | Result |
|---|---|---|
| B1 Annual cases | I1 × 12 | 204,000 |
| B2 Hours saved per year | B1 × I2 ÷ 60 | 17,000 |
| B3 Labor savings per year | B2 × I3 | $748,000 |
| B4 FTE cuts | B2 ÷ I4 | 9.04 |
| B5 Contract year one benefits | B3 × I8 | $748,000 |

---

## Costs and headline

| Line | Formula | Result |
|---|---|---|
| C1 Annual subscription | I5 × I6 | $303,000 |
| C2 Implementation | I7 | $0 |
| C3 First year | C1 + C2 | $303,000 |
| S1 Simple payback | C1 ÷ (B3 ÷ 12) | 4.86 months |
| S2 Year-one ROI | (B5 − C3) ÷ C3 | 146.9% |
| S3 Header | linked manually | “Pays back in under five months; 9.04 FTE cuts” |

Review cell: not linked to invoices. “S1” points directly to **C1**, not even the cost total C3. Changing I7 won't fix the summary formula.

---

## Changelog

| Revision | Change |
|---|---|
| 2027-03-17 | Built for Gannet Ridge Outfitters; 225,000 trailing actual cases in original model |
| 2027-07-27 | Harvested scratch estimates before the Zendesk extract |
| 2027-08-23 | Leah swapped in observed times. Cover, I3, I5, I7 and summary not reconciled |
