#!/usr/bin/env python3
"""Collect finished Valkyrie runs into results/ (tables + charts) for the README.

    uv run --with matplotlib python tools/aggregate_results.py --dataset eval-v1 --label-prefix sweep-

For every finished run of the dataset (labels like `sweep-<model>-<context_mode>`), downloads the outputs once
(cached in results/raw/<run_id>/), reads each deal's per-stage verifier output
(`<deal>/steps/<stage>/verifier_output/verifier/{reward.json,grading_report.json}`), and writes:

  results/runs.csv       one row per run x deal: model, context mode, stage rewards, killed_at, deal score, win
  results/summary.csv    one row per model x context mode: mean deal score, DealWin%, survival per stage, errors
  results/RESULTS.md     the same as Markdown tables (paste into the README)
  results/*.png          deal score by model/mode, and the funnel survival curve

Definitions (GRADER.md §6/§8):
  deal score = mean of stage scores, killed/skipped stages count 0
  killed_at  = first stage whose grader reports deal_status "closed_lost"/"killed" (or reward.json survive == 0)
  win        = the deal was never killed and every stage graded without error (approximation of deal_win:
               the per-run deal.json is not exported by the verifier artifacts)
  survival@k = share of deals still alive after stage k
Stages whose grader errored are reported in the `grader_errors` column and excluded from wins.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import statistics
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
VALK = shutil.which("valk") or str(Path.home() / ".local/bin/valk")
MODES = ("fresh", "resume", "specialized")


def valk_json(*args: str) -> dict:
    run = subprocess.run([VALK, *args, "--json"], capture_output=True, text=True, check=True)
    return json.loads(run.stdout)


def list_runs(dataset: str, prefix: str) -> list[dict]:
    runs = valk_json("run", "list", "--status", "finished", "--limit", "500").get("benchmarks", [])
    keep = [r for r in runs if r.get("dataset") == dataset and (r.get("label") or "").startswith(prefix)
            and r.get("agent_name") != "oracle"]
    return sorted(keep, key=lambda r: r.get("started_at") or "")


def context_mode(run: dict) -> str:
    label = (run.get("label") or "").lower()
    for m in MODES:
        if label.endswith(m) or f"-{m}" in label:
            return m
    return "fresh"


def stage_key(p: Path):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", p.name)]


def read_stage(stage_dir: Path) -> dict:
    vdir = stage_dir / "verifier_output" / "verifier"
    if not vdir.exists():
        vdir = stage_dir / "verifier"
    out = {"reward": None, "status": "missing"}
    try:
        out["reward"] = float((vdir / "reward.txt").read_text().strip())
    except Exception:  # noqa: BLE001
        pass
    rj, rep = {}, {}
    try:
        rj = json.loads((vdir / "reward.json").read_text())
        out["reward"] = rj.get("reward", out["reward"])
    except Exception:  # noqa: BLE001
        pass
    try:
        rep = json.loads((vdir / "grading_report.json").read_text())
    except Exception:  # noqa: BLE001
        pass
    status = rep.get("deal_status")
    if status == "closed_lost":  # the multistage grader's name for a killed deal
        status = "killed"
    if rep.get("prior_deal_status") in ("killed", "closed_lost"):
        status = "already_dead"
    elif status is None:
        status = "killed" if rj.get("survive") == 0 else ("alive" if out["reward"] is not None else "missing")
    if rep.get("error") and status != "killed":
        status = "error"
    out["status"] = status
    return out


def deals_in(run_dir: Path) -> list[Path]:
    return sorted(d for d in run_dir.iterdir() if (d / "steps").is_dir())


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dataset", default="eval-v1")
    ap.add_argument("--label-prefix", default="sweep-")
    ap.add_argument("--no-download", action="store_true", help="use only runs already cached in results/raw/")
    a = ap.parse_args()

    raw = OUT / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    runs = list_runs(a.dataset, a.label_prefix)
    print(f"{len(runs)} finished runs for dataset={a.dataset} label^={a.label_prefix}")

    rows = []
    for r in runs:
        rd = raw / r["id"]
        if not rd.exists():
            if a.no_download:
                continue
            subprocess.run([VALK, "run", "download", r["id"], "--output", str(rd)], check=True,
                           capture_output=True)
        for deal in deals_in(rd):
            stages = sorted((p for p in (deal / "steps").iterdir() if p.is_dir()), key=stage_key)
            infos = [read_stage(s) for s in stages]
            killed_at, rewards, errors = None, [], 0
            for i, info in enumerate(infos, 1):
                if killed_at:
                    rewards.append(0.0)
                    continue
                if info["status"] == "error":
                    errors += 1
                if info["status"] == "killed":
                    killed_at = i
                    rewards.append(0.0)
                else:
                    rewards.append(info["reward"] or 0.0)
            rows.append({
                "run_id": r["id"], "label": r.get("label"), "agent": r.get("agent_name"),
                "model": r.get("model"), "context_mode": context_mode(r), "deal": deal.name,
                "n_stages": len(stages), "stage_rewards": " ".join(f"{x:.3f}" for x in rewards),
                "killed_at": killed_at or "", "grader_errors": errors,
                "deal_score": round(sum(rewards) / len(rewards), 4) if rewards else 0.0,
                "win": int(killed_at is None and errors == 0 and len(stages) > 0),
            })

    if not rows:
        sys.exit("no finished runs with deal outputs yet")
    with (OUT / "runs.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    groups: dict[tuple, list[dict]] = defaultdict(list)
    for row in rows:
        groups[(row["model"], row["context_mode"])].append(row)
    max_stages = max(r["n_stages"] for r in rows)
    summary = []
    for (model, mode), rs in sorted(groups.items()):
        surv = []
        for k in range(1, max_stages + 1):
            eligible = [r for r in rs if r["n_stages"] >= k]
            alive = [r for r in eligible if not r["killed_at"] or int(r["killed_at"]) > k]
            surv.append(round(100 * len(alive) / len(eligible), 1) if eligible else None)
        summary.append({
            "model": model, "context_mode": mode, "deal_runs": len(rs),
            "mean_deal_score": round(100 * statistics.mean(r["deal_score"] for r in rs), 1),
            "deal_win_pct": round(100 * sum(r["win"] for r in rs) / len(rs), 1),
            "grader_errors": sum(r["grader_errors"] for r in rs),
            **{f"alive_after_s{k}": surv[k - 1] for k in range(1, max_stages + 1)},
        })
    with (OUT / "summary.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0]))
        w.writeheader()
        w.writerows(summary)

    # Markdown
    md = ["# Results", "",
          f"Dataset `{a.dataset}`, {len(runs)} finished runs, {len(rows)} deal runs. "
          "Deal score = mean stage score (killed stages = 0). DealWin% = deals never killed and graded "
          "without errors. Regenerate with `tools/aggregate_results.py`.", "",
          "## By model and context mode", "",
          "| Model | Context | Deal runs | Deal score | DealWin% | Grader errors |",
          "|---|---|---|---|---|---|"]
    for s in summary:
        md.append(f"| {s['model']} | {s['context_mode']} | {s['deal_runs']} | {s['mean_deal_score']} | "
                  f"{s['deal_win_pct']} | {s['grader_errors']} |")
    md += ["", "## Funnel survival (% of deals still alive after each stage)", "",
           "| Model | Context | " + " | ".join(f"S{k}" for k in range(1, max_stages + 1)) + " |",
           "|---|---|" + "---|" * max_stages]
    for s in summary:
        cells = [str(s[f"alive_after_s{k}"]) if s[f"alive_after_s{k}"] is not None else "–"
                 for k in range(1, max_stages + 1)]
        md.append(f"| {s['model']} | {s['context_mode']} | " + " | ".join(cells) + " |")
    md += ["", "## Per deal", "", "| Model | Context | Deal | Stage scores | Killed at | Deal score |",
           "|---|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: (r["deal"], r["model"], r["context_mode"])):
        md.append(f"| {r['model']} | {r['context_mode']} | {r['deal']} | {r['stage_rewards']} | "
                  f"{r['killed_at'] or '–'} | {round(100 * r['deal_score'], 1)} |")
    (OUT / "RESULTS.md").write_text("\n".join(md) + "\n")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        models = sorted({s["model"] for s in summary})
        fig, ax = plt.subplots(figsize=(10, 4.8))
        width = 0.8 / len(MODES)
        for j, mode in enumerate(MODES):
            vals = [next((s["mean_deal_score"] for s in summary if s["model"] == m and s["context_mode"] == mode),
                         0) for m in models]
            ax.bar([i + j * width for i in range(len(models))], vals, width, label=mode)
        ax.set_xticks([i + width for i in range(len(models))], [m.split("/")[-1] for m in models], rotation=20)
        ax.set_ylabel("Deal score (%)")
        ax.set_ylim(0, 100)
        ax.legend(title="Context")
        ax.set_title("Deal score by model and context mode")
        fig.tight_layout()
        fig.savefig(OUT / "deal_score.png", dpi=160)

        fig, ax = plt.subplots(figsize=(10, 4.8))
        for s in summary:
            ys = [s[f"alive_after_s{k}"] for k in range(1, max_stages + 1)]
            xs = [k for k, y in zip(range(1, max_stages + 1), ys) if y is not None]
            ax.plot(xs, [y for y in ys if y is not None], marker="o",
                    label=f"{s['model'].split('/')[-1]} · {s['context_mode']}")
        ax.set_xlabel("Stage")
        ax.set_ylabel("Deals still alive (%)")
        ax.set_ylim(0, 105)
        ax.set_title("Funnel survival")
        ax.legend(fontsize=7, ncol=2)
        fig.tight_layout()
        fig.savefig(OUT / "survival.png", dpi=160)
    except ImportError:
        print("(matplotlib not installed: skipped charts)")

    print(f"wrote {OUT/'runs.csv'}, {OUT/'summary.csv'}, {OUT/'RESULTS.md'} and charts")
    return 0


if __name__ == "__main__":
    sys.exit(main())
