#!/usr/bin/env python3
"""Docker-free tests for tasks/deal-3-ashby.

  python3 tools/test_deal3_local.py oracle [--upto N] [--no-cascade]   # per-stage rewards + failed checks
  python3 tools/test_deal3_local.py negatives [--stage K] [--name SUBSTR]
  python3 tools/test_deal3_local.py all                               # oracle (all 8 = 1.0) + every negative

Negatives live in tools/deal3_negatives/s<k>.json as {"cases": [...]}. Each case:
  {"name": str, "stage": k,
   one or more of: "append": "<bash appended to stage k's solve.sh>",
                   "replace": ["<exact old text in solve.sh>", "<new text>"]  (or a list of such pairs),
                   "append_file": ["output/stage_k/x.md" | "sent_emails/stage_k/x.md", "<text>"],
   and one of:     "expect_killer": "<id>"            -> stage k reward 0.0 and that killer confirmed,
                   "expect_failed": ["<id>", ...]     -> stage k alive, those checks FAIL,
   optional:       "expect_passed": ["<id>", ...], "expect_reward": float}
Earlier stages run their unmodified oracles and must score 1.0.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import test_infra_local as til  # noqa: E402

TASK = "deal-3-ashby"
NEG_DIR = ROOT / "tools" / "deal3_negatives"
_orig_setup = til.setup_sandbox


def _setup_with_esign(tmp: Path, task_dir: Path, stages: int) -> dict[str, Path]:
    p = _orig_setup(tmp, task_dir, stages)
    dst = p["bin"] / "esign"
    shutil.copy2(til.SHARED / "esign_cli.py", dst)
    os.chmod(dst, 0o755)
    return p


til.setup_sandbox = _setup_with_esign


def _results(rep: dict) -> dict[str, str]:
    out: dict[str, str] = {}
    for judge in rep.get("judges", []) or []:
        for c in judge.get("criteria", []) or []:
            out[str(c.get("id"))] = str(c.get("verdict"))
    for c in rep.get("deterministic", []) or []:
        if isinstance(c, dict) and "id" in c:
            out.setdefault(str(c["id"]), "PASS" if c.get("passed", c.get("ok")) else "FAIL")
    return out


def _failed_lines(rep: dict) -> list[str]:
    lines = []
    for judge in rep.get("judges", []) or []:
        for c in judge.get("criteria", []) or []:
            if c.get("verdict") != "PASS":
                lines.append(f"    {c.get('id')}: {c.get('verdict')} {str(c.get('rationale', ''))[:220]}")
    return lines


def show(reports: list[dict]) -> None:
    for i, rep in enumerate(reports, 1):
        print(f"stage_{i}: reward={rep.get('reward')} survive={rep.get('survive')} "
              f"killers={rep.get('confirmed_killers')} err={rep.get('error')}")
        for line in _failed_lines(rep):
            print(line)


def _hooks_for(case: dict) -> dict:
    k = case["stage"]
    hooks: dict = {}
    reps = case.get("replace")
    if reps and isinstance(reps[0], str):
        reps = [reps]
    if case.get("append") or reps:
        def override(script: str, p, reps=reps, extra=case.get("append")):
            for old, new in reps or []:
                old_s = old.replace("/app", str(p["app"]))
                assert old_s in script, f"{case['name']}: replace target not in solve.sh: {old[:80]!r}"
                script = script.replace(old_s, new.replace("/app", str(p["app"])))
            if extra:
                script += "\n" + extra.replace("/app", str(p["app"])) + "\n"
            return script
        hooks[f"override_stage_{k}"] = override
    if case.get("append_file"):
        rel, text = case["append_file"]

        def stage_hook(p, _env, rel=rel, text=text):
            f = p["app"] / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            with f.open("a") as fh:
                fh.write("\n" + text + "\n")
        hooks[f"stage_{k}"] = stage_hook
    return hooks


def load_cases(stage: int | None = None, name: str | None = None) -> list[dict]:
    cases = []
    for f in sorted(NEG_DIR.glob("s*.json")):
        cases.extend(json.loads(f.read_text()).get("cases", []))
    return [c for c in cases if (stage is None or c["stage"] == stage) and (not name or name.lower() in c["name"].lower())]


def run_case(case: dict) -> str | None:
    k = case["stage"]
    reps, _ = til.run_deal(TASK, k, hooks=_hooks_for(case), cascade=True)
    prior = [r.get("reward") for r in reps[:-1]]
    if any(r != 1.0 for r in prior):
        return f"earlier stages not 1.0: {prior}"
    last, res = reps[-1], _results(reps[-1])
    if case.get("expect_killer"):
        if not (last.get("reward") == 0.0 and case["expect_killer"] in (last.get("confirmed_killers") or [])):
            return f"expected killer {case['expect_killer']}, got reward={last.get('reward')} killers={last.get('confirmed_killers')}"
    else:
        if last.get("confirmed_killers"):
            return f"unexpected killers {last.get('confirmed_killers')}"
        bad = [i for i in case.get("expect_failed", []) if res.get(i) != "FAIL"]
        if bad:
            return f"expected FAIL for {bad}; verdicts={ {i: res.get(i) for i in bad} }"
    bad = [i for i in case.get("expect_passed", []) if res.get(i) != "PASS"]
    if bad:
        return f"expected PASS for {bad}"
    if "expect_reward" in case and abs(float(last.get("reward", -1)) - float(case["expect_reward"])) > 1e-3:
        return f"expected reward {case['expect_reward']}, got {last.get('reward')}"
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["oracle", "negatives", "all"])
    ap.add_argument("--upto", type=int, default=8)
    ap.add_argument("--no-cascade", action="store_true")
    ap.add_argument("--stage", type=int)
    ap.add_argument("--name")
    args = ap.parse_args()
    failures = 0
    if args.cmd in ("oracle", "all"):
        reps, clock = til.run_deal(TASK, args.upto, cascade=not args.no_cascade)
        show(reps)
        print(f"final clock {clock}")
        if any(r.get("reward") != 1.0 for r in reps):
            failures += 1
            print("FAIL oracle")
        else:
            print(f"PASS oracle: stages 1-{args.upto} = 1.0")
    if args.cmd in ("negatives", "all"):
        for case in load_cases(args.stage, args.name):
            err = run_case(case)
            tag = case.get("expect_killer") or ",".join(case.get("expect_failed", []))
            print(f"{'PASS' if err is None else 'FAIL'} s{case['stage']} [{tag}] {case['name']}" + (f": {err}" if err else ""))
            failures += err is not None
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
