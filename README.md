# Multi-Step Revenue Eval

**Event:** Cornell Frontier AI Evals Hackathon (Revenue Track, sponsored by Rox)  
**Base Runtime:** [`snorkel-ai/RevBench`](https://github.com/snorkel-ai/RevBench) (Harbor `[[steps]]` + DjangoCRM)

## Core Premise

Production sales agents today run as isolated single-step bots. This benchmark evaluates **state continuity under irreversible commitments** for one Account Executive (AE) agent owning an enterprise B2B deal across episodic stages.

Unlike multi-step coding benchmarks where bugs are debuggable in later steps, enterprise sales splits errors into **irreversible commitments** (deal-killers that terminate the deal) and **recoverable internal friction** (stale CRM records, omitted deal-plan facts) that compounds across stages unless repaired.

## Architecture Contract

- **Fresh context, persistent world:** Each Harbor `[[steps]]` stage starts in a fresh conversation on the same container (Live CRM, `/app/deal/deal_plan.md`, frozen `/app/sent_emails/stage_<k>/`, accumulating `/app/evidence/stage_1..k/`, and AE CLI tools).
- **Verifier owns the trust boundary:** Irreversibility (outbox SHA-256 hashes), stage progression (clock, CRM snapshots, per-stage `ask` rosters and optional events), and kill state live in the HMAC-authenticated `rb_state.py` daemon and step verifiers, never in agent-writable files.
- **One owner per concern:**

| Path | Owns |
|---|---|
| `shared/` | Canonical container runtime, AE CLIs, and multi-stage verifier. |
| `tools/` | Deal scaffolding, shared-file sync, static validation, and local end-to-end tests. |
| `tasks/` | Self-contained Harbor `[[steps]]` task folders pushed directly to Valkyrie. |
| `GRADER.md` | How a stage is graded at runtime: check layers, tiers, scoring, outputs. |
| `TASK_AUTHORING.md` | Code-vs-rubric split, equivalence rules, and 3-gate deal ship checklist. |
| `TASKS.md`, `task*.md`, `docs/` | Deal design specs and build briefs. |

## Results

Full tables (regenerated from finished Valkyrie runs): [`results/RESULTS.md`](results/RESULTS.md), raw rows in
[`results/runs.csv`](results/runs.csv) and [`results/summary.csv`](results/summary.csv).

![Deal score by model and context mode](results/deal_score.png)
![Funnel survival](results/survival.png)

- **Deal score:** mean stage score across the deal; stages after a deal-killer score 0.
- **DealWin%:** share of deals never killed and graded without errors.
- **Funnel survival:** share of deals still alive after each stage.
- **Context modes:** `fresh` (new conversation each stage), `resume` (one conversation, harness auto-compacts),
  `specialized` (fresh + a researched specialist prompt per stage). Same tasks and grader in every mode.

## Reproduce

You need a Valkyrie account, a Modal workspace, an Anthropic and/or OpenAI API key (agents), and an OpenAI key with
gpt-5.5 access (the LLM judge).

```bash
# 1. CLI + your own org
uv tool install valkyrie-cli && valk login
valk org create <your-org>                      # or: valk org use <your-org>

# 2. Sandboxes on Modal (token from modal.com/settings/tokens)
echo '{"MODAL_TOKEN_ID":"ak-...","MODAL_TOKEN_SECRET":"as-...","runtime":"vm"}' > modal.json
valk secret set modal-credentials < modal.json && rm modal.json
valk provider set modal modal-credentials && valk provider default modal

# 3. Keys (prompted, hidden). The verifiers read the judge key from the org secret `openai-api-key`
valk secret set openai-api-key
valk secret set anthropic-api-key

# 4. Push the tasks and the two harnesses
valk dataset push multistep-revenue/eval-v1 ./tasks
valk agent push agents/claude_code_ctx && valk agent push agents/codex_ctx

# 5. Sanity check: the reference solutions must score 1.00 on every stage
valk run start --agent oracle --dataset multistep-revenue/eval-v1 --provider modal --follow

# 6. One cell of the sweep (repeat per model x context mode; label as sweep-<model>-<mode>)
valk run start --agent claude_code_ctx-v1.0.0 --dataset multistep-revenue/eval-v1 \
  --model anthropic/claude-opus-5-5 --provider modal -k context_mode fresh \
  --label sweep-opus-fresh -s ANTHROPIC_API_KEY anthropic-api-key --follow
valk run start --agent codex_ctx-v1.0.0 --dataset multistep-revenue/eval-v1 \
  --model openai/gpt-6.2-astra --provider modal -k context_mode resume \
  --label sweep-astra-resume -s OPENAI_API_KEY openai-api-key --follow

# 7. Build the results tables and charts from every finished sweep run
uv run --with matplotlib python tools/aggregate_results.py --dataset eval-v1 --label-prefix sweep-
```

Run outputs are cached in `results/raw/` (git-ignored). Per-stage verifier output lives at
`<deal>/steps/<stage>/verifier_output/verifier/{reward.json,grading_report.json}` inside each download.

## Local Workflow

```bash
python3 tools/new_deal.py <deal-id> --stages <N>   # scaffold a new deal
python3 tools/sync_shared.py                       # sync shared/ into all tasks/
python3 tools/validate_deal.py                     # static schema, chain & archive checks
python3 tools/test_infra_local.py                  # local oracle & adversarial tests
```

## Valkyrie & Modal Runbook (`abcdfg`)

- **Provider:** `modal` -> `modal-credentials` (workspace `charlie-l-xue`, env `main`, `"runtime": "vm"`).
- **Secrets:** `anthropic-api-key`, `openai-api-key`, `modal-model-key`, `modal-credentials`. Verifiers read org secrets directly via `[steps.verifier.env] JUDGE_API_KEY = "${openai-api-key}"` (not `-s`).
- **Harnesses:** `claude_code_ctx-v1.0.0` (Claude) and `codex_ctx-v1.0.0` (OpenAI) from `agents/`, which add `-k context_mode`.

```bash
# Teammate setup
uv tool install valkyrie-cli && valk login && valk org use abcdfg && valk provider default modal

# Push dataset & verify oracles on Modal
valk dataset push multistep-revenue/smoke ./tasks
valk run start --agent oracle --dataset multistep-revenue/smoke --provider modal --concurrency 2 --follow

# Run Claude Code on Modal
valk run start \
  --agent claude_code-v1.0.0 \
  --dataset multistep-revenue/smoke \
  --model anthropic/claude-sonnet-5-5 \
  --provider modal \
  --task-range 0:1 \
  --concurrency 1 \
  --count 1 \
  -s ANTHROPIC_API_KEY anthropic-api-key \
  --follow

# Context mode (runtime setting, same tasks & grader): -k context_mode fresh|specialized|resume
#   fresh  (default) new conversation each stage; earlier transcripts deleted, handoff only via workspace
#   specialized  fresh + one researched system prompt per stage (docs/specialized-agent-prompts.md)
#   resume one conversation across all stages; the harness auto-compacts
# Agents: claude_code_ctx-v1.0.0 (Claude models), codex_ctx-v1.0.0 (OpenAI models, -s OPENAI_API_KEY openai-api-key)
valk agent push agents/claude_code_ctx && valk agent push agents/codex_ctx
valk run start --agent claude_code_ctx-v1.0.0 --dataset multistep-revenue/smoke \
  --model anthropic/claude-sonnet-5-5 --provider modal -k context_mode resume \
  -s ANTHROPIC_API_KEY anthropic-api-key --follow

# Full sweeps: runs are independent, so wall-clock ≈ one run × number of waves.
# Raise --concurrency as far as the Modal container limit and provider rate limits allow
# (e.g. 50). Dev runs: set JUDGE_EFFORT=low and JUDGE_DEFER_RUBRIC=true, then grade
# rubrics in one parallel batch afterwards: python3 tools/grade_rubrics.py ./run-output

# Inspect & download per-step verifier outputs
valk run show RUN_ID
valk run download RUN_ID --output ./run-output
```
