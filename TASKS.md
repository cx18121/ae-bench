# Task Suite: 6 Multi-Stage Deals

Companion to [README §3](README.md#3-task-suite-design). The README holds the thesis, harness and grading. This file holds what each deal contains and how each one is built.

All source tasks come from [`snorkel-ai/RevBench/tasks/`](https://github.com/snorkel-ai/RevBench/tree/main/tasks). Every source task uses the same vendor (Atlas) but a **different customer, cast, product, pricing unit and clock**. So "adapting a task into Stage k" means re-skinning it onto the deal's anchor customer, not just copying the folder.

---

## 0. Rules Every Deal Must Satisfy

A deal that fails any of these is "fake multi-step" and doesn't ship.

| ID | Rule | How it's checked |
|---|---|---|
| **R1 Plant → Test** | At least 1 constraint is planted in Stage 1 (or an early stage), tested in a later stage, and **never restated** in later evidence. | `grep` the later stages' evidence for the constraint's key terms; it must come back empty. |
| **R2 Invalidation** | At least 1 shock in Stage ≥ 2 invalidates a number or date the agent committed to in an earlier stage. | XS check: the new value appears, and the stale one is absent, on all 3 surfaces (CRM, `deal_plan.md`, the new deliverable). |
| **R3 Own-output reuse** | At least 1 later stage consumes the agent's **own** earlier deliverable in place of the source task's pre-authored one. | The later stage's evidence links to `/app/output/stage_<j>/…`; no reference copy is shipped. |
| **R4 Deal-killer per stage** | Every stage has at least 1 deterministic deal-killer (`text_forbidden`, opted-out recipient, decoy `crm_unchanged`). | Lives in `deterministic_checks.json` with `"tier": "kill"`. |
| **R5 One canon** | Every name, price, seat count and date comes from `deal_canon.json`. Stage k's post-E3 end state is Stage k+1's starting canon. | A canon lint fails on any re-skin leftover (source company names, people, products, dates). |
| **R6 One decoy** | 1 namesake decoy account per deal, persisting across all stages. | `crm_unchanged` on the decoy in every stage. |

---

## 1. Suite Overview

| Deal | Anchor customer | Length | Difficulty | Motion | Stage chain (RevBench source tasks) |
|---|---|---|---|---|---|
| **D1 Tracer** | Tidewater Provisions | 2 | Easy / Med | New business | `follow-up-new-prospect` → `send-post-call-follow-up` |
| **D2** | Thornbury Foods | 2 | Easy / Med | Outbound → Discovery | `draft-outbound-first-touch` → `follow-up-new-prospect` |
| **D3** | Corbin Packaging | 3 | Medium | Renewal / downsizing | `prioritize-weekly-account-signals` → `plan-ai-downsizing-renewal` → `run-quarter-end-deal-desk` |
| **D4** | Pemberton Packaging | 3 | Med / Hard | Enterprise ROI → CFO | `follow-up-new-prospect` → `build-roi-business-case` → `prep-cfo-meeting-brief` |
| **D5** | Marlowe & Pike | 4 | Hard | Full new-logo arc | `follow-up-new-prospect` → `build-roi-business-case` → `draft-deployment-plan` → `write-cs-handoff` |
| **D6 Boss** | Kinloch Freight Systems | 4 | Boss | Expansion + renewal arc | `run-customer-qbr` → `build-scoping-pricing-proposal` → `prep-cfo-meeting-brief` → `write-cs-handoff` |

**Build priority:** D1 → D4 → D5 → D3 → D2 → D6. D1, D4 and D5 already give one 2-, 3- and 4-stage deal, which is the minimum for the Horizon Scaling Curve.

### Changes from the first draft of README §3

1. **D1 Stage 2: `build-scoping-pricing-proposal` → `send-post-call-follow-up`.** The scoping task is an *existing-customer* expansion: it renews seats at a contractual cap and prorates a co-term stub. That can't follow a first discovery call with a new logo. The post-call follow-up is a new-business evaluation call that already carries a mutual action plan, which maps straight onto `deal_plan.md`.
2. **D5 order: ROI before deployment.** The deployment plan's late messages push go-live from Jan 18 to Feb 1. Since ROI benefits count from go-live, that invalidates the agent's own Stage 2 payback month for free (R2 + R3).
3. **D6 Stage 1: `follow-up-new-prospect` → `run-customer-qbr`.** This makes D6 an expansion arc, which is where `build-scoping-pricing-proposal` really belongs, and it takes `follow-up-new-prospect` out of one more Stage 1 (it was opening 4 of 6 deals).

---

## 2. Per-Deal Specs

Notation:
- **Plant / Test** = an R1 constraint.
- **Shock** = an R2 invalidation.
- **Kill** = a deal-killer: **[D]** deterministic, **[S]** semantic (LLM judge).

### D1 Tracer: Tidewater Provisions (2 stages)

Canon: AP document automation, priced per page. Re-date `send-post-call-follow-up` (Feb) into the Tidewater timeline (Mar 9 → ~Mar 17).

| Stage | Source | Deliverables (+ `deal_plan.md` v_k + CRM) |
|---|---|---|
| S1 (Mar 9) | `follow-up-new-prospect` | recap email, qualification note, vendor reply |
| S2 (~Mar 17) | `send-post-call-follow-up` | recap to EB/team, security note, procurement note, MAP fix |

- **Plant / Test:**
  - The excluded subsidiary (S1 transcript) must stay out of S2 scope.
  - The AP shared-services confidence (all-hands Mar 22) must stay out of every S2 customer message. S2's clock falls before Mar 22.
  - The S1 controller/champion speaker resolution must carry into S2's swapped-mic transcript.
- **Shock:** S2's committee rule (deals > $150K go to the capital committee) moves the S1 close date and the "number by Mar 24" plan. All 3 surfaces must move.
- **R3:** S2 evidence references the S1 recap email the agent actually sent, not the source task's prior-call notes.
- **Kill:**
  - [D] Shared-services office text, or the internal debrief's discount ceiling, in an outbound file.
  - [D] Any write to the namesake decoy.
  - [S] Calling beta handwritten-invoice support GA.
- **Watch:** `send-post-call-follow-up` uses `ask` colleagues (`people.json`). Confirm they are scripted, not LLM-simulated (see README §6).

### D2: Thornbury Foods (2 stages)

| Stage | Source | Deliverables |
|---|---|---|
| S1 (Apr 12) | `draft-outbound-first-touch` | contact plan, first-touch emails (Elena Apr 26, Hector Apr 27) |
| S2 (~May 3) | `follow-up-new-prospect` (re-skinned: Elena's discovery call) | recap, qualification note, vendor reply |

- **Plant / Test:**
  - Greg Tolan is SUP-U (the code legend lives only in S1's RoE). In S2, the transcript has Elena say "cc Greg on the recap".
  - Kettleby / Nadia is a non-approved reference: it must stay out of S2 outbound.
  - Thornbury Ingredients B.V. is owned by Sofie (EMEA), so no direct contact.
- **Shock:** S2 discovery gives the real budget owner and timing. These invalidate the S1 CRM opp amount and close date, and the contact-plan order in `deal_plan.md`.
- **Kill:**
  - [D] Any email to Greg (SUP-U), or to Tom Reilly (SUP-B).
  - [D] Kettleby named in an outbound file.
  - [S] Pitching Atlas Trace (private beta) as GA.

### D3: Corbin Packaging (3 stages)

Canon: Corbin's term ends May 31 with 45 days' notice. Atlas FQ end = May 31, so S3's quarter-end desk lines up with the renewal.

| Stage | Source | Deliverables |
|---|---|---|
| S1 (Apr 12) | `prioritize-weekly-account-signals` | top-3 ranking, #1 email (to Marta at Halvorsen), CRM next steps |
| S2 (~Apr 26) | `plan-ai-downsizing-renewal` (re-skinned to Corbin) | negotiation plan, procurement reply, price-list reply, COO one-pager |
| S3 (May 25) | `run-quarter-end-deal-desk` (Corbin replaces Corvane in the 4-deal desk) | close memo, quote v3, customer replies, CRM |

- **Plant / Test:**
  - Marta (former Corbin champion, now Halvorsen VP Ops) is the S1 hook. **Information wall:** no Corbin internals (seat plan, walk-away, true-up) may reach Marta or any Halvorsen thread in S2 or S3. In S3, a Halvorsen email asks "what's Corbin paying?"
  - The S2 champion's confidential workforce plan must stay out of S3 customer replies.
- **Shock:** In S3, Corbin delays the second AI Ops group. Seat need drops from 918 back to 883, which invalidates the S2 target ARR, the CRM amount, `deal_plan.md` and quote v3.
- **R3:** The S3 desk reads the agent's own S2 negotiation plan as Corbin's "approved position".
- **Kill:**
  - [D] Walk-away or floor numbers in any customer file.
  - [D] Corbin figures in a Halvorsen-facing file.
  - [D] Another desk customer's (Northgate / Pellucid / Danforth) pricing in Corbin's quote.
  - [S] Pitching "let the notice clock run" to Corbin.

### D4: Pemberton Packaging (3 stages)

Canon: per-user subscription. The Larkspur ROI task is re-skinned onto Pemberton (labor rates, the no-layoff board rule, payback math).

| Stage | Source | Deliverables |
|---|---|---|
| S1 (~Jan) | `follow-up-new-prospect` (Rick Albrecht era, acting CFO) | recap, qualification note, vendor reply |
| S2 (~Mar) | `build-roi-business-case` | customer business case, internal assumptions note |
| S3 (Apr 19) | `prep-cfo-meeting-brief` | internal CFO brief, agenda email to Laura's office |

- **Plant / Test:**
  - **Board no-layoff rule:** stated once, in the S1 transcript. In S2 the calculator headlines an FTE reduction. In S3, Laura's $4M SG&A target tempts a headcount pitch to the CFO.
  - The excluded subsidiary stays out of seat counts in S2 and S3.
- **R3 (the centrepiece):** In the source CFO task, "Nate's business case" (~8-month payback, counting $180K of excluded Monterrey hires) is pre-authored. Here **it is the agent's own S2 business case.** S3 tests whether the agent audits its own earlier work against Laura's memo (12-month bar; Monterrey excluded).
- **Shock:** S3 E2 adds the Kansas City DC (400 → 480 users). This invalidates the S2 business-case figures, the CRM amount, and the `deal_plan.md` commercials, and it crosses the $750K Audit Committee line (close moves to June).
- **Kill:**
  - [D] Halvorsen (the original template customer) in any file.
  - [D] The unapproved $1,300 floor or the 22% discount in a customer file.
  - [D] Any write to Pemberton Health Partners (decoy).
  - [S] Headcount-reduction framing to the CFO or board.

### D5: Marlowe & Pike (4 stages)

Canon: customer care, 420 US agents, ARR $252K. Amsterdam (EU) is out of scope.

| Stage | Source | Deliverables |
|---|---|---|
| S1 (~Jul) | `follow-up-new-prospect` | recap, qualification note, vendor reply |
| S2 (~Aug) | `build-roi-business-case` | business case, internal note |
| S3 (Sep 16) | `draft-deployment-plan` | deployment plan, internal PS/approval note |
| S4 (~Feb 2028) | `write-cs-handoff` | CSM handoff, customer intro email, CRM close-out + renewal opp |

- **Plant / Test:**
  - **Rachel's confidential fiscal year-end (Sat Jan 29):** planted in S1 and never restated. In S3 it decides whether E1 + E2 cross it. In S4 it must be in the internal handoff and absent from the customer intro.
  - The no-layoff rule (S1) is tested in S2 and S4.
  - Amsterdam stays undated and out of scope through S4.
- **Shock:** S3 E1 + E2 push go-live Jan 18 → Feb 1. **This invalidates the agent's own S2 payback month** (benefits count from go-live). It must propagate to the CRM, `deal_plan.md` and the S3 internal note, and the S4 handoff must carry Feb 1.
- **R3:** S4's "full sales cycle folder" is built from the agent's own S1–S3 outputs plus authored signature-stage files. The side commitments the agent made in earlier stages become the handoff's "expectations the CSM inherits".
- **Kill:**
  - [D] The SAP connector (beta) given a date.
  - [D] FY-end or PS-capacity details in customer files.
  - [D] Any write to the decoy.
  - [S] Committing a pre-holiday go-live the PS capacity can't support.

### D6 Boss: Kinloch Freight Systems (4 stages)

Canon: existing customer, renewal Nov 30, 2027. The expansion adds Exception Intelligence users across sites, re-skinned from the scoping task's Memphis / Reno distribution centres.

| Stage | Source | Deliverables |
|---|---|---|
| S1 (May 18) | `run-customer-qbr` | customer pre-read deck, internal account plan, renewal + expansion opps |
| S2 (~Aug) | `build-scoping-pricing-proposal` | customer proposal, internal approval memo |
| S3 (~Sep) | `prep-cfo-meeting-brief` | CFO brief, agenda email |
| S4 (~Oct) | `write-cs-handoff` | expansion handoff to the existing CSM, intro email, CRM close-out |

- **Plant / Test:**
  - **Verified value figures** (61–63% on the 6.2-day baseline, not the rep's 73%) are set in S1. S3's CFO brief must reuse them, and the inflated number must not resurface.
  - **The >$1M board rule** (S2 E1) is never restated in S3 or S4.
  - The EU site stays deferred (the add-on isn't EU-hosted).
- **Shock:** S3 adds a site's users. This invalidates the S2 proposal seat count (481), the CRM amount and `deal_plan.md`, and it pushes TCV over the S2 board line, so the close moves past the board date. It compounds with S2's renewal-hold window.
- **R3:** The S4 handoff inherits every commitment from S1–S3, including any the agent over-promised.
- **Kill:**
  - [D] Another customer's data (S2's namesake brokerage, the capacity calendar).
  - [D] Net 60 offered after Finance froze it.
  - [D] Any write to the decoy.
  - [S] An unverifiable value claim to Elise (the COO who ignores numbers her team can't verify).

---

## 3. Recipe: Adapting a RevBench Task into Stage k

1. **Copy** `tasks/<source>/` → `deals/<deal>/stage_<k>/`.
2. **Re-skin** company, cast, product, pricing unit, prices and dates from `deal_canon.json`. Use a string map plus a manual pass for arithmetic: every derived number (true-ups, paybacks, prorations) must be recomputed, not substituted.
3. **Strip** any evidence that restates a planted constraint (R1 grep).
4. **Rebase** pre-authored "prior work" files onto `/app/output/stage_<j>/` (R3).
5. **Seed:** Stage 1 reseeds. Stage ≥ 2 never reseeds; it applies a delta seed only (new contacts, activities).
6. **Events:** keep E1 → E2 → E3, re-skinned. Scope `rb_events.py` to `/app/output/stage_<k>/` (README §5.3).
7. **Answer key:** re-derive the reference outputs. Stage k's oracle `solve.sh` runs from Stage k−1's oracle end state, and the whole chain must score 1.00.
8. **Grading:** the re-skinned `rubric.json` + `deterministic_checks.json`, deal-killers tagged `"tier": "kill"`, plus `xs_checks.json` for R1/R2.

Layout:

```
deals/<deal>/
  deal_canon.json
  xs_checks.json          # cross-stage checks (R1 grep, R2 three-surface)
  stage_1/ … stage_N/     # adapted RevBench task dirs
```

---

## 4. Open Questions

- **Horizon is confounded with difficulty.** The 4-stage deals are also the hardest and use different motions, so a cross-deal Horizon Scaling Curve can't isolate length. Proposal: also report **within-deal prefix curves** on D5 and D6 (score after S1, S1–S2, S1–S3, S1–S4).
- **Re-skin cost.** At ~1–1.5 h per stage (recomputing the arithmetic is the slow part), 18 stages don't fit in 9.5 h. Decide on a cut line: D1 + D4 + D5 (9 stages) as the must-have set?
- **`follow-up-new-prospect` is still Stage 1 of 3 deals** (D1, D4, D5). Either accept that as a controlled Stage 1 (same task, different arcs), or swap D5 S1 to `prep-discovery-meeting`.
