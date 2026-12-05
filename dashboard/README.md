# AEBench dashboard: local run tracker

```bash
python3 dashboard/server.py        # http://127.0.0.1:8765
```

Standard library only. Needs a logged-in `valk` CLI (`valk whoami` should show org `abcdfg`).

- **Runs**: AEBench Score, a full-width leaderboard with one bar per model. A model's score is the plain average of its agent configurations (model × harness × context mode); with "All tasks" each configuration is first averaged over the tasks it ran. Below it:
  - Deals Survived, Cost per Task (split by stage) and Agent Time per Task, also one bar per model.
  - Score vs. cost, agent time or tokens per configuration, with the most attractive quadrant shaded and the Pareto frontier drawn.
  - Stage by Stage heatmap of reward or survival per configuration, with ✕ where a run was killed.

  One filter row sets the task, dataset, mean/best/latest per configuration and oracle on/off. Click a bar to focus a model, or a scatter point to focus one configuration, across every chart and the runs table. Every chart card has a table view. The page polls every 15 s. Tasks are labeled by number (`deal-1-*` is Task 1); company names stay out of the UI.
- **Run page**: stage reward bars (reward, cost, time or tokens), this run against other runs on the same deal, then per-stage checks with the grader's rationale, the agent's full trace (AE tool calls tagged: `ask`, `crm-cli`, `billing`, `handoff`, emails) and the files it left behind.
- **Test cases**: the most-failed checks colored by tier, pass rate by stage, and every check defined under `tasks/*/steps/*/tests/` with pass/fail tallies from saved runs.

Charts count finished runs only. Finished runs download in the background every minute and are cached in `run-output/.dashboard/` (gitignored); in-progress runs refresh every 30 s while open.
