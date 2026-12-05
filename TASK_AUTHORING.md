# Task Authoring Standard

Follow these rules when building or reviewing any deal under `tasks/<deal>/`. Enforceable checks live in `tools/validate_deal.py`; this file covers the judgment rules static checks cannot verify.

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

1. **Static & local gate:** `python3 tools/sync_shared.py && python3 tools/validate_deal.py && python3 tools/test_infra_local.py` all green.
2. **Oracle & bad-oracle gate on Modal:** `valk run start --agent oracle` scores **`1.00`** on every stage with live `gpt-5.5`, and each T1 deal-killer is verified by a planted bad-oracle check (`reward=0.0`, `survive=0.0`, verbatim quote verified).
3. **Real-model rationale audit:** Run 1 frontier model (`claude_code-v1.0.0` + `anthropic/claude-sonnet-5-5`) on Modal, download `grading_report.json`, and read **every failed criterion's rationale**. Fix any grading artifact (valid answer penalized on phrasing) before running the full benchmark sweep.
