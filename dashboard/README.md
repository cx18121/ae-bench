# AEBench dashboard: local run tracker

```bash
python3 dashboard/server.py        # http://127.0.0.1:8765
```

Standard library only. Needs a logged-in `valk` CLI (`valk whoami` should show org `abcdfg`).

- **Runs**: AEBench Score, a full-width leaderboard with one bar per agent configuration, so fresh, resume and specialized are separate entries. On one task an entry scores its mean/best/latest run. With "All tasks" (the default) it is the average of its per-task scores over the tasks it finished: tasks are averaged, context modes never are. Below it:
  - Deals Survived, Cost per Task (split by stage) and Agent Time per Task, also one bar per configuration.
  - Score vs. cost, agent time or tokens per configuration, with the most attractive quadrant shaded and the Pareto frontier drawn.
  - Stage by Stage heatmap of reward or survival per configuration, with ✕ where a run was killed.

  One filter row sets the task (All tasks, then Task 1 onward) and mean/best/latest per configuration. Oracle reference runs are left out of the overview. Click a bar or a scatter point to focus that configuration, across every chart and the runs table. Every chart card has a table view. The page polls every 15 s. Tasks are numbered from the first kept deal (`deal-3-*` is Task 1, `deal-4-*` is Task 2, …); company names stay out of the UI. The sample deal and the scrapped deals 1–2 are hidden, and the task list comes from the runs, so a task shows up before its definition is pulled.
- **Run page**: stage reward bars (reward, cost, time or tokens), this run against other runs on the same deal, then per-stage checks with the grader's rationale, the agent's full trace (AE tool calls tagged: `ask`, `crm-cli`, `billing`, `handoff`, emails) and the files it left behind.
- **Test cases**: the most-failed checks colored by tier, pass rate by stage, and every check defined under `tasks/*/steps/*/tests/` with pass/fail tallies from saved runs.

Charts count finished runs only. Finished runs download in the background every minute and are cached in `run-output/.dashboard/` (gitignored); in-progress runs refresh every 30 s while open.

## Sharing a snapshot on Vercel

Vercel can't run `valk`, so the hosted copy is a static snapshot: `export.py` calls the same functions the server's `/api/*` routes use and writes every answer to JSON under `data/`. The page sees `window.AEBENCH_STATIC` and reads those files, so it behaves like localhost, frozen at export time with no sync button. The sample deal and Tasks 1–2 are left out. Raw agent logs (`trajectory.jsonl`, `raw_output.txt`) are left out too, because the Trace tab already shows them parsed.

```bash
python3 dashboard/export.py                                          # writes run-output/aebench/ (gitignored)
cd run-output/aebench && npx vercel deploy --prod --archive=tgz --yes   # https://aebench.vercel.app
```

The project is `aebench` on the `sbasineni1s-projects` Hobby team. It is deployed from the CLI, not connected to the repo, so pushing to GitHub does not update the site. Production is public: anyone with the URL sees every trace and check definition. The export sends `X-Robots-Tag: noindex` and writes a `.vercelignore` that keeps the `.env.local` from `vercel link` out of the upload. To refresh the snapshot, re-run both commands; the `.vercel/` project link survives re-exports.

## Score corrections

Valkyrie can't regrade multi-step tasks, so grader errors found after a run are corrected by hand in `results/score_overrides.json` (run → task → stage: corrected `reward`, `unkilled` for a false kill, `pending` for a grader error with no valid score yet, and a `note`). The server and `export.py` apply them; a run with any pending stage stays out of the scores, and the stage panel shows the original reward and the note. Re-export and redeploy to put corrections on the site.
