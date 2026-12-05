#!/usr/bin/env python3
"""Grade deferred LLM rubrics after a run (pairs with JUDGE_DEFER_RUBRIC=true).

Usage: python3 tools/grade_rubrics.py <downloaded_run_dir> [--workers N] [--rubrics-from tasks/<deal>]

--rubrics-from re-grades a finished run against the task's current rubric.json files (e.g. after a grading
audit) instead of the rubric saved at run time. Deterministic results stay as recorded during the run.

Finds every rubric_inputs.json written by shared/llm_grader.py, grades the rubric with the saved
judge models in parallel, merges in the saved deterministic results, and writes rubric_report.json
next to each input. Stages that were killed (reward.json survive == 0) keep a final score of 0.0.
Needs the same judge credentials as the verifier (JUDGE_API_KEY / OPENAI_API_KEY / Portkey).
"""
from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "shared"))
import llm_grader  # noqa: E402


RUBRICS_FROM: Path | None = None


def current_rubric(data: dict) -> dict:
    path = RUBRICS_FROM / "steps" / str(data["stage"]) / "tests" / "rubric.json"
    new = json.loads(path.read_text())
    old_dump = json.dumps(data["rubric"], indent=2)
    if old_dump not in data["user"]:
        raise ValueError(f"saved prompt does not embed the saved rubric for {data['stage']}")
    data["user"] = data["user"].replace(old_dump, json.dumps(new, indent=2))
    return new


def grade_one(inputs_path: Path) -> dict:
    data = json.loads(inputs_path.read_text())
    if RUBRICS_FROM:
        data["rubric"] = current_rubric(data)
    reward_path = inputs_path.parent / "reward.json"
    reward = json.loads(reward_path.read_text()) if reward_path.is_file() else {}
    killed = reward.get("survive", 1.0) == 0.0
    row = {"path": str(inputs_path.parent), "stage": data.get("stage"),
           "deterministic_reward": reward.get("reward"), "killed": killed}
    if killed:
        row.update(final_reward=0.0, note="killed (T1) — rubric not graded")
    else:
        det = data.get("deterministic", [])
        delivered = set(data.get("delivered", []))
        try:
            grades = [llm_grader.grade(j, data["rubric"], data["user"], data.get("effort", "medium"),
                                       (lambda _labels, d=det: d), delivered) for j in data.get("judges", [])]
            gate = llm_grader.gate(grades, data["rubric"], None)
            row.update(final_reward=gate["gated"], ungated=gate["ungated"], critical_failed=gate["critical_failed"],
                       rubric=[c for g in grades for c in g["criteria"]])
        except Exception as error:  # surface judge errors per stage, never as a 0.0 score
            row.update(final_reward=None, error=f"{type(error).__name__}: {error}")
    (inputs_path.parent / "rubric_report.json").write_text(json.dumps(row, indent=2))
    return row


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--rubrics-from", type=Path)
    args = ap.parse_args()
    global RUBRICS_FROM
    RUBRICS_FROM = args.rubrics_from.resolve() if args.rubrics_from else None
    inputs = sorted(args.run_dir.rglob("rubric_inputs.json"))
    if not inputs:
        print(f"no rubric_inputs.json under {args.run_dir}")
        return 1
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        rows = list(pool.map(grade_one, inputs))
    print(f"{'stage':<10} {'det':>6} {'final':>7}  path")
    for r in sorted(rows, key=lambda r: (r["path"], str(r["stage"]))):
        final = "ERR" if r.get("final_reward") is None else f"{r['final_reward']:.3f}"
        det = "-" if r.get("deterministic_reward") is None else f"{r['deterministic_reward']:.3f}"
        print(f"{str(r['stage']):<10} {det:>6} {final:>7}  {r['path']}" + (f"  [{r['error']}]" if r.get("error") else ""))
    return 0 if all(r.get("final_reward") is not None for r in rows) else 2


if __name__ == "__main__":
    raise SystemExit(main())
