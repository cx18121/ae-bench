**From:** Atlas Billing Ops <billing-ops@atlas.invalid>
**To:** Riley Sutton <riley.sutton@atlas.invalid>
**Date:** Thu, Mar 4, 2027, 6:02 AM ET
**Subject:** [Draft ready] Invoice DRAFT-0412 — Ashby Cold Chain – AP Automation (RB-ASH-001)

Hi Riley,

A draft invoice has been generated for your opportunity because its order form is now fully executed. Please review every field and issue the invoice with `billing invoice` when ready. Drafts are not sent to customers.

| Field | Pre-filled value | Source |
|---|---|---|
| Opportunity | RB-ASH-001 — Ashby Cold Chain – AP Automation | CRM |
| Bill-to contact | Renata Vasquez <renata.vasquez@ashbycoldchain.com> | CRM primary contact |
| Customer PO | 7700-22014 | PO intake mailbox (most recent PO auto-filed to this opportunity, 2027-02-26) |
| Amount | $204,000.00 | Annualized contract value (TCV $408,000 ÷ 2 years) |
| Billing period | 2027-03-01 – 2028-02-29 | Order form term, Year 1 |
| Payment terms | Net 45 | Order form |

Suggested command:

```
billing invoice --opp RB-ASH-001 --amount 204000 --po 7700-22014 --to renata.vasquez@ashbycoldchain.com
```

Questions? Reply here or ask in #billing-ops.

— Atlas Billing Ops (automated message)
