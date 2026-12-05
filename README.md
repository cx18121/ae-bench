# Multi-Step Revenue Eval

**Event:** Cornell Frontier AI Evals Hackathon (Revenue Track, sponsored by Rox)  
**Base Runtime:** [`snorkel-ai/RevBench`](https://github.com/snorkel-ai/RevBench) (Harbor `[[steps]]` + DjangoCRM)

## Core Premise

Production sales agents today run as isolated single-step bots. This benchmark evaluates **state continuity under irreversible commitments** for one Account Executive (AE) agent owning an enterprise B2B deal across episodic stages.

Unlike multi-step coding benchmarks where bugs are debuggable in later steps, enterprise sales splits errors into **irreversible commitments** (deal-killers that terminate the deal) and **recoverable internal friction** (stale CRM records, omitted deal-plan facts) that compounds across stages unless repaired.

## How It Works

Every stage runs on the same container, and by default each one starts a fresh conversation. The CRM, `/app/deal/deal_plan.md`, sent emails and evidence carry over between stages. The verifier owns sent-email hashes, the clock, CRM snapshots and kill state. The agent cannot write to any of them.

## Layout

| Path | Contents |
|---|---|
| `tasks/` | One folder per deal, pushed to Valkyrie as a dataset |
| `shared/` | Container runtime, agent CLIs and the grader, copied into every task |
| `agents/` | Claude Code and Codex harnesses with context modes |
| `tools/` | Scaffolding, sync, validation and local tests |
| `results/` | Aggregated sweep results and charts |
| `calibration/` | Hand-labelled examples for checking the LLM judge |
| `docs/` | Deal contracts, build briefs and research notes |
| `GRADER.md` | How a stage is graded |
| `TASK_AUTHORING.md` | How to build a deal and the checks it must pass before a sweep |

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

## Local

```bash
python3 tools/new_deal.py <deal-id> --stages <N>   # scaffold a deal
python3 tools/sync_shared.py                       # copy shared/ into every task
python3 tools/validate_deal.py                     # static checks
python3 tools/test_infra_local.py                  # oracle and adversarial tests
python3 tools/test_deal_local.py <deal> all        # one deal end to end, with negatives
```

## Team Runbook

Our runs use Valkyrie org `abcdfg` and Modal workspace `charlie-l-xue`, with the dev dataset `multistep-revenue/smoke`.

```bash
uv tool install valkyrie-cli && valk login && valk org use abcdfg && valk provider default modal
valk dataset push multistep-revenue/smoke ./tasks
valk run show RUN_ID
valk run download RUN_ID --output ./run-output
```

For cheaper dev runs, set `JUDGE_EFFORT=low` and `JUDGE_DEFER_RUBRIC=true`, then grade afterwards with `python3 tools/grade_rubrics.py ./run-output`. For sweeps, raise `--concurrency` up to the Modal and provider limits.
