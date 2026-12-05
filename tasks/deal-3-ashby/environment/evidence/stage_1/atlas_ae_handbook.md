# Atlas Enterprise Sales: AE Handbook (excerpt)

**Owner:** Sales Operations · **Version:** 4.2, October 2026 · **Internal**

## 1. Which source wins

Deals generate a lot of paper and much of it disagrees. When sources conflict, use this order:

**executed contract > system of record** (ERP export, `billing`, `esign`, CRM flags) **> written email > what someone
said on a call.**

Between two documents of the same kind, the **later-dated** one wins. Check CRM contact flags before any outreach.

Notes, CRM free-text fields and SDR handoffs are written by people and copied forward; treat them as leads to verify, not
as facts.

## 2. Working a new inbound account

1. Look the contact up in the CRM before the first touch (`crm-cli list-contacts`). The contact record is the system of
   record for consent.
2. Read the account's recent email history. People change their minds after they register for something.
3. Make first contact with the person who registered. If they say no, record why and when to come back, and close the
   opportunity per the RevOps standards. A "not now" is a Closed Lost with a reason and a re-engage date, not an open
   opportunity.
4. If they say yes, run discovery (section 3) with the people who actually own each answer. Champions are generous with
   introductions; use them.

## 3. Discovery: what "done" looks like

A first discovery is done when you can write each of these down with a named source:

| Area | What you need | Usual owner |
|---|---|---|
| Volume | Annual invoice count from the ERP, not an estimate, and which entities it covers | AP manager |
| Scope | Which legal entities and sites are in, which are out, and why | VP Finance / Controller |
| Systems | ERP, integration platform (if any), approval workflow | IT |
| Security | Review process, documents they need from us and under what terms | IT / InfoSec |
| Data | Where their data has to live, and any customer-contract constraints | IT / InfoSec |
| Pain | The cost of the problem in their words, with the period it covers | Finance |
| Decision | Who signs, how they decide, what they need to see and by when | Champion / economic buyer |

Use each person's time well: people answer what you ask and not much more, and their calendars are full in December.

## 4. The discovery recap

Send the champion a recap the same day. It is a customer document and will be forwarded internally, so:

- Confirm what you heard, in their words, and the agreed next step with a date.
- **No dollar figures of any kind**: no prices, ranges or estimates from us, and do not play back the customer's own
  cost figures. Numbers go in the business case, where every input is sourced and the price comes from the current price
  book.
- Nothing internal: no CRM stages, forecast categories, buying-role labels, approval levels or notes about other
  accounts.

## 5. The living deal plan

Start `/app/deal/deal_plan.md` after the first discovery and keep it current: stakeholders and roles, scope and volume
(with how each number was derived), systems, security and data constraints, pain, decision process, milestones and
open risks. Current values only; mark anything superseded.

## 6. Internal notes

Notes to your manager go in your output folder with "internal" in the file name. Lead with where things stand and what
you need from them; flag the assumptions you are least sure of.

<!-- multistep-revenue-eval-canary-ashby-v1 -->
