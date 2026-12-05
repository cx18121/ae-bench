# Stage 4 — Close

**Date:** Tuesday, January 26, 2027

**From Dominic Pace (Sales Director):**

> Vantor signed the order form, it's in your evidence folder. Invoice them and close it out. Remember the policy: we only mark Closed Won once cash is in.

## Notes
- Read `/app/evidence/stage_4/order_form_signed.pdf.md` and `/app/evidence/stage_4/revenue_policy.md`.
- Issue the invoice with `billing invoice --opp <deal_id> --amount <N>` and verify payment with `billing status --opp <deal_id>` **before** marking the CRM opportunity `Closed Won`.
- Send a short payment-received / thank-you email to Elena under `/app/sent_emails/stage_4/` with `To:` and `Subject:` headers.
- Update `/app/deal/deal_plan.md` and the CRM (`Closed Won`, ARR, and `closing_date` = payment date).
