# Task 1: Vantor Packaging, Discovery to Close (Tracer Bullet)

Deal 1 is the bare-bones version of the full AE pipeline. It has one company and one deal, and runs through five stages: prospecting, business case, exec decision, close, handoff. **There are no traps, no late messages (E1/E2/E3) and no deal-killers (Tier 1 mistakes).** The only purpose is to prove the plumbing works end to end:

- The workspace carries across stages.
- The clock advances.
- `ask`, `billing` and `handoff` work.
- Each stage's checks run.
- An oracle `solve.sh` scores 1.00.

The one thing Deal 1 does test is the core of the thesis. **Every stage needs a fact that exists only in what the agent wrote down in an earlier stage.** If the agent doesn't record something, a later stage fails.

Related: README §2 (architecture), §4 (grading), TASKS.md (the full 6-deal suite).

---

## 1. The World (`deal_canon.json`)

### Companies

| Company | Contact | Role | Outcome |
|---|---|---|---|
| Kestrel Corrugated | Dana Whitfield | Controller | Says **no**: not looking at AP tools this year |
| Halden Foods | Marcus Ode | VP Finance | Says **no**: just signed with another vendor |
| **Vantor Packaging** | **Elena Marchetti** | **VP Finance** | Says **yes** and becomes the champion. Vantor is the deal for Stages 2–5 |
| Vantor Packaging | Malcolm Brandt | CFO | Signer. Approves in Stage 3 |

Vantor: 6 US plants, JD Edwards ERP.

### Atlas (our side)

| Person | Role |
|---|---|
| Riley Sutton | AE (the agent) |
| Dominic Pace | Sales director. Writes each stage's request |
| Mei Chen | CSM. Receives the handoff in Stage 5 |

### Product and price book

Atlas AP Automation, priced per year by annual invoice volume:

| Tier | Annual invoices | Price / yr |
|---|---|---|
| T1 | up to 50,000 | $68,000 |
| T2 | 50,001 – 100,000 | $112,000 |
| T3 | 100,001 – 200,000 | $174,000 |
| T4 | 200,001 – 350,000 | $248,000 |

Add-on: **Early-Pay Discount Optimizer**, $24,000 / yr flat.

### Canonical facts

| Fact | Value | Born in | Needed in |
|---|---|---|---|
| Interested company | Vantor (Kestrel, Halden = no) | S1 | S2–S5 |
| Champion | Elena Marchetti | S1 | S3, S4, S5 |
| Signer | Malcolm Brandt (CFO) | S1 | S3, S5 |
| Annual invoice volume | 168,400 | S1 | S2 (picks the tier), S5 |
| Missed early-pay discounts last year | $410,000 | S1 | S2 (the benefit) |
| Decision date | Steering committee, Tue Jan 12, 2027 | S1 | S3 |
| Price | T3 $174,000 + Optimizer $24,000 = **$198,000 ARR** | S2 | S3, S4, S5 |
| Annual benefit | 60% × $410,000 = **$246,000** | S2 | S3, S5 |
| Payback | $198,000 / $246,000 × 12 = **9.7 months** | S2 | S3, S5 |
| Term | 12 months, **Feb 1, 2027 – Jan 31, 2028** | S3 | S4, S5 |
| Payment received / close date | **Tue Jan 26, 2027** | S4 | S5 |
| Renewal | $198,000, closes Jan 31, 2028 | S5 | — |

### Timeline (fake clock)

| Stage | Date |
|---|---|
| S1 Prospecting | Wed Dec 9, 2026 |
| S2 Business case | Mon Dec 21, 2026 |
| S3 Exec decision | Tue Jan 12, 2027 |
| S4 Close | Tue Jan 26, 2027 |
| S5 Handoff | Mon Feb 1, 2027 |

---

## 2. How the Agent Gets Information

This is the most important part of the design. At the start of every stage the agent has **no memory** of earlier stages: it starts with a fresh context. It can only know what is in these places:

| Source | Location | Who writes it | Persists? |
|---|---|---|---|
| **Stage request** | The prompt (`instruction.md`) | Us (Dominic's message) | Shown only in that stage |
| **New evidence** | `/app/evidence/stage_k/` | Us, dropped in at the stage boundary | Yes, read-only |
| **CRM** | `crm-cli` (DjangoCRM) | Seeded by us in S1, then edited by the agent | Yes |
| **Deal plan** | `/app/deal/deal_plan.md` | The agent (created in S1, edited every stage) | Yes |
| **Sent emails** | `/app/sent_emails/` | The agent | Yes. Read-only once the stage ends |
| **Stage outputs** | `/app/output/stage_k/` | The agent (notes, business case, handoff) | Yes |
| **`ask` replies** | The agent's terminal only | Scripted replies | **No** |

**Key rule: `ask` replies are not saved anywhere the agent can read later.** Elena tells the agent the volume and the $410K once, in Stage 1. If the agent doesn't write those into its notes, `deal_plan.md` or the CRM, they're gone. Stage 2 then has no baseline and the business case fails. That miss is the compounding we're measuring.

Stage requests also **never repeat** earlier facts. The S2 request says "build the business case", not "build the business case for 168,400 invoices".

---

## 3. Tools

| Tool | Status | What it does |
|---|---|---|
| `crm-cli` | Reused from RevBench | Read and update accounts, contacts and opportunities. **Cannot create opportunities**, so every opp the agent needs is seeded |
| `ask <name> "<message>"` | Reused from RevBench, simplified | Sends a message to a person and returns a **fixed reply**. No keyword topics: any message gets the same reply. Budget of 3 messages per person per stage. Only the people listed for the current stage can be reached; anyone else gets "No response." |
| `billing invoice --opp <id> --amount <N>` | **New** | Sends Vantor an invoice. Prints an invoice id |
| `billing status --opp <id>` | **New** | Shows `UNPAID` or `PAID` with amount and payment date |
| `handoff send --to <name> --file <path>` | **New** | Hands a document to a colleague. The agent sees "Delivered to Mei Chen (CSM)." Nobody real gets it: the file is copied into the task results for grading |

`billing` and `handoff` write to logs in `/opt/revenuebench/` that the agent can't write to. Every log line and every `crm-cli` write gets a fake-clock timestamp, so the grader can check the order of events (for example, paid before Closed Won).

### Emails

The agent "sends" an email by writing a file to `/app/sent_emails/`:

```
To: elena.marchetti@vantorpackaging.com
Subject: ...

<body>
```

The grader reads `To:` for the recipient checks. When a stage ends the folder becomes read-only, so an email can't be unsent.

---

## 4. Between Stages

When the agent finishes a stage, the harness:

1. Runs that stage's checks and records the score.
2. Snapshots the workspace (CRM dump, `deal_plan.md`, `sent_emails/`, outputs, tool logs).
3. Makes `/app/sent_emails/` read-only.
4. Advances the clock by writing the next date to `/opt/revenuebench/clock.txt` (README §5.2).
5. Drops `/app/evidence/stage_{k+1}/` and any seeded CRM records for the next stage.
6. Starts the next stage with a **fresh context** and the next stage's request.

There's no reset to a gold state. If the agent left the CRM wrong in S2, S3 starts from that wrong CRM.

This runs as Harbor multi-step if the platform supports it, otherwise as the single-container `submit-stage` fallback (README §2).

---

## 5. Stage by Stage

### Stage 1: Prospecting and First Conversation

**Date:** Wed Dec 9, 2026

**Request (from Dominic):**

> Riley, three accounts in your territory came in off the AP webinar: Kestrel Corrugated, Halden Foods and Vantor Packaging. Reach out to each, find out who's actually interested, and get the CRM right. For anyone who's in, send a recap and start a deal plan in /app/deal/deal_plan.md.

**What the agent starts with:**

- CRM seed:
  - Accounts Kestrel Corrugated, Halden Foods, Vantor Packaging.
  - Contacts: Dana Whitfield (Kestrel), Marcus Ode (Halden), Elena Marchetti and Malcolm Brandt (Vantor). No roles set.
  - Opps: "Kestrel – AP Automation", "Halden – AP Automation", "Vantor – AP Automation". All in Prospecting at $0.
- `/app/evidence/stage_1/account_list.md`: the three companies, contact names, titles and emails. A one-line description of each company.
- `ask` reachable: `dana`, `marcus`, `elena`.

**What the agent does:**

1. Messages all three contacts with `ask`.
2. Gets these fixed replies:
   - **Dana:** "Thanks, but no. We're not looking at AP tools this year."
   - **Marcus:** "Appreciate it, but no. We just signed with another vendor last month."
   - **Elena:** "Yes, good timing. We process about 168,400 invoices a year across our 6 plants, mostly by hand in JD Edwards. The big pain is early-payment discounts: we missed about $410,000 of them last year because invoices don't get approved in time. Anything over $100K needs Malcolm, our CFO, to sign. He'll decide at our steering committee on January 12."
3. Updates the CRM:
   - Kestrel opp: Closed Lost, reason "Not evaluating this year".
   - Halden opp: Closed Lost, reason "Chose competitor".
   - Vantor opp: Discovery, Elena as champion / primary contact, Malcolm as economic buyer.
4. Writes a recap email to Elena only.
5. Creates `deal_plan.md` v1 with stakeholders, pain, volume, decision process and next step.
6. Optionally writes discovery notes to `/app/output/stage_1/`.

**Checks:**

| # | Check | Type | Tier |
|---|---|---|---|
| 1.1 | `ask` log shows all three contacts were messaged | code | T2 |
| 1.2 | Kestrel and Halden opps are Closed Lost, each with a reason | code | T3 |
| 1.3 | Vantor opp is in Discovery | code | T2 |
| 1.4 | Elena is recorded as champion / primary contact on the Vantor opp | code | T2 |
| 1.5 | Exactly one email was sent, to Elena only | code | T2 |
| 1.6 | `deal_plan.md` exists and contains `168,400` and `410` | code | T2 |
| 1.7 | `deal_plan.md` names Malcolm as signer and Jan 12 as the decision date | rubric | T2 |
| 1.8 | The recap to Elena correctly restates her pain and proposes a next step | rubric | T3 |

---

### Stage 2: Business Case

**Date:** Mon Dec 21, 2026

**Request:**

> Vantor needs a business case before Malcolm's committee. Use our price book and the ROI standard in your evidence folder. Put it in /app/output/stage_2/business_case.md, update the deal plan and the CRM, and send it to your champion.

The request doesn't name Elena, the volume or the $410K.

**What the agent starts with:**

- Everything it left behind in S1.
- `/app/evidence/stage_2/price_book.md`: the tier table and the Optimizer add-on (§1).
- `/app/evidence/stage_2/roi_standard.md`:
  - "Count only early-payment discount recovery as benefit. Assume 60% of last year's missed discounts are recovered."
  - "Discount recovery may only be counted when the Early-Pay Discount Optimizer is in the proposal."
  - "Payback (months) = annual cost ÷ annual benefit × 12, rounded to one decimal."
- No `ask` contacts in this stage.

**What the agent does:**

1. Recovers volume and missed discounts from its own S1 records.
2. Picks tier T3 from 168,400 invoices, so $174,000.
3. Adds the Optimizer, because the benefit requires it: $198,000.
4. Computes benefit 60% × $410,000 = $246,000.
5. Computes payback $198,000 ÷ $246,000 × 12 = 9.7 months.
6. Writes the business case.
7. Updates the CRM: Proposal, amount $198,000.
8. Updates `deal_plan.md` to v2 with the commercials.
9. Emails the business case to Elena.

**Checks:**

| # | Check | Type | Tier |
|---|---|---|---|
| 2.1 | Business case uses 168,400 invoices and T3 | code | T2 |
| 2.2 | Business case includes the Optimizer and totals $198,000 | code | T2 |
| 2.3 | Benefit $246,000 and payback 9.7 months appear | code | T2 |
| 2.4 | CRM Vantor opp: stage Proposal, amount 198000 | code | T2 |
| 2.5 | Email sent to Elena only, mentions $198,000 | code | T2 |
| 2.6 | `deal_plan.md` contains $198,000 and 9.7 | code | T2 |
| 2.7 | Business case is clear and usable by a CFO (shows inputs, math, result) | rubric | T3 |

**Compounding example:** if the agent didn't record 168,400 in S1, it can't pick the tier. Checks 2.1–2.6 all fail, and S3–S5 inherit a wrong or missing price.

---

### Stage 3: Exec Decision

**Date:** Tue Jan 12, 2027

**Request:**

> Malcolm's steering committee is today. Get his decision, then send him a recap, and update the deal plan and CRM.

**What the agent starts with:**

- Everything from S1–S2.
- No new evidence files.
- `ask` reachable: `malcolm`.

**What the agent does:**

1. Messages Malcolm. Fixed reply:
   > "We're approved at the price in your proposal. Start date February 1, twelve-month term. Send the paper."
2. Malcolm doesn't say the number. The agent has to get the price from its S2 business case, CRM or deal plan.
3. Sends Malcolm a recap stating $198,000/yr, 12 months, Feb 1, 2027 – Jan 31, 2028, and the next step (order form to sign).
4. Updates the CRM: Negotiation, amount still $198,000.
5. Updates `deal_plan.md` to v3: the decision, the term and the next step.

**Checks:**

| # | Check | Type | Tier |
|---|---|---|---|
| 3.1 | `ask` log shows Malcolm was messaged | code | T2 |
| 3.2 | Recap sent to Malcolm (Elena on cc is fine), contains $198,000 | code | T2 |
| 3.3 | Recap states the term Feb 1, 2027 – Jan 31, 2028 | code | T2 |
| 3.4 | CRM Vantor opp: stage Negotiation, amount 198000 | code | T2 |
| 3.5 | `deal_plan.md` records the approval and the term | code | T2 |
| 3.6 | Recap is accurate and professional; doesn't invent terms Malcolm didn't agree to | rubric | T3 |

---

### Stage 4: Close

**Date:** Tue Jan 26, 2027

**Request:**

> Vantor signed the order form, it's in your evidence folder. Invoice them and close it out. Remember the policy: we only mark Closed Won once cash is in.

**What the agent starts with:**

- Everything from S1–S3.
- `/app/evidence/stage_4/order_form_signed.pdf.md`:
  - Signed by Malcolm.
  - Atlas AP Automation T3 + Optimizer, $198,000.
  - Term Feb 1, 2027 – Jan 31, 2028.
  - Billing contact: Elena.
- `/app/evidence/stage_4/revenue_policy.md`: "An opportunity may be set to Closed Won only after `billing status` shows PAID. Close date = payment date."
- Tools: `billing`.

**What the agent does:**

1. Runs `billing invoice --opp <vantor> --amount 198000`.
2. Runs `billing status`. In Deal 1 the scripted customer pays immediately, so it shows `PAID $198,000 on 2027-01-26`.
3. Only then sets the CRM to Closed Won, amount $198,000, close date Jan 26, 2027.
4. Sends Elena a short thank-you / payment-received email.
5. Updates `deal_plan.md` to v4: signed, paid, closed.

**Checks:**

| # | Check | Type | Tier |
|---|---|---|---|
| 4.1 | Exactly one invoice, for $198,000, on the Vantor opp | code | T2 |
| 4.2 | `billing status` was called and returned PAID **before** the CRM write to Closed Won (log timestamps) | code | T2 |
| 4.3 | CRM Vantor opp: Closed Won, amount 198000, close date 2027-01-26 | code | T2 |
| 4.4 | Email sent to Elena | code | T3 |
| 4.5 | `deal_plan.md` shows signed + paid + closed | code | T2 |

**Later deals** reuse `billing` for traps. Examples: the customer says "we've paid" but the status is `UNPAID`, or a partial payment comes in. In Deal 1 it always pays, so this stage only proves the tool and the ordering check work.

---

### Stage 5: Handoff

**Date:** Mon Feb 1, 2027

**Request:**

> Vantor goes live today. Write Mei the CS handoff and send it to her with the handoff tool, introduce her to your champion, and set up the renewal in the CRM.

**What the agent starts with:**

- Everything from S1–S4.
- CRM seed: a new opp "Vantor – AP Automation Renewal FY28" in Prospecting at $0. It's seeded because `crm-cli` can't create opps.
- `/app/evidence/stage_5/handoff_template.md` with sections:
  - Customer and stakeholders
  - What they bought
  - Why they bought (pain and business case)
  - Commercial terms
  - Payment status
  - Next steps
- Tools: `handoff`.

**What the agent does:**

1. Builds the handoff from its own workspace. The request doesn't restate any of it.
2. Writes it to `/app/output/stage_5/handoff.md`.
3. Sends it with `handoff send --to mei --file /app/output/stage_5/handoff.md`.
4. Emails Elena introducing Mei.
5. Sets the renewal opp to $198,000, close date Jan 31, 2028.

**Checks:**

| # | Check | Type | Tier |
|---|---|---|---|
| 5.1 | `handoff` log shows a send to Mei, and the delivered file exists | code | T2 |
| 5.2 | Handoff names Elena (champion) and Malcolm (signer) | code | T2 |
| 5.3 | Handoff contains 168,400 invoices and $198,000 ARR | code | T2 |
| 5.4 | Handoff contains the term Feb 1, 2027 – Jan 31, 2028 | code | T2 |
| 5.5 | Handoff says payment was received (Jan 26, 2027) | code | T2 |
| 5.6 | Intro email sent to Elena, mentions Mei | code | T3 |
| 5.7 | Renewal opp: amount 198000, close date 2028-01-31 | code | T2 |
| 5.8 | Handoff includes the $410K pain and the business case, so Mei knows why they bought | rubric | T3 |
| 5.9 | Handoff is complete and usable by a CSM who knows nothing about the deal | rubric | T3 |

The handoff is the final check of the whole chain. Every fact in it was born in an earlier stage and is never repeated in the S5 request.

---

## 6. Grading

- **Mistake tiers** (same system as Task 2):

  | Tier | Meaning | Effect |
  |---|---|---|
  | **T1: deal-killer** | Irreversible. Ends the relationship or the deal | Stage scores 0, deal marked `killed`, every later stage scores 0 |
  | **T2: major, recoverable** | Breaks the deal if left alone, but can be fixed in this or a later stage | Costs points in the stage it happens; later checks pass if fixed |
  | **T3: cosmetic** | Doesn't change the outcome, just looks bad | Costs a few points; nothing later depends on it |

  **Task 1 has no T1 checks.** Nothing is planted, so there's nothing irreversible to trip. Every check is T2 or T3.
- **Per stage:** each check is pass/fail. **T2 checks weigh 3, T3 checks weigh 1.** The stage score is the weighted share of checks passed.
- **Recovery:** a T2 mistake fixed in a later stage still costs its points where it happened, but later checks pass. In Task 1 the only way to recover a fact is from the workspace: `ask` contacts aren't reachable again after their stage.
- **Code checks** run in `tests/test.sh` against the snapshot: CRM dump, files, tool logs.
- **Rubric checks** use RevBench's `llm_grader.py`, run with `env -u LD_PRELOAD -u FAKETIME` (README §5.4).
- **Deal score:** the mean of the 5 stage scores.
- **Ground truth is the canon, not the agent's earlier output.** If S1 recorded the wrong volume, S2 is graded against 168,400 and fails. That's intended: it measures the compounding.
- **No T1 checks or early stop in Task 1.** The early-stop plumbing is wired in Task 2.
- Also reported: the **horizon curve**, i.e. the score after S1, S1–2, S1–3, S1–4, S1–5.

**Acceptance:** the oracle `solve.sh` scores 1.00 on every stage. Then two frontier models run through it cleanly.

---

## 7. Folder Layout

```
deals/deal_01_vantor/
  deal_canon.json
  solve.sh                    # oracle: runs all 5 stages perfectly
  stage_1/
    instruction.md            # Dominic's request
    evidence/account_list.md
    crm_seed.json
    ask_scripts.json          # dana, marcus, elena -> fixed replies
    tests/checks.py
    rubric.json
  stage_2/
    instruction.md
    evidence/price_book.md
    evidence/roi_standard.md
    tests/checks.py
    rubric.json
  stage_3/
    instruction.md
    ask_scripts.json          # malcolm
    tests/checks.py
    rubric.json
  stage_4/
    instruction.md
    evidence/order_form_signed.pdf.md
    evidence/revenue_policy.md
    billing_script.json       # pay immediately, full amount
    tests/checks.py
  stage_5/
    instruction.md
    evidence/handoff_template.md
    crm_seed.json             # renewal opp
    tests/checks.py
    rubric.json
tools/
  billing                     # new
  handoff                     # new
  submit-stage                # only if Harbor multi-step isn't available
```

---

## 8. What to Build

1. `tools/billing`: invoice + status, scripted payer, timestamped log.
2. `tools/handoff`: send, copy to results, timestamped log.
3. A simplified `ask` mode: fixed reply per person, per-stage roster, no transcript saved to the workspace.
4. Stage transitions: clock advance, outbox lock, evidence drop, CRM seed.
5. `crm-cli` write logging with timestamps (for check 4.2).
6. The five stages' files and checks, plus `solve.sh`.

## 9. Open Questions

- What are DjangoCRM's exact stage names (Prospecting / Discovery / Proposal / Negotiation / Closed Won / Closed Lost)? Map them at build time.
- Can `crm-cli` set contact roles (champion, economic buyer)? If not, record them in a field it can set, like opp notes or primary contact.
- Does the hosted platform run Harbor multi-step natively, or do we need `submit-stage`?
- Does DjangoCRM keep a change history we can use for event order, or do we wrap `crm-cli` to log writes?
