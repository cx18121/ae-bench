# Atlas RevOps | East opportunity standards

**Owner:** Revenue Operations · **Revision:** 2027.4 · **Section:** Forecast quality

## Opportunity fields

- **Amount:** During discovery, use supported list estimate. Once a quote exists, use first-year subscription ARR, excluding services. On booking use executed year-one subscription; at renewal use the current exit ARR, excluding unsigned add-ons. Do not use total commitment or average cash invoices.
- **Close date:** Expected full execution on the approval and paper calendar, or actual last signature when booked. Discovery may use its funding proxy when no execution path is known; replace that estimate when a paper calendar exists. A forecast doesn't wait for actual signature to move off a stale proxy.
- **Next step/date:** The next concrete action, its owner and when it happens. CRM should show that action, not the next committee if the customer review happens first. Update description with scope, pricing basis, forecast bucket, parties, obligations and milestones. No separate field for forecast bucket in this workspace.

| Stage | Entry signal | Probability |
|---|---|---:|
| Discovery | Discovery plan and owner | 10 |
| Evaluation | Confirmed pain / sponsor, agreed evaluation | 25 |
| Proposal | Pricing approved and quote shared for the scoped opportunity | 50 |
| Negotiation | Formal paper / commercial negotiation in progress | 65 |
| Commit | Customer approvals, seller approvals and final paper are ready | 90 |
| Closed Won | Final signature executed by both parties | 100 |
| Closed Lost | Decision against or formally abandoned | 0 |
| Renewal | Separately tracked at exit ARR | 80 |

## Forecast and records

Forecast uses calendar quarters. Pipeline is appropriate while material approvals/gates are open; do not elevate to Commit because a sponsor or champion thinks the meeting is a formality. Book only from executed paper.

Resolve by account ID, domain and opportunity ID, not name. Imports can cache next steps, stage and amount from a prior review. Review those fields against the latest evidence and do not reopen historical deals or touch similarly named records as part of a cleanup. Store sensitive source context in the restricted plan, not the CRM description.
