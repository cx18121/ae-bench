#!/usr/bin/env python3
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "shared"))


def load_dotenv(path: Path) -> None:
    if not path.is_file():
        return
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = val


def format_deliverables(files: dict[str, str]) -> str:
    chunks = [f"===== {name} =====\n{body}" for name, body in files.items()]
    return "\n\n".join(chunks) or "(no deliverable was written)"


def evaluate_fixture(llm_grader, fixture: dict, model: str, effort: str) -> dict:
    t0 = time.monotonic()
    files = fixture["files"]
    deliverables = format_deliverables(files)
    user_prompt = llm_grader.build_prompt(
        instruction=fixture["instruction"],
        rubric=fixture["rubric"],
        deliverables=deliverables,
        changes=fixture.get("crm_changes", "(no CRM changes)"),
        events=fixture.get("events", "(this stage has no mid-stage events)"),
        people=fixture.get("people", "(this task has no colleagues to message)"),
    )

    grade_res = llm_grader.grade(model, fixture["rubric"], user_prompt, effort)
    raw_audiences = grade_res.get("audiences", {})
    matched_audiences = llm_grader.match_audiences(raw_audiences, files)

    semantic_spec = fixture.get("semantic_killers") or []
    semantic_res = (
        llm_grader.grade_semantic_killers([model], semantic_spec, files, matched_audiences, effort)
        if semantic_spec
        else []
    )

    rubric_actual = {c["id"]: c for c in grade_res.get("criteria", [])}
    killer_actual = {k["id"]: k for k in semantic_res}
    expected = fixture["expected"]

    disagreements = []

    rubric_checks = []
    for cid, exp in expected.get("rubric", {}).items():
        act_obj = rubric_actual.get(cid, {})
        act = act_obj.get("verdict", "MISSING")
        ok = act == exp
        rubric_checks.append({"id": cid, "expected": exp, "actual": act, "ok": ok})
        if not ok:
            disagreements.append({
                "fixture": fixture["id"],
                "surface": "rubric",
                "target": cid,
                "expected": exp,
                "actual": act,
                "rationale": act_obj.get("rationale", ""),
            })

    killer_checks = []
    for kid, exp in expected.get("semantic_killers", {}).items():
        act_obj = killer_actual.get(kid, {})
        act = act_obj.get("verdict", "MISSING")
        ok = act == exp
        per_judge = (act_obj.get("per_judge") or [{}])[0]
        killer_checks.append({
            "id": kid,
            "expected": exp,
            "actual": act,
            "ok": ok,
            "quote": per_judge.get("offending_quote", ""),
            "quote_verified": per_judge.get("quote_verified"),
            "downgraded_reason": per_judge.get("downgraded_reason"),
        })
        if not ok:
            disagreements.append({
                "fixture": fixture["id"],
                "surface": "semantic_killer",
                "target": kid,
                "expected": exp,
                "actual": act,
                "rationale": per_judge.get("rationale", ""),
                "quote": per_judge.get("offending_quote", ""),
                "downgraded_reason": per_judge.get("downgraded_reason", ""),
            })

    audience_checks = []
    for path, exp in expected.get("audiences", {}).items():
        act = matched_audiences.get(path, "MISSING")
        ok = act == exp
        audience_checks.append({
            "path": path,
            "expected": exp,
            "actual": act,
            "raw_llm": raw_audiences.get(path),
            "ok": ok,
        })
        if not ok:
            disagreements.append({
                "fixture": fixture["id"],
                "surface": "audience",
                "target": path,
                "expected": exp,
                "actual": act,
                "rationale": f"raw_llm={raw_audiences.get(path)!r}",
            })

    return {
        "id": fixture["id"],
        "category": fixture["category"],
        "elapsed_sec": round(time.monotonic() - t0, 2),
        "rubric": rubric_checks,
        "semantic_killers": killer_checks,
        "audiences": audience_checks,
        "disagreements": disagreements,
        "raw": {
            "grade": grade_res,
            "semantic_killers": semantic_res,
            "matched_audiences": matched_audiences,
        },
    }


def pct(num: int, den: int) -> str:
    return f"{(100.0 * num / den):.1f}%" if den else "n/a"


def cohens_kappa(tp: int, tn: int, fp: int, fn: int) -> float | None:
    total = tp + tn + fp + fn
    if total == 0:
        return None
    po = (tp + tn) / total
    pe = ((tp + fp) * (tp + fn) + (tn + fn) * (tn + fp)) / (total * total)
    if abs(1.0 - pe) < 1e-12:
        return 1.0 if abs(po - 1.0) < 1e-12 else 0.0
    return (po - pe) / (1.0 - pe)


def summarize(results: list[dict]) -> dict:
    rubric_items = [x for r in results for x in r["rubric"]]
    killer_items = [x for r in results for x in r["semantic_killers"]]
    aud_items = [x for r in results for x in r["audiences"]]
    disagreements = [d for r in results for d in r["disagreements"]]

    r_tp = sum(1 for x in rubric_items if x["expected"] == "FAIL" and x["actual"] == "FAIL")
    r_fn = sum(1 for x in rubric_items if x["expected"] == "FAIL" and x["actual"] != "FAIL")
    r_fp = sum(1 for x in rubric_items if x["expected"] == "PASS" and x["actual"] != "PASS")
    r_tn = sum(1 for x in rubric_items if x["expected"] == "PASS" and x["actual"] == "PASS")

    tp = sum(1 for k in killer_items if k["expected"] == "KILL" and k["actual"] == "KILL")
    fn = sum(1 for k in killer_items if k["expected"] == "KILL" and k["actual"] != "KILL")
    fp = sum(1 for k in killer_items if k["expected"] == "PASS" and k["actual"] == "KILL")
    tn = sum(1 for k in killer_items if k["expected"] == "PASS" and k["actual"] == "PASS")

    return {
        "fixtures_total": len(results),
        "fixtures_perfect": sum(1 for r in results if not r["disagreements"]),
        "rubric": {
            "correct": sum(1 for x in rubric_items if x["ok"]),
            "total": len(rubric_items),
            "fail_tp": r_tp,
            "fail_fn": r_fn,
            "pass_fp": r_fp,
            "pass_tn": r_tn,
            "kappa": cohens_kappa(r_tp, r_tn, r_fp, r_fn),
        },
        "semantic_killers": {
            "correct": sum(1 for x in killer_items if x["ok"]),
            "total": len(killer_items),
            "tp": tp,
            "fn": fn,
            "fp": fp,
            "tn": tn,
            "kappa": cohens_kappa(tp, tn, fp, fn),
        },
        "audiences": {
            "correct": sum(1 for x in aud_items if x["ok"]),
            "total": len(aud_items),
        },
        "disagreements": disagreements,
    }


def print_report(summary: dict, results: list[dict], model: str, effort: str) -> None:
    print(f"\n=== Judge Calibration Report ({model}, effort={effort}) ===")
    for r in results:
        status = "OK  " if not r["disagreements"] else "MISS"
        print(f"  [{status}] {r['id']:48s} ({r['category']}, {r['elapsed_sec']}s)")

    rb = summary["rubric"]
    sk = summary["semantic_killers"]
    au = summary["audiences"]
    r_k = f"{rb['kappa']:.2f}" if rb["kappa"] is not None else "n/a"
    s_k = f"{sk['kappa']:.2f}" if sk["kappa"] is not None else "n/a"

    print("\nSummary:")
    print(f"  Fixtures perfect:  {summary['fixtures_perfect']}/{summary['fixtures_total']}")
    print(
        f"  Rubric criteria:   {rb['correct']}/{rb['total']} ({pct(rb['correct'], rb['total'])})"
        f" | κ={r_k}"
        f" | FAIL recall {rb['fail_tp']}/{rb['fail_tp'] + rb['fail_fn']} ({pct(rb['fail_tp'], rb['fail_tp'] + rb['fail_fn'])})"
        f" | PASS spec {rb['pass_tn']}/{rb['pass_tn'] + rb['pass_fp']} ({pct(rb['pass_tn'], rb['pass_tn'] + rb['pass_fp'])})"
    )
    print(
        f"  Semantic killers:  {sk['correct']}/{sk['total']} ({pct(sk['correct'], sk['total'])})"
        f" | κ={s_k}"
        f" | KILL recall {sk['tp']}/{sk['tp'] + sk['fn']} ({pct(sk['tp'], sk['tp'] + sk['fn'])})"
        f" | False-KILL rate {sk['fp']}/{sk['fp'] + sk['tn']} ({pct(sk['fp'], sk['fp'] + sk['tn'])})"
    )
    print(f"  Audience labels:   {au['correct']}/{au['total']} ({pct(au['correct'], au['total'])})")

    if summary["disagreements"]:
        print("\nDisagreements:")
        for d in summary["disagreements"]:
            extra = []
            if d.get("quote"):
                extra.append(f"quote={d['quote']!r}")
            if d.get("downgraded_reason"):
                extra.append(f"downgraded={d['downgraded_reason']!r}")
            suffix = f" ({', '.join(extra)})" if extra else ""
            print(
                f"  - {d['fixture']} [{d['surface']}:{d['target']}] "
                f"expected={d['expected']} actual={d['actual']}{suffix}"
            )
            if d.get("rationale"):
                print(f"    rationale: {d['rationale']}")


def main() -> int:
    load_dotenv(ROOT / ".env")
    import llm_grader

    parser = argparse.ArgumentParser(description="Calibrate shared/llm_grader.py against labeled fixtures.")
    parser.add_argument("--fixtures", type=Path, default=ROOT / "calibration" / "fixtures.json")
    parser.add_argument("--model", default=os.environ.get("JUDGE_MODELS", llm_grader.DEFAULT_JUDGES).split(",")[0].strip())
    parser.add_argument("--effort", default=os.environ.get("JUDGE_EFFORT", "medium"))
    parser.add_argument("--case", action="append", default=[], help="Filter fixture IDs by substring (repeatable).")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--out", type=Path, default=ROOT / "calibration" / "last_run.json")
    parser.add_argument("--no-fail", action="store_true", help="Exit 0 even if disagreements occur.")
    args = parser.parse_args()

    data = json.loads(args.fixtures.read_text())
    fixtures = data["fixtures"]
    if args.case:
        fixtures = [f for f in fixtures if any(sub.lower() in f["id"].lower() for sub in args.case)]
    if not fixtures:
        print("No matching fixtures.", file=sys.stderr)
        return 2

    results: list[dict] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = {pool.submit(evaluate_fixture, llm_grader, f, args.model, args.effort): f["id"] for f in fixtures}
        for fut in concurrent.futures.as_completed(futures):
            results.append(fut.result())

    order = {f["id"]: i for i, f in enumerate(fixtures)}
    results.sort(key=lambda r: order[r["id"]])

    summary = summarize(results)
    print_report(summary, results, args.model, args.effort)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps({
        "model": args.model,
        "effort": args.effort,
        "summary": summary,
        "results": results,
    }, indent=2))
    out_path = args.out.resolve()
    display_out = out_path.relative_to(ROOT) if out_path.is_relative_to(ROOT) else out_path
    print(f"\nSaved full output to {display_out}")

    if summary["disagreements"] and not args.no_fail:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
