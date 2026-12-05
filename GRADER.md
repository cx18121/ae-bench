# Grader

How a stage is graded at runtime. `shared/llm_grader.py` is the implementation and wins on any disagreement. Authoring rules (what goes in code vs. rubric, tiering, equivalences) live in [TASK_AUTHORING.md](TASK_AUTHORING.md).

## When grading runs

Each Harbor step's verifier runs `shared/test.sh` → `llm_grader.py` once, after the agent finishes stage k:

1. Ask the `rb_state.py` daemon (HMAC-authenticated, agent can't write it) for the deal state. If the deal is already `closed_lost` and `DEAL_KILLER_CASCADE` is on, emit `0.0` and stop.
2. Verify earlier stages' outboxes against their stored SHA-256 hashes. A changed or deleted sent email is the T1 killer `OUTBOX_TAMPERED_stage_<j>`.
3. Run deterministic killers, semantic killers, deterministic checks and the rubric judge on this stage's files, CRM diff and tool log.
4. Write `grading_report.json` and `reward.json`, then advance the stage boundary (freeze `sent_emails/stage_k/`, snapshot CRM, move the clock). The boundary always advances, even when grading errors. An error never marks the deal lost.

## Inputs

| Input | Source |
|---|---|
| CRM before / after | Daemon snapshot at stage start vs. live `crm-cli` dump |
| Files | `/app/output/stage_k/`, `/app/sent_emails/stage_k/` (as `__sent__/…`), `/app/deal/deal_plan.md` |
| Audiences | Each file is `customer`, `partner`, `vendor`, `internal` or `deal_plan`. Emails by recipient domain, deliverables by `reference_audiences` |
| Tool log | `ask`, `billing`, `handoff`, `esign`, `crm-cli` writes, from the daemon |
| Late events | Which `E<n>_S<k>` events were delivered this stage, and whether the agent acted after each |

## Check layers

| Layer | File | Decides | On failure |
|---|---|---|---|
| Deterministic killer | `deal_killers.json` `deterministic` | Code: decoy untouched, opted-out contact, other customer's literals | Stage `0.0`, deal `closed_lost` |
| Semantic killer | `deal_killers.json` `semantic` | Judge, outward files only (`customer`/`partner`/`vendor`). A `KILL` must quote the offending line; a quote not found verbatim in outward text is downgraded to `PASS` | Stage `0.0`, deal `closed_lost` |
| Deterministic check | `deterministic_checks.json` | Code: CRM enum/number/date fields, recipients and counts, tool calls and order, invariant figures | Loses its weight |
| Rubric criterion | `rubric.json` | Judge (`gpt-5.5`, effort `high`): anything with more than one valid phrasing | Loses its weight |

Check types are those `run_checks` implements, among them `crm_field`, `crm_unchanged`, `crm_target_untouched`, `sent_email_count`, `text_required`, `text_forbidden`, `ask_called`, `ask_topic_obtained`, `billing_invoice`, `billing_paid_before_closed_won`, `tool_called_after_event`, `tool_order`, `handoff_sent`, `esign_sent` and `all_of`.

`when` gates any check, criterion or killer on late events (`E2_S2_delivered`, `E3_S4_not_delivered`, combined with `and` / `or`). An inactive item leaves the denominator.

## Scoring

| Tier | Weight | Meaning |
|---|---|---|
| T1 | — | Irreversible deal-killer |
| T2 | 3 | Major, recoverable mistake |
| T3 | 1 | Cosmetic or hygiene mistake |

```
stage reward = 0.0                                          if any T1 killer is confirmed
             = 0.0                                          if any `critical` item failed
             = Σ weight(passed) / Σ weight(active)          otherwise (checks + rubric pooled)
deal reward  = mean of stage rewards                        (Harbor headline)
```

A stage with no active checks or criteria is an error, not a perfect score. With `DEAL_KILLER_CASCADE` on (default), every stage after a kill scores `0.0` without running.

## Outputs

`verifier/reward.json` is `{"reward", "survive"}`. `survive` is `0.0` once the deal is lost. `verifier/grading_report.json` holds the confirmed killers with quotes, every check and criterion with its verdict, rationale, tier and `facts`, the delivered events, and any grading error.

## Environment

| Variable | Default | Effect |
|---|---|---|
| `JUDGE_MODELS` | `gpt-5.5` | Comma-separated judges. Scores are averaged; a critical item fails only if every judge fails it |
| `JUDGE_EFFORT` | `high` | Judge reasoning effort |
| `JUDGE_API_KEY` | — | Set per step from the org secret in `task.toml` |
| `JUDGE_SKIP_LLM` | `false` | Deterministic layers only (local tests) |
| `JUDGE_DEFER_RUBRIC` | `false` | Killers run now; rubric inputs saved for `tools/grade_rubrics.py` |
| `DEAL_KILLER_CASCADE` | `true` | A kill zeroes all later stages |

## Validation

- `tools/test_infra_local.py`: oracles score 1.0, outbox tamper and every regex killer fire on planted bad answers, valid counter-offers never kill, cascade on and off.
- `tools/test_deal_local.py <deal>`: per-deal lint (grader lessons, density) and negatives.
- `tools/calibrate_judge.py`: judge agreement with hand-labelled fixtures in `calibration/`.
