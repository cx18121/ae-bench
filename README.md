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

## Run

Runs use Valkyrie org `abcdfg`, which already holds the dataset, agents and keys.

```bash
uv tool install valkyrie-cli && valk login && valk org use abcdfg && valk provider default modal
tools/run.sh --model anthropic/claude-opus-5-5 --mode fresh,resume,specialized --tasks deal-1-vantor,deal-2-harlow
```

`tools/run.sh` starts one run per mode, waits for them, then rebuilds `results/` from every finished `sweep-` run. By default it runs every deal in the latest `multistep-revenue/eval-v1`. The published results used `--dataset multistep-revenue/eval-v1@3 --tasks deal-1-vantor,deal-2-harlow`. `tools/run.sh --help` lists the rest (count, concurrency, label, agent, `--dry-run`, and extra `valk` arguments after `--`).

## Local

```bash
python3 tools/new_deal.py <deal-id> --stages <N>   # scaffold a deal
python3 tools/sync_shared.py                       # copy shared/ into every task
python3 tools/validate_deal.py                     # static checks
python3 tools/test_infra_local.py                  # oracle and adversarial tests
python3 tools/test_deal_local.py <deal> all        # one deal end to end, with negatives
```

For cheaper dev runs, set `JUDGE_EFFORT=low` and `JUDGE_DEFER_RUBRIC=true`, then grade afterwards with `python3 tools/grade_rubrics.py ./run-output`.
