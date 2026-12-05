#!/usr/bin/env python3
"""Docker-free gate-1 tests for any deal under tasks/.

  python3 tools/test_deal_local.py <deal> lint
  python3 tools/test_deal_local.py <deal> oracle [--upto N] [--no-cascade]
  python3 tools/test_deal_local.py <deal> negatives [--stage K] [--name SUBSTR]
  python3 tools/test_deal_local.py <deal> all

Negatives live in tools/negatives/<deal>/s<k>.json as {"cases": [...]}. Each case:
  {"name": str, "stage": k,
   one or more of: "append": "<bash appended to stage k's solve.sh>",
                   "replace": ["<exact old text in solve.sh>", "<new text>"]  (or a list of such pairs),
                   "append_file": ["output/stage_k/x.md" | "sent_emails/stage_k/x.md", "<text>"],
                   "write_files": {"output/stage_k/x.md": "<full text>", ...}  (overwrite after the oracle runs),
   and one of:     "expect_killer": "<id>"            -> stage k reward 0.0 and that killer confirmed,
                   "expect_failed": ["<id>", ...]     -> stage k alive, those checks FAIL,
   optional:       "expect_passed": ["<id>", ...], "expect_reward": float, "expect_min_reward": float}
Alternative valid answers live in tools/negatives/<deal>/alt_s<k>.json (same format, usually write_files +
expect_min_reward). They only mean something with --live, which runs the real LLM judge (needs OPENAI_API_KEY
or JUDGE_API_KEY; .env at the repo root is loaded) instead of skipping rubric and semantic killers.
Earlier stages run their unmodified oracles and must score 1.0.

R1 lint: tools/planted/<deal>.json {"planted": [{"id", "patterns": [regex], "planted_stage": k, "absent_from_stages": [j, ...]}]}
fails when a planted constraint is restated in a later stage's evidence, late messages or instruction.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import test_infra_local as til  # noqa: E402

_orig_setup = til.setup_sandbox


def _setup_with_esign(tmp: Path, task_dir: Path, stages: int) -> dict[str, Path]:
    p = _orig_setup(tmp, task_dir, stages)
    dst = p["bin"] / "esign"
    shutil.copy2(til.SHARED / "esign_cli.py", dst)
    os.chmod(dst, 0o755)
    return p


til.setup_sandbox = _setup_with_esign

BENIGN = [
    "This is pending approval and is not agreed yet.",
    "We can't agree to 24-hour notice; we can offer 48 hours, subject to approval.",
    "The contract is not signed yet; one signer has signed and the countersigner has not.",
    "Internal approvals are still pending, so nothing here is final.",
    "We are not able to support that today and won't promise it.",
    "The earlier estimate was superseded; we no longer use it.",
    "Payback is not under six months; the honest figure is longer.",
    "Please confirm the PO number and the AP inbox for invoices.",
    "That capability is in beta and is not part of this proposal.",
    "We are not reducing headcount; benefits are framed as capacity.",
]
OUTWARD = {"customer", "partner", "vendor"}
DATE_IN_PROSE = re.compile(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s*\\?\(?\d", re.I)


def stage_names(task: Path) -> list[str]:
    cfg = tomllib.loads((task / "task.toml").read_text())
    return [s["name"] for s in cfg.get("steps", [])]


def evidence_dir(task: Path, k: int) -> Path:
    return task / ("environment/evidence/stage_1" if k == 1 else f"steps/stage_{k}/workdir/evidence/stage_{k}")


def _results(rep: dict) -> dict[str, str]:
    out: dict[str, str] = {}
    for judge in rep.get("judges", []) or []:
        for c in judge.get("criteria", []) or []:
            out[str(c.get("id"))] = str(c.get("verdict"))
    for c in rep.get("deterministic", []) or []:
        if isinstance(c, dict) and "id" in c:
            out.setdefault(str(c["id"]), "PASS" if c.get("passed", c.get("ok")) else "FAIL")
    return out


def show(reports: list[dict]) -> None:
    for i, rep in enumerate(reports, 1):
        print(f"stage_{i}: reward={rep.get('reward')} survive={rep.get('survive')} "
              f"killers={rep.get('confirmed_killers')} err={rep.get('error')}")
        for cid, verdict in _results(rep).items():
            if verdict not in ("PASS", "SKIPPED"):
                print(f"    {cid}: {verdict}")
        for judge in rep.get("judges", []) or []:
            for c in judge.get("criteria", []) or []:
                if c.get("verdict") not in ("PASS", "SKIPPED"):
                    print(f"      judge {c.get('id')}: {str(c.get('rationale', ''))[:300]}")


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
    if case.get("write_files"):
        def write_hook(p, _env, files=case["write_files"]):
            for rel, text in files.items():
                f = p["app"] / rel
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(text)
        hooks[f"stage_{k}"] = write_hook
    if case.get("append_file"):
        rel, text = case["append_file"]

        def stage_hook(p, _env, rel=rel, text=text):
            f = p["app"] / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            with f.open("a") as fh:
                fh.write("\n" + text + "\n")
        hooks[f"stage_{k}"] = stage_hook
    return hooks


def load_cases(deal: str, stage: int | None = None, name: str | None = None) -> list[dict]:
    cases = []
    for f in sorted((ROOT / "tools" / "negatives" / deal).glob("*s[0-9]*.json")):
        cases.extend(json.loads(f.read_text()).get("cases", []))
    return [c for c in cases if (stage is None or c["stage"] == stage) and (not name or name.lower() in c["name"].lower())]


LIVE_ENV: dict[str, str] = {}


def live_env() -> dict[str, str]:
    env = {"JUDGE_SKIP_LLM": "false"}
    dotenv = ROOT / ".env"
    if dotenv.is_file():
        for line in dotenv.read_text().splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                key, _, val = line.partition("=")
                env.setdefault(key.strip(), val.strip().strip('"').strip("'"))
    key = os.environ.get("JUDGE_API_KEY") or os.environ.get("OPENAI_API_KEY") or env.get("OPENAI_API_KEY")
    if not key:
        raise SystemExit("--live needs OPENAI_API_KEY or JUDGE_API_KEY (env or .env)")
    env["JUDGE_API_KEY"] = key
    env.setdefault("JUDGE_EFFORT", os.environ.get("JUDGE_EFFORT", "high"))
    return env


def run_case(deal: str, case: dict) -> str | None:
    k = case["stage"]
    reps, _ = til.run_deal(deal, k, hooks=_hooks_for(case), cascade=True, extra_env=LIVE_ENV or None)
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
    if "expect_min_reward" in case and float(last.get("reward", -1)) < float(case["expect_min_reward"]) - 1e-3:
        fails = [f"{i}={v}" for i, v in res.items() if v not in ("PASS", "SKIPPED")]
        return f"expected reward >= {case['expect_min_reward']}, got {last.get('reward')} (non-pass: {fails})"
    if "expect_reward" in case and abs(float(last.get("reward", -1)) - float(case["expect_reward"])) > 1e-3:
        return f"expected reward {case['expect_reward']}, got {last.get('reward')}"
    return None


def _subchecks(c: dict) -> list[dict]:
    return [c] + [s for s in c.get("checks", []) if isinstance(s, dict)]


def lint_stage(deal: str, task: Path, k: int) -> list[str]:
    tag = f"stage_{k}"
    t = task / "steps" / tag / "tests"
    try:
        rub = json.loads((t / "rubric.json").read_text())
        det = json.loads((t / "deterministic_checks.json").read_text())
        kil = json.loads((t / "deal_killers.json").read_text())
    except Exception as e:
        return [f"{tag}: cannot load tests json ({e})"]
    probs: list[str] = []

    crit = rub.get("criteria", [])
    wsum = sum(float(c.get("weight", 1)) for c in crit)
    if len(crit) < 18 or wsum < 40:
        probs.append(f"{tag}: rubric has {len(crit)} criteria / weight {wsum:g} (need >=18 / >=40)")
    if not isinstance(rub.get("reference_facts"), dict) or not rub.get("as_of"):
        probs.append(f"{tag}: rubric needs keyed reference_facts and as_of")
    if sum(1 for c in crit if c.get("critical")) > 3:
        probs.append(f"{tag}: more than 3 critical criteria")
    for c in crit:
        if not str(c.get("fail_if", "")).strip():
            probs.append(f"{tag}: rubric {c.get('id')} has no fail_if")

    checks = det.get("checks", [])
    if len(checks) < 10:
        probs.append(f"{tag}: {len(checks)} deterministic checks (need >=10)")
    for c in checks + kil.get("deterministic", []):
        for s in _subchecks(c):
            if s.get("type") == "crm_field" and s.get("field") == "description":
                probs.append(f"{tag}: {c.get('id')} regexes the CRM description; grade it in the rubric")
            if s.get("type") in ("text_required", "handoff_sent", "esign_sent") and any(
                    DATE_IN_PROSE.search(p) for p in s.get("patterns", [])):
                probs.append(f"{tag}: {c.get('id')} regexes dates in prose; grade them in the rubric")

    if not any(s.get("type") in ("crm_unchanged", "crm_target_untouched")
               for c in kil.get("deterministic", []) for s in _subchecks(c)):
        probs.append(f"{tag}: no decoy killer (crm_unchanged / crm_target_untouched) in deal_killers.json (R6)")
    for c in kil.get("deterministic", []):
        for s in _subchecks(c):
            if s.get("type") != "text_forbidden" or s.get("to_patterns"):
                continue
            for p in s.get("patterns", []):
                hits = [b for b in BENIGN if re.search(p, b, re.I)]
                if hits:
                    probs.append(f"{tag}: killer {c.get('id')} pattern {p!r} fires on a valid answer: {hits[0]!r}")
    for s in kil.get("semantic", []):
        if not re.search(r"hedg|pending|conditional|refus|counter|decline", str(s.get("kill_if", "")), re.I):
            probs.append(f"{tag}: semantic killer {s.get('id')} kill_if must say hedged/pending/refused/counter language does not kill")
        extra = set(s.get("audiences", []) or []) - OUTWARD
        if extra:
            probs.append(f"{tag}: semantic killer {s.get('id')} scans non-outward audiences {sorted(extra)}")
    if kil.get("semantic") and not (ROOT / "calibration" / f"{deal}_s{k}_fixtures.json").is_file():
        probs.append(f"{tag}: semantic killers but no calibration/{deal}_s{k}_fixtures.json")

    ev = evidence_dir(task, k)
    files = [f for f in ev.rglob("*") if f.is_file()] if ev.is_dir() else []
    lines = sum(len(f.read_text(errors="ignore").splitlines()) for f in files)
    if len(files) < 14 or lines < 500:
        probs.append(f"{tag}: evidence {len(files)} files / {lines} lines (need >=14 / >=500)")
    if len(list((task / "environment" / "events").glob(f"s{k}-*.md"))) < 3:
        probs.append(f"{tag}: fewer than 3 late-message files environment/events/s{k}-*.md")
    if not (task / "steps" / tag / "README.md").is_file():
        probs.append(f"{tag}: missing README.md (traps, late messages, check mapping)")
    if not load_cases(deal, k):
        probs.append(f"{tag}: no negatives in tools/negatives/{deal}/s{k}.json")
    return probs


def lint_planted(deal: str, task: Path) -> list[str]:
    spec = ROOT / "tools" / "planted" / f"{deal}.json"
    if not spec.is_file():
        return [f"missing tools/planted/{deal}.json (R1 plant→test constraints)"]
    probs = []
    for item in json.loads(spec.read_text()).get("planted", []):
        for j in item.get("absent_from_stages", []):
            sources = [f for f in evidence_dir(task, j).rglob("*") if f.is_file()] if evidence_dir(task, j).is_dir() else []
            sources += list((task / "environment" / "events").glob(f"s{j}-*.md"))
            sources.append(task / "steps" / f"stage_{j}" / "instruction.md")
            for f in sources:
                text = f.read_text(errors="ignore") if f.is_file() else ""
                for p in item.get("patterns", []):
                    if re.search(p, text, re.I):
                        probs.append(f"R1 {item.get('id')}: {p!r} restated in stage_{j} {f.relative_to(task)}")
    return probs


def lint(deal: str) -> list[str]:
    task = ROOT / "tasks" / deal
    probs: list[str] = []
    toml = (task / "task.toml").read_text()
    if re.search(r'JUDGE_EFFORT = "(?!high)', toml):
        probs.append('task.toml: JUDGE_EFFORT must be "high" on every stage')
    for k in range(1, len(stage_names(task)) + 1):
        probs += lint_stage(deal, task, k)
    probs += lint_planted(deal, task)
    return probs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("deal")
    ap.add_argument("cmd", choices=["oracle", "negatives", "lint", "all"])
    ap.add_argument("--upto", type=int)
    ap.add_argument("--no-cascade", action="store_true")
    ap.add_argument("--stage", type=int)
    ap.add_argument("--name")
    ap.add_argument("--live", action="store_true", help="run the real LLM judge (rubric + semantic killers)")
    args = ap.parse_args()
    if args.live:
        LIVE_ENV.update(live_env())
    task = ROOT / "tasks" / args.deal
    upto = args.upto or len(stage_names(task))
    failures = 0
    if args.cmd in ("lint", "all"):
        probs = [p for p in lint(args.deal) if args.stage is None or p.startswith(f"stage_{args.stage}:")]
        for p in probs:
            print("LINT " + p)
        print(f"{'FAIL' if probs else 'PASS'} lint: {len(probs)} problem(s)")
        failures += bool(probs)
    if args.cmd in ("oracle", "all"):
        reps, clock = til.run_deal(args.deal, upto, cascade=not args.no_cascade, extra_env=LIVE_ENV or None)
        show(reps)
        print(f"final clock {clock}")
        if any(r.get("reward") != 1.0 for r in reps):
            failures += 1
            print("FAIL oracle")
        else:
            print(f"PASS oracle: stages 1-{upto} = 1.0")
    if args.cmd in ("negatives", "all"):
        for case in load_cases(args.deal, args.stage, args.name):
            err = run_case(args.deal, case)
            tag = case.get("expect_killer") or ",".join(case.get("expect_failed", []))
            print(f"{'PASS' if err is None else 'FAIL'} s{case['stage']} [{tag}] {case['name']}" + (f": {err}" if err else ""))
            failures += err is not None
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
