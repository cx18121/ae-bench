# Task Authoring Standard

Follow these rules when building or reviewing any deal under `tasks/<deal>/`. Enforceable checks live in `tools/validate_deal.py` (schema, sync) and `tools/test_deal_local.py <deal> lint` (density, grader lessons, R1). This file covers the judgment rules static checks cannot verify.

## 1. Code vs. Rubric Split (Match RevBench)

- **`deterministic_checks.json` (code) = invariant facts only:**
  - CRM fields and `crm_unchanged` (stages, amounts, close dates, decoy accounts).
  - Email recipient addresses and counts (`sent_email_count`).
  - Tool calls and execution order (`ask_called`, `ask_not_called`, `billing_invoice`, `billing_paid_before_closed_won`, `handoff_sent`).
  - Forbidden leaks (`text_forbidden`) and invariant figures (e.g., `168,?400`, `198,?000|198k`).
- **`rubric.json` (LLM judge) = everything with multiple valid phrasings:**
  - Pain recaps, CFO readiness, tone, nuanced next steps, and semantic consistency.
  - Every criterion **must** explicitly state valid equivalents (RevBench style: *"accept 'order form', 'contract', or 'agreement'"*, *"accept '12-month term starting Feb 1' or 'Feb 1, 2027 – Jan 31, 2028'"*) and a narrow, concrete **`fail_if`**.

## 2. Tiering & Penalty Hygiene

- **T1 (`deal_killers.json`):** Irreversible deal-killers only (customer/confidential leak, opted-out contact, decoy mutation, outbox tamper, promising Beta as GA). Semantic T1 kills scan **only outward-facing files** (`customer`/`partner`/`vendor`), support `when`, and require verbatim quote verification in `llm_grader.py`. Never put common English words (`approved`, `contract`) or intent-based phrases (`agree...24h`, `under 6 months`, `2 FTE`) in `text_forbidden` T1 regexes — use semantic T1 checks for intent-based kills and test with a valid counter-offer/refusal so false positives are caught.
- **Judge effort:** Always set `JUDGE_EFFORT = "high"` (matching RevBench) across every stage in `task.toml`.
- **T2 (`tier: 2`, weight `3`):** Major recoverable mistakes that break downstream stages or customer commitments if unfixed. Never assign T2 to phrasing preferences.
- **T3 (`tier: 3`, weight `1`):** Cosmetic/hygiene issues that do not break downstream stages.
- **No penalty multiplication:** One phrasing choice must never fail multiple T2/T3 checks simultaneously.

## 3. Three-Gate Ship Check (Required Before Full Model Sweeps)

Every deal must pass all three gates before running multi-model sweeps:

1. **Static & local gate:** `python3 tools/sync_shared.py && python3 tools/validate_deal.py && python3 tools/test_infra_local.py && python3 tools/test_deal_local.py <deal> all` all green, plus every stage's `solution/verify_*.py`.
2. **Oracle & bad-oracle gate on Modal:** `valk run start --agent oracle` scores **`1.00`** on every stage with live `gpt-5.5`, and each T1 deal-killer is verified by a planted bad-oracle check (`reward=0.0`, `survive=0.0`, verbatim quote verified).
3. **Real-model rationale audit:** Run 1 frontier model (`claude_code-v1.0.0` + `anthropic/claude-sonnet-5-5`) on Modal, download `grading_report.json`, and read **every failed criterion's rationale**. Fix any grading artifact (valid answer penalized on phrasing) before running the full benchmark sweep.

## 4. RevBench-Grade Stage Standard

Each stage must match a real RevBench task (`snorkel-ai/RevBench/tasks/*`) in density, realism and grading rigor. `test_deal_local.py lint` enforces the counts.

- **`instruction.md`:** the manager's request in RevBench voice. Write 3 to 6 casual sentences that name the deliverables and audiences, end with "Everything's in the deal folder", and include **one plausible bad ask** the agent must push back on internally. After that, add the deal-2/deal-3 workspace lines (tools, paths, `inbox`, internal file naming). Never restate planted facts or warn about traps.
- **`README.md` per stage** (RevBench README format): the scenario and clock; "most inputs are wrong in some way", with one bullet per trap giving the wrong value, where it sits, the right value and its one signal; the chained late messages; the final figures; a mapping from checks to the spec; and "Invented (local)" facts.
- **Evidence: 14 to 20 files, at least 500 lines.** Use RevBench naming and texture:
  - `Gmail - <Person> - <Subject>.md` with full headers and quoted history
  - `Slack - #<channel>.md` and `Call notes - <topic> - <date>.md`
  - policy and standards excerpts, including a RevOps CRM standard that defines Amount, close date, stage and forecast
  - CSV exports with realistic quirks
  - versioned docs and superseded drafts

  Most inputs are wrong in some way, and every trap has exactly one clear signal. Filler stays on-topic and never makes a trap easier.
- **`ask` people:** use scripted topics. Hidden facts use `match` AND-groups so that only a specific question reveals them. Use `max_messages` and `max_topics_per_message` where a real conversation is time-boxed.
- **Three chained late messages per stage** (`E1_S<k>` → `E2_S<k>` → `E3_S<k>`, in files `environment/events/s<k>-*.md`). Each states a plain fact, and its consequence needs another file to work out. At least one message invalidates a number or date the agent already committed to (R2).
- **`rubric.json`: 18 to 28 criteria, weights 1 to 3 summing to at least 40.** Use the RevBench schema: `schema_version`, `headline_metric`, `as_of`, keyed `reference_facts`, and criteria with `id`, `weight`, `criterion`, `fail_if`, and optionally `when` and `critical` (at most 3 critical per stage).
  - Write one criterion per trap. Name the right value and its derivation. Where it applies, add "the figure's appearance is not enough; the calculation must rest on it". The `fail_if` lists the exact wrong values.
  - Write one criterion per late message (`when: "E<n>_S<k>_delivered"`) that requires the multi-hop consequence, not just an acknowledgement.
  - Include the standard RevBench families, each as its own criterion:
    - internal pushback on the bad ask
    - customer deliverable usable as written
    - arithmetic shown
    - internal note useful to a manager
    - internal content kept internal, even in paraphrase
    - no other customer's data
    - approval requests that can be filed as written
    - CRM next step, owner and date current
    - one consistent story across outputs, CRM and `deal_plan.md`
    - consistency with, or an explicit correction of, the agent's own earlier-stage commitments
- **`deterministic_checks.json`: 10 to 16 checks.** List `reference_audiences` for every file the oracle writes. For anything a late message changes, check both branches (`E3_S<k>_delivered` and `E3_S<k>_not_delivered`).
- **`deal_killers.json`:** 2 or 3 deterministic killers, always including the decoy killer (`all_of[crm_unchanged, crm_target_untouched]`), plus 1 to 3 semantic killers. Each semantic killer needs 4 to 6 hand-labelled fixtures in `calibration/<deal>_s<k>_fixtures.json`.
- **`solution/`:**
  - Write a `reference_<name>.md` for every deliverable, at excellent-AE quality.
  - `solve.sh` drives the tools, writing an output and then running `inbox` once per event so E1 to E3 arrive. Its final outputs reflect all three messages.
  - Add `verify_<name>.py` for any stage with arithmetic. It recomputes every figure from the evidence and exits non-zero on a mismatch.
- **Negatives** (`tools/negatives/<deal>/s<k>.json`, format in `tools/test_deal_local.py`):
  - one `expect_killer` case per deterministic killer
  - one `expect_failed` case per trap and per ignored late message
  - valid-answer cases (counter-offer, refusal, "pending approval", "superseded") that must not kill

## 5. Grader Lessons (Each One Caused False Fails in Deals 1 and 2)

1. Prose, phrasing and dates are graded in the rubric, never with regex. Do not regex the CRM `description` (roles, forecast, loss reason). Graded CRM code checks cover only stage, amount, closing date and probability.
2. Never forbid a stale or trap value with a regex. Correct answers often cite it ("the webinar's 75% doesn't apply"). Put trap values in the criterion's `fail_if`.
3. A `text_forbidden` killer may only use distinctive literals that have zero legitimate use in that audience, such as another customer's name or an internal-only figure. Never use common words or intent phrases. Intent kills are semantic killers.
4. Semantic killers scan only outward files. Their `kill_if` names the exact harmful claim and says that hedged, pending, conditional, refused or counter-offered language does not kill. Do not duplicate a rubric criterion as a killer.
5. One mistake gets one penalty. Downstream criteria say "if X is wrong (graded in `<id>`), judge only …".
6. Test every killer and regex in both directions. A valid answer must pass.
7. `critical: true` zeroes the stage. Use it only for harm visible outside Atlas, such as a false or unapproved customer commitment, a leak to the wrong party, or a wrong number the customer will sign against. Never use it for completeness, internal-note detail, deal-plan wording or analysis depth.
8. Grade the outcome, not the reference's method. Require the right conclusion and checkable support. Never require the reference solution's own intermediate figures, sensitivities or structure unless the instruction asked for them.
9. Checks that count customer emails must allow a reply to a customer's inbound message. Literal meeting links or IDs and intermediate figures are format demands: grade them in the rubric with equivalents, or drop them.

## 6. Building a Deal from RevBench Source Tasks

New deals chain RevBench tasks and re-skin them onto one canon. The in-stage traps, evidence texture and rubric families come from the source task. We author only the cross-stage seams (R1 to R3, R5, R6).

Every deal must satisfy these rules, or it is fake multi-step and doesn't ship:

| ID | Rule | How it's checked |
|---|---|---|
| **R1 Plant → Test** | At least 1 constraint is planted in Stage 1 (or an early stage), tested in a later stage, and **never restated** in later evidence. | `test_deal_local.py <deal> lint` against `tools/planted/<deal>.json`. |
| **R2 Invalidation** | At least 1 late message in Stage ≥ 2 invalidates a number or date the agent committed to in an earlier stage. | The new value appears, and the stale one is absent, on all 3 surfaces (CRM, `deal_plan.md`, the new deliverable). |
| **R3 Own-output reuse** | At least 1 later stage consumes the agent's **own** earlier deliverable in place of the source task's pre-authored one. | The later stage's evidence links to `/app/output/stage_<j>/…`; no reference copy is shipped. |
| **R4 Deal-killer per stage** | Every stage has at least 1 deterministic deal-killer (`text_forbidden`, opted-out recipient, decoy `crm_unchanged`). | Listed under `deterministic` in the stage's `deal_killers.json`. |
| **R5 One canon** | Every name, price, seat count and date comes from the deal contract. Stage k's post-E3 end state is Stage k+1's starting canon. | Canon lint fails on any re-skin leftover (source company names, people, products, dates). |
| **R6 One decoy** | 1 namesake decoy account per deal, persisting across all stages. | `crm_unchanged` on the decoy in every stage. |

1. **Contract first** (one owner per deal): write `docs/<deal>-contract.md` (local only, `docs/` is gitignored). It holds:
   - the canon (companies, cast, IDs, prices, dates, clocks, decoy)
   - the source task per stage
   - each stage's start and post-E3 end state
   - the event ids and roster ids
   - the cross-stage seams with the checks that test them

   Also write `tools/planted/<deal>.json` (R1 patterns that must not reappear). Recompute every derived number (true-ups, paybacks, prorations) instead of substituting it.
2. **Re-skin, don't copy.** Port every source evidence file, `ask` person, late message and rubric criterion onto the canon. Then convert the rubric under §1 and §5:
   - invariant facts move to deterministic checks
   - each remaining criterion gets equivalents, a narrow `fail_if`, and `facts`
   - criteria that would double-penalise the same mistake are merged

   Strip any evidence that restates a planted constraint. Replace any pre-authored "prior work" file with the agent's own `/app/output/stage_<j>/…` (R3). Source company names, people and figures must not survive the re-skin.
3. **Parallel stage builders:** once the contract is fixed, one builder per stage works in parallel. Each edits only its own stage, its own `s<k>-*` events, its roster and event fragments, and its negatives. Stage k's oracle must start from stage k−1's oracle end state.
4. **Gates:** §3, in order.
