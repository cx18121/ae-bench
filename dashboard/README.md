# AEBench dashboard: local run tracker

```bash
python3 dashboard/server.py        # http://127.0.0.1:8765
```

Standard library only. Needs a logged-in `valk` CLI (`valk whoami` should show org `abcdfg`).

- **Runs**: AEBench Score, a full-width leaderboard with one bar per agent configuration, so fresh, resume and specialized are separate entries. On one task an entry scores the mean of its runs. With "All tasks" (the default) it is the average of its per-task scores over the tasks it finished: tasks are averaged, context modes never are. Below it:
  - Cost per Task (split by stage) and Agent Time per Task, side by side, also one bar per configuration.
  - Score vs. cost, agent time or tokens per configuration, with the most attractive quadrant shaded and the Pareto frontier drawn.
  - Stage by Stage heatmap of reward or survival per configuration, with ✕ where a run was killed.

<<<<<<< HEAD
<<<<<<< HEAD
  One filter row sets the task (All tasks, then Task 3 onward) and the context mode (All modes, Specialized, Fresh, Resume). A model called directly and through OpenRouter counts as one configuration. Oracle reference runs are left out of the overview. Click a bar or a scatter point to focus that configuration, across every chart and the runs table. Every chart card has a table view. The page polls every 15 s. Tasks are labeled by number (`deal-3-*` is Task 3); company names stay out of the UI. The sample deal and Tasks 1–2 are hidden, and the task list comes from the runs, so a task shows up before its definition is pulled.
=======
  One filter row sets the task (All tasks, then Task 1 onward) and mean/best/latest per configuration. Oracle reference runs are left out of the overview. Click a bar or a scatter point to focus that configuration, across every chart and the runs table. Every chart card has a table view. The page polls every 15 s. Tasks are numbered from the first kept deal (`deal-3-*` is Task 1, `deal-4-*` is Task 2, …); company names stay out of the UI. The sample deal and the scrapped deals 1–2 are hidden, and the task list comes from the runs, so a task shows up before its definition is pulled.
>>>>>>> 01ac8220d842f32c0126058530dbb9f9740dfd11
=======
  One filter row sets the task (All tasks, then Task 1 onward) and mean/best/latest per configuration. Oracle reference runs are left out of the overview. Click a bar or a scatter point to focus that configuration, across every chart and the runs table. Every chart card has a table view. The page polls every 15 s. Tasks are numbered from the first kept deal (`deal-3-*` is Task 1, `deal-4-*` is Task 2, …); company names stay out of the UI. The sample deal and the scrapped deals 1–2 are hidden, and the task list comes from the runs, so a task shows up before its definition is pulled.
>>>>>>> 01ac8220d842f32c0126058530dbb9f9740dfd11
- **Run page**: stage reward bars (reward, cost, time or tokens), this run against other runs on the same deal, then per-stage checks with the grader's rationale, the agent's full trace (AE tool calls tagged: `ask`, `crm-cli`, `billing`, `handoff`, emails) and the files it left behind.
- **Test cases**: for each task, the most-failed checks colored by tier and pass rate by stage first. Then "What the task asks": a plain-language summary of the deal and, for each stage, the date, the job, the trap and how saved runs did. The words live in `task_overviews.json` (roles only, no company or person names); a task without an entry falls back to its manager's request. Last, every check defined under `tasks/*/steps/*/tests/` with pass/fail tallies.

Charts count finished runs only. Finished runs download in the background every minute and are cached in `run-output/.dashboard/` (gitignored); in-progress runs refresh every 30 s while open.

## Sharing a snapshot on Vercel

Vercel can't run `valk`, so the hosted copy is a static snapshot: `export.py` calls the same functions the server's `/api/*` routes use and writes every answer to JSON under `data/`. The page sees `window.AEBENCH_STATIC` and reads those files, so it behaves like localhost, frozen at export time with no sync button. The sample deal and Tasks 1–2 are left out. Raw agent logs (`trajectory.jsonl`, `raw_output.txt`) are left out too, because the Trace tab already shows them parsed.

```bash
dashboard/deploy.sh               # export a fresh snapshot and deploy it to https://aebench.vercel.app
dashboard/deploy.sh --every 120   # keep deploying, 2 minutes after each deploy finishes
```

<<<<<<< HEAD
Finished runs never change, so each export reuses the previous export of them and only reads live and new runs again (`export.py --full` re-exports everything). The first export after a code or task-definition change is a full one and takes several minutes.

Pushing `main` from this machine deploys automatically: `pre-push-hook.sh` starts `deploy.sh` in the background (log in `run-output/deploy.log`), so the push isn't held up. Install the hook once per clone:

```bash
ln -sf ../../dashboard/pre-push-hook.sh .git/hooks/pre-push
```

Vercel's own Git integration can't build this site, because the data comes from `valk` and the run outputs saved on this machine. So pushes from another machine, or edits on GitHub, don't deploy. Only one deploy runs at a time.

The project is `aebench` on the `sbasineni1s-projects` Hobby team. It is deployed from the CLI, not connected to the repo. Production is public: anyone with the URL sees every trace and check definition. The export sends `X-Robots-Tag: noindex` and writes a `.vercelignore` that keeps the `.env.local` from `vercel link` out of the upload. The `.vercel/` project link in `run-output/aebench` survives re-exports.
=======
The project is `aebench` on the `sbasineni1s-projects` Hobby team. It is deployed from the CLI, not connected to the repo, so pushing to GitHub does not update the site. Production is public: anyone with the URL sees every trace and check definition. The export sends `X-Robots-Tag: noindex` and writes a `.vercelignore` that keeps the `.env.local` from `vercel link` out of the upload. To refresh the snapshot, re-run both commands; the `.vercel/` project link survives re-exports.

## Score corrections

Valkyrie can't regrade multi-step tasks, so grader errors found after a run are corrected by hand in `results/score_overrides.json` (run → task → stage: corrected `reward`, `unkilled` for a false kill, `pending` for a grader error with no valid score yet, and a `note`). The server and `export.py` apply them; a run with any pending stage stays out of the scores, and the stage panel shows the original reward and the note. Re-export and redeploy to put corrections on the site.
<<<<<<< HEAD
>>>>>>> 01ac8220d842f32c0126058530dbb9f9740dfd11
=======
>>>>>>> 01ac8220d842f32c0126058530dbb9f9740dfd11
