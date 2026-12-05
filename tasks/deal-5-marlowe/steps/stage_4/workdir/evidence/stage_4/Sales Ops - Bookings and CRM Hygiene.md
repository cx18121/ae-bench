# Revenue Operations — CRM fields at sales-to-CS reconciliation

**Owner:** Atlas RevOps · booking audit excerpt · calendar quarters

| Field | Standard |
|---|---|
| Amount | Discovery estimate at rate card; once quoted, first-year subscription ARR; upon Closed Won, executed year-1 subscription. Renewal uses exit ARR at contracted run-rate, not uplift/TCV. Exclude services and unsigned add-ons. |
| Close date | Forecast last signature until closed; actual last signature after closing. PS launch, CS review, amendment and the cleanup date do not redate the original booking. Renewal closes on the last day of the term as amended. |
| Stage and probability | Discovery 10 / Proposal 50 / Negotiation 65 / Closed Won 100 for these workflows. Fully executed paper, not verbal yes, supports Closed Won. Keep the renewal in Renewal. |
| Forecast | Use description: commit only with final alignment, approvers and viable paper; booked opportunities are not pipeline. Separate forecasts for retained and exploratory opportunities. |
| Next steps | Name an owner and date for the next action. For a live booking transitioning to CS, use the transition review. For renewal, identify the earliest notice date affecting the revenue renewed, whichever party it binds. |

## Corrections and signed changes
Reconciliation can repair a stage left stale by a handoff or reporting lag; reference the actual execution. RevOps records fee-changing amendments separately. Do not increase original ARR by one-time services or the amount of a separately booked amendment. A calendar-only change at no fee wouldn't make its own booking.

## Products cut at signature
If the customer named a time to revisit, return the separate opportunity to Discovery and set its date to that review. Do not move it to Closed Lost simply because it wasn't bought in the base order. Indicative amount is not a booked expansion.

## Ownership
Check account and opportunity IDs before every write. Don't edit same-name accounts, lost records, other reps' records, or the original order schedule to make a report line look right. Use the account plan for status and date math; CRM description stores a succinct operational summary without private customer confidences.

## Review checklist (manager queue)
- Confirm last signature comes from the executed certificate. On reconciliation, point Finance at the historical quarter to correct, not the date you typed the CRM change.
- Check the next-step field separately from close date; the fields deliberately answer different questions.
- For an anniversary fee, read the subscription schedule. For a distinct services obligation, read the invoicing clause of the instrument that orders it.
- Sanity check paper and billing metadata before asking AP to issue something new: same customer legal entity, date that corresponds to the invoice obligation, valid PO, correct inbox.
- Copy the booking summary into the living plan. Do not use it as the archive of every invoice or staff calendar.
