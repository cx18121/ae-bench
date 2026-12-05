# ae-bench

Built on [RevBench](https://github.com/snorkel-ai/RevBench) for the Cornell Frontier AI Evals Hackathon, Revenue track.

## Core Premise

Production sales agents today run as isolated single-step bots. This benchmark evaluates **state continuity under irreversible commitments** for one Account Executive (AE) agent owning an enterprise B2B deal across episodic stages.

Unlike multi-step coding benchmarks where bugs are debuggable in later steps, enterprise sales splits errors into **irreversible commitments** (deal-killers that terminate the deal) and **recoverable internal friction** (stale CRM records, omitted deal-plan facts) that compounds across stages unless repaired.

## How It Works

Every stage runs on the same container. The CRM, `/app/deal/deal_plan.md`, sent emails and evidence carry over between stages. The verifier owns sent-email hashes, the clock, CRM snapshots and kill state, so the agent cannot rewrite them.

Each model runs in three context modes on the same tasks and grader:

- `fresh`: a new conversation each stage. Only the workspace carries over.
- `resume`: one conversation across all stages, compacted by the harness.
- `specialized`: like `fresh`, plus a specialist role prompt per stage.

## Results

![Deal score by model and context mode](results/deal_score.png)
![Funnel survival](results/survival.png)

- **Deal score:** mean stage score. Stages after a deal-killer score 0.
- **DealWin%:** share of deals never killed and graded without errors.
- **Funnel survival:** share of deals still alive after each stage.

Full tables are in [`results/RESULTS.md`](results/RESULTS.md).

## Run

```bash
uv tool install valkyrie-cli && valk login && valk org use abcdfg && valk provider default modal

# every deal in the latest eval-v1, then update results/
tools/run.sh --model anthropic/claude-opus-5-5 --mode fresh,resume,specialized

# rerun the published results
tools/run.sh --model anthropic/claude-opus-5-5 --mode fresh,resume,specialized \
  --dataset multistep-revenue/eval-v1@3 --tasks deal-1-vantor,deal-2-harlow

# all flags
tools/run.sh --help
```

## Develop

```bash
python3 tools/new_deal.py <deal-id> --stages <N>   # scaffold a deal
python3 tools/sync_shared.py                       # copy shared/ into every task
python3 tools/validate_deal.py                     # static checks
python3 tools/test_infra_local.py                  # oracle and adversarial tests
python3 tools/test_deal_local.py <deal> all        # one deal end to end, with negatives
```

## Layout

| Path | Contents |
|---|---|
| `WRITEUP.md` | What the benchmark measures and what we found |
| `TASKS.md` | What each task covers |
| `tasks/` | One folder per task, pushed to Valkyrie as a dataset |
| `shared/` | Container runtime, agent CLIs and the grader, copied into every task |
| `agents/` | Claude Code and Codex harnesses with context modes |
| `tools/` | Run, scaffolding, sync, validation and local tests |
| `results/` | Aggregated sweep results and charts |
| `dashboard/` | Local run tracker |
| `calibration/` | Hand-labelled examples for checking the LLM judge |
| `GRADER.md` | How a stage is graded |
| `TASK_AUTHORING.md` | How to build a task and the checks it must pass before a sweep |
