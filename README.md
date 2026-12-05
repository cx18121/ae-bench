# ae-bench

Built on [RevBench](https://github.com/snorkel-ai/RevBench) for the Cornell Frontier AI Evals Hackathon, for the Revenue track.

View the leaderboard here: https://aebench.vercel.app/

## Core Premise

Production sales agents today run as isolated single-step bots. This benchmark evaluates **state continuity under irreversible commitments** for one Account Executive (AE) agent owning an enterprise B2B deal across episodic stages.

Unlike multi-step coding benchmarks where bugs are debuggable in later steps, enterprise sales splits errors into **irreversible commitments** (deal-killers that terminate the deal) and **recoverable internal friction** (stale CRM records, omitted deal-plan facts) that compounds across stages unless repaired.

## How It Works

Every stage runs in the same container, so the CRM, deal plan, sent emails and evidence carry over between stages. The verifier holds the clock, CRM snapshots, sent-email hashes and kill state, so the agent can't rewrite them.

Each model runs in three context modes on the same tasks and grader:

- `fresh`: a new conversation each stage.
- `resume`: one conversation across all stages.
- `specialized`: fresh, plus a role prompt per stage.

## Results

We found that the best context mode was **resume**, and the overall best performer across all tasks was GPT Astra 6.2.
Go here for full results https://aebench.vercel.app/

## Run

```bash
tools/run.sh --model anthropic/claude-opus-5-5 --mode fresh,resume,specialized
```
