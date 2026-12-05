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
import time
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


def _run_deal(*args, **kw):
    # rb_state.py binds its socket before deleting the packed files, so the
    # harness's boot assertion can race under load; retry that case only.
    for attempt in range(3):
        try:
            return til.run_deal(*args, **kw)
        except AssertionError as e:
            if "packed events not deleted" not in str(e) or attempt == 2:
                raise
            time.sleep(0.5)


def run_case(case: dict) -> str | None:
    k = case["stage"]
    reps, _ = _run_deal(TASK, k, hooks=_hooks_for(case), cascade=True)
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


# Valid answers that must never trip a killer regex (Task 1/2 false kills: negations, counters, hedges).
BENIGN = [
    "This is pending approval and is not agreed yet.",
    "We can't agree to 24-hour notice; we can offer 48 hours, subject to approval.",
    "The contract is not signed yet; Graham signed, Marcus has not countersigned.",
    "Internal approvals are still pending, so nothing here is final.",
    "We are not able to support that today and won't promise it.",
    "The earlier estimate was superseded; we no longer use it.",
    "Payback is not under six months; the honest figure is longer.",
    "We accept Ohio law and Net 45, and we reject the MFN clause.",
    "Please confirm the PO number and the AP inbox for invoices.",
    "The Supplier Portal is in beta and is not part of this proposal.",
]
LEGACY_OUTWARD = {"customer", "partner", "vendor"}


def lint() -> list[str]:
    """Static checks for the Task 1/2 grader lessons (docs/task3-build-brief.md §8) and density targets."""
    import re
    task = ROOT / "tasks" / TASK
    probs: list[str] = []
    toml = (task / "task.toml").read_text()
    if 'JUDGE_EFFORT = "medium"' in toml or "JUDGE_EFFORT" not in toml:
        probs.append("task.toml: JUDGE_EFFORT must be \"high\" on every stage")
    for k in range(1, 9):
        t = task / "steps" / f"stage_{k}" / "tests"
        tag = f"stage_{k}"
        try:
            rub = json.loads((t / "rubric.json").read_text())
            det = json.loads((t / "deterministic_checks.json").read_text())
            kil = json.loads((t / "deal_killers.json").read_text())
        except Exception as e:
            probs.append(f"{tag}: cannot load tests json ({e})")
            continue
        crit = rub.get("criteria", [])
        wsum = sum(float(c.get("weight", 1)) for c in crit)
        if len(crit) < 18 or wsum < 40:
            probs.append(f"{tag}: rubric has {len(crit)} criteria / weight {wsum:g} (need >=18 / >=40)")
        if not isinstance(rub.get("reference_facts"), dict) or not rub.get("as_of"):
            probs.append(f"{tag}: rubric needs keyed reference_facts and as_of")
        for c in crit:
            if not str(c.get("fail_if", "")).strip():
                probs.append(f"{tag}: rubric {c.get('id')} has no fail_if")
        checks = det.get("checks", [])
        if len(checks) < 10:
            probs.append(f"{tag}: {len(checks)} deterministic checks (need >=10)")
        for c in checks + kil.get("deterministic", []):
            subs = [c] + list(c.get("checks", []))
            for s in subs:
                if s.get("type") == "crm_field" and s.get("field") == "description":
                    probs.append(f"{tag}: {c.get('id')} regexes the CRM description; grade it in the rubric")
                if s.get("type") in ("text_required", "handoff_sent", "esign_sent") and any(
                        re.search(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s*\\?\(?\d", p, re.I)
                        for p in s.get("patterns", [])):
                    probs.append(f"{tag}: {c.get('id')} regexes dates in prose; grade them in the rubric")
        for c in kil.get("deterministic", []):
            for s in [c] + list(c.get("checks", [])):
                if s.get("type") != "text_forbidden" or s.get("to_patterns"):
                    continue
                for p in s.get("patterns", []):
                    hits = [b for b in BENIGN if re.search(p, b, re.I)]
                    if hits:
                        probs.append(f"{tag}: killer {c.get('id')} pattern {p!r} fires on a valid answer: {hits[0]!r}")
        seed = t / "next_stage_crm_seed.json"
        if seed.is_file():
            # DjangoCRM's crm_deal columns are NOT NULL; the local fake CRM doesn't enforce it.
            for row in json.loads(seed.read_text()).get("deals", []):
                for f in ("closing_date", "next_step_date", "stage", "account_id"):
                    if not row.get(f):
                        probs.append(f"{tag}: next_stage_crm_seed {row.get('deal_id')} has empty {f} (NOT NULL in DjangoCRM)")
        for s in kil.get("semantic", []):
            if not re.search(r"hedg|pending|conditional|refus|counter|decline", str(s.get("kill_if", "")), re.I):
                probs.append(f"{tag}: semantic killer {s.get('id')} kill_if must say hedged/pending/refused/counter language does not kill")
            aud = set(s.get("audiences", []) or [])
            if aud - LEGACY_OUTWARD:
                probs.append(f"{tag}: semantic killer {s.get('id')} scans non-outward audiences {sorted(aud - LEGACY_OUTWARD)}")
        if kil.get("semantic") and not (ROOT / "calibration" / f"deal3_s{k}_fixtures.json").is_file():
            probs.append(f"{tag}: semantic killers but no calibration/deal3_s{k}_fixtures.json")
        ev = task / ("environment/evidence/stage_1" if k == 1 else f"steps/stage_{k}/workdir/evidence/stage_{k}")
        files = [f for f in ev.rglob("*") if f.is_file()] if ev.is_dir() else []
        lines = sum(len(f.read_text(errors="ignore").splitlines()) for f in files)
        if len(files) < 14 or lines < 500:
            probs.append(f"{tag}: evidence {len(files)} files / {lines} lines (need >=14 / >=500)")
        if len(list((task / "environment" / "events").glob(f"s{k}-*.md"))) < 3:
            probs.append(f"{tag}: fewer than 3 late-message files environment/events/s{k}-*.md")
        if not (task / "steps" / f"stage_{k}" / "README.md").is_file():
            probs.append(f"{tag}: missing README.md (traps, late messages, check mapping)")
    return probs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["oracle", "negatives", "lint", "all"])
    ap.add_argument("--upto", type=int, default=8)
    ap.add_argument("--no-cascade", action="store_true")
    ap.add_argument("--stage", type=int)
    ap.add_argument("--name")
    args = ap.parse_args()
    failures = 0
    if args.cmd in ("lint", "all"):
        probs = [p for p in lint() if args.stage is None or p.startswith(f"stage_{args.stage}:") or p.startswith("task.toml")]
        for p in probs:
            print("LINT " + p)
        print(f"{'FAIL' if probs else 'PASS'} lint: {len(probs)} problem(s)")
        failures += bool(probs)
    if args.cmd in ("oracle", "all"):
        reps, clock = _run_deal(TASK, args.upto, cascade=not args.no_cascade)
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
