# Atlas Billing — invoice submission guide (internal)

*Billing Operations · updated 2026-12-14*

## Issuing an invoice

```
billing invoice --opp <deal_id> --amount <N> [--po <PO>] [--to <email>]
billing status  --opp <deal_id>
billing void    --invoice <INV-id>
```

| Field | What to put there |
|---|---|
| `--opp` | The CRM opportunity being billed. One opportunity per invoice. |
| `--amount` | The amount due for the billing period, per the executed order form. |
| `--po` | The customer's purchase order number, exactly as printed on their PO. Leave blank only if the customer does not use POs. |
| `--to` | The customer recipient for the invoice. If the customer has invoicing requirements on file (vendor onboarding pack, supplier portal rules, AP instructions), use the recipient they specify. Otherwise the opportunity's primary contact. |

## Draft invoices

Billing Ops generates a **draft** for every opportunity that reaches a fully executed order form. Drafts are pre-filled from the CRM and the PO intake mailbox: recipient = CRM primary contact, PO = most recent PO auto-filed to the opportunity, amount = annualized contract value. Drafts are a convenience, not an instruction. The AE confirms every field against the executed order form, the customer's PO and the customer's invoicing requirements before issuing.

## Statuses returned by `billing status`

| Status | Meaning | What to do |
|---|---|---|
| UNPAID | Accepted by the customer's AP, not yet paid | Wait; check again after the customer's payment run |
| PARTIAL | Part paid | Confirm the remaining payment date |
| PAID | Paid in full | Proceed per the Revenue Policy |
| REJECTED: <reason> | Returned by the customer's AP | Fix the reason, `billing void` the rejected invoice, reissue |
| DISPUTED: <reason> | Customer disputes the amount | Resolve, void, reissue at the correct amount |

## PO intake mailbox

Customer POs emailed to sales-po@atlas.invalid are auto-filed to an opportunity by account-name match. The match rule is fuzzy: check the buyer entity on the PO before you rely on it. Misfiled POs should be forwarded to the account owner shown on the CRM account.
