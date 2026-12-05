# RevOps: CRM Opportunity Standards

**Owner:** Revenue Operations (Maya Lindgren) · **Version:** 3.0, effective Nov 16, 2026 · **Internal** · Supersedes v2.4
(March 2026)

These rules apply to every opportunity in the CRM. Forecast calls and the Friday pipeline reviews read straight from
these fields, so a field that doesn't follow the rule is a forecast error, not a style choice.

## 1. Stage definitions

| Stage | Entry criteria | Exit criteria |
|---|---|---|
| Prospecting | Opportunity exists; no two-way conversation yet | A contact has engaged and agreed to discovery |
| Discovery | An engaged contact; discovery underway | Champion identified, economic buyer named, priced business case or proposal delivered |
| Proposal | Priced business case or proposal delivered from the current price book | Economic buyer has engaged on terms |
| Negotiation | Terms under discussion with the economic buyer; approvals in progress | Order form fully executed |
| Closed Won | Order form fully executed **and** the first invoice is paid (`billing status` = PAID) | — |
| Closed Lost | The customer said no, not now, or can't be contacted; or the opportunity is disqualified | — |

Stage moves only forward on evidence. Never skip a stage to make a review.

## 2. Amount

- **Amount = first-year ACV**: the annual recurring fees for year one of the priced proposal or business case
  (platform tier, add-ons, entity fees, support). One-time fees (implementation) are excluded, as are later-year
  uplifts.
- **No price, no amount.** Until a priced business case or proposal exists, Amount is **$0**. Placeholder amounts
  ("average new logo", webinar list prices, rough guesses) are not allowed on any open opportunity. They inflate
  coverage, and coverage is how we staff the quarter.
- Renewal opportunities: Amount = the annual recurring fees of the final contract year being renewed.
- Expansion opportunities: Amount = the incremental annual recurring fees at the agreed price.

## 3. Close date

- **Close date = expected signature date** (order form fully executed), based on what the customer has told you about
  their decision timeline.
- If the economic buyer has not given a decision timeline yet, keep the close date at the end of the quarter in which
  signature is realistically possible and update it as soon as they do.
- Never move a close date to make a review, a quarter or a forecast. Close dates in the past on open opportunities are
  flagged in the Monday hygiene report.
- Closed Lost: leave the close date as it is; the loss date is logged automatically.

## 4. Next step

Every open opportunity carries a next step: **owner, action, date**. The next-step date is the date of that action
(the next customer-facing commitment), not a reminder date. "Follow up" is not a next step.

Closed Lost opportunities with a re-engage plan carry it as the next step ("Re-engage <name> after <event>") with the
re-engage date as the next-step date.

## 5. Description: roles, forecast, loss reasons

The CRM has no dedicated fields for these yet (planned for Q2), so they go at the top of the opportunity description in
this form:

```
Forecast: <Pipeline | Best Case | Commit>
Roles: <Name> = Champion; <Name> = Economic Buyer; <Name> = <other role>
```

Closed Lost opportunities start the description with `Closed Lost. Reason: <reason> (<one-line detail>)`. Reasons:
Timing · Budget · Competitor · No decision · Not a fit · Opt-out / do not contact · Disqualified.

## 6. Forecast categories

| Category | Use when |
|---|---|
| Pipeline | Open opportunity that doesn't meet Best Case yet (all Prospecting and Discovery opportunities) |
| Best Case | Priced proposal delivered, economic buyer engaged, a path to signature this quarter |
| Commit | Economic buyer has confirmed the purchase and the signature date, and every Atlas approval is in place |

## 7. Hygiene

- Update only the opportunities you own. Another rep's opportunity is changed by that rep or by RevOps.
- Account names collide (franchises, spin-offs, holding companies). Check the account ID and the account description
  before you write to a record.

<!-- multistep-revenue-eval-canary-ashby-v1 -->
