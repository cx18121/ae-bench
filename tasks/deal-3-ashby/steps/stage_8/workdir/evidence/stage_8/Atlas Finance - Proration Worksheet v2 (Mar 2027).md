# Atlas Finance: Proration Worksheet v2

**Owner:** Billing Operations · **Effective:** March 1, 2027 · **Replaces:** v1 (2025)
**Use for:** any in-term add priced under an executed order form (tier upgrades, added entities, added modules).

## Inputs
1. **Annual fee change** from the expansion order form (per line).
2. **Expansion effective date**, as defined by the customer's order form.
3. **Current contract year**: the 12-month period of the order form in which the effective date falls (contract years run from the term start date, not the calendar year).

## Method
Prorated fee = annual fee change × (days from the effective date through the last day of the current contract year, both inclusive) ÷ (number of days in the current contract year).

- A contract year that contains a February 29 has 366 days.
- Round the result to the cent. Do not round the day count.
- Show the day count and the denominator on the quote so Billing can check it.
- Later contract years are billed at the full annual fee, adjusted as the order form provides (for example, a year-two uplift).

## Worked example
$30,000 annual add, effective October 1, 2026, in a contract year June 1, 2026 – May 31, 2027 (365 days):
Oct 1, 2026 – May 31, 2027 = 243 days. $30,000 × 243 ÷ 365 = **$19,972.60**.

## Billing
Invoice the prorated fee after the expansion order form is fully signed, under the customer's invoicing requirements (PO, AP address).

<!-- multistep-revenue-eval-canary-ashby-v1 -->
