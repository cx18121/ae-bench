#!/usr/bin/env python3
"""Local run tracker for the multistep revenue eval.

Wraps the `valk` CLI, caches run outputs under run-output/.dashboard/, reads
check definitions from tasks/, and serves a static front end.

    python3 dashboard/server.py            # http://127.0.0.1:8765
    python3 dashboard/server.py --port 9000

Standard library only. Binds to localhost.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import urllib.request
import time
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent
STATIC = Path(__file__).resolve().parent / "static"
TASKS_DIR = ROOT / "tasks"
CACHE = ROOT / "run-output" / ".dashboard"
# Hand corrections for grader errors on runs Valkyrie can't regrade (multi-step tasks grade in the agent's sandbox).
OVERRIDES = ROOT / "results" / "score_overrides.json"

TERMINAL = {"FINISHED", "ERROR", "STOPPED"}
LIST_TTL = 10  # seconds
LIVE_TTL = 45  # re-download an in-progress run at most this often
MAX_FILE = 1_500_000


def valk_bin() -> str:
    found = shutil.which("valk")
    if found:
        return found
    fallback = Path.home() / ".local" / "bin" / "valk"
    return str(fallback)


class ValkError(RuntimeError):
    pass


def valk(*args: str, timeout: int = 120) -> str:
    try:
        proc = subprocess.run(
            [valk_bin(), *args],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except FileNotFoundError as exc:
        raise ValkError("valk CLI not found. Install it with `uv tool install valkyrie-cli`.") from exc
    except subprocess.TimeoutExpired as exc:
        raise ValkError(f"valk {' '.join(args)} timed out after {timeout}s") from exc
    if proc.returncode != 0:
        msg = (proc.stderr or proc.stdout).strip().splitlines()
        raise ValkError(msg[0] if msg else f"valk exited {proc.returncode}")
    return proc.stdout


def valk_json(*args: str, timeout: int = 120):
    out = valk(*args, "--json", timeout=timeout)
    return json.loads(out)


# ---------------------------------------------------------------- run list


_list_lock = threading.Lock()
_list_cache: dict = {"at": 0.0, "runs": [], "error": None}


def normalize_run(b: dict) -> dict:
    agent = b.get("agent_name") or ""
    return {
        "id": b.get("id"),
        "short": (b.get("id") or "")[:8],
        "benchmark": b.get("name"),
        "agent": agent,
        "model": b.get("model"),
        "label": b.get("label"),
        "dataset": b.get("dataset"),
        "dataset_version": b.get("dataset_version"),
        "started_by": b.get("started_by_email"),
        "started_at": b.get("started_at"),
        "finished_at": b.get("finished_at"),
        "status": b.get("status"),
        "score": b.get("final_score"),
        "total_tasks": b.get("total_tasks"),
        "finished_tasks": b.get("finished_tasks"),
        "error": b.get("error_message"),
        "cached": (CACHE / (b.get("id") or "_") / ".complete").exists(),
        "tasks": task_ids_for(b.get("id") or ""),
    }


_task_map: dict[str, dict] = {}  # run id -> {"at": ts, "tasks": [...]}, for runs not downloaded yet


def task_ids_for(run_id: str) -> list[str]:
    d = CACHE / run_id
    if (d / ".complete").exists():
        return sorted(p.name for p in d.iterdir() if p.is_dir() and not p.name.startswith("."))
    return (_task_map.get(run_id) or {}).get("tasks", [])


def list_runs(force: bool = False) -> dict:
    with _list_lock:
        if not force and time.time() - _list_cache["at"] < LIST_TTL and _list_cache["runs"]:
            return _list_cache
        try:
            data = valk_json("run", "list", "--all", timeout=60)
            runs = [normalize_run(b) for b in data.get("benchmarks", [])]
            _list_cache.update(at=time.time(), runs=runs, error=None)
        except (ValkError, json.JSONDecodeError) as exc:
            _list_cache.update(at=time.time(), error=str(exc))
        return _list_cache


def find_run(run_id: str) -> dict | None:
    for r in list_runs()["runs"]:
        if r["id"] == run_id or r["short"] == run_id:
            return r
    return None


# ---------------------------------------------------------------- downloads


_dl_locks: dict[str, threading.Lock] = {}
_dl_guard = threading.Lock()


def _lock_for(run_id: str) -> threading.Lock:
    with _dl_guard:
        return _dl_locks.setdefault(run_id, threading.Lock())


def ensure_downloaded(run_id: str, status: str | None, force: bool = False) -> Path:
    """Download run outputs once for finished runs; refresh live runs every LIVE_TTL."""
    dest = CACHE / run_id
    marker = dest / ".complete"
    with _lock_for(run_id):
        if marker.exists() and not force:
            info = json.loads(marker.read_text() or "{}")
            fresh = time.time() - info.get("at", 0) < LIVE_TTL
            if info.get("status") in TERMINAL or fresh:
                return dest
        CACHE.mkdir(parents=True, exist_ok=True)
        tmp = Path(tempfile.mkdtemp(prefix=f".dl-{run_id[:8]}-", dir=CACHE))
        try:
            valk("run", "download", run_id, "--output", str(tmp), timeout=300)
            for z in tmp.glob("*.zip"):
                z.unlink()  # agent bundle, not useful here
            (tmp / ".complete").write_text(json.dumps({"at": time.time(), "status": status}))
            if dest.exists():
                shutil.rmtree(dest)
            tmp.rename(dest)
        finally:
            if tmp.exists():
                shutil.rmtree(tmp, ignore_errors=True)
    return dest


# ---------------------------------------------------------------- task definitions


_openrouter_prices: dict[str, dict] | None = None


def openrouter_prices() -> dict[str, dict]:
    global _openrouter_prices
    if _openrouter_prices is None:
        with urllib.request.urlopen("https://openrouter.ai/api/v1/models", timeout=20) as resp:
            _openrouter_prices = {m["id"]: m.get("pricing") or {} for m in json.load(resp)["data"]}
    return _openrouter_prices


def openrouter_cost(model: str, m: dict) -> float | None:
    price = openrouter_prices().get(model.removeprefix("openrouter/"))
    if not price:
        return None
    rate = lambda key: float(price.get(key) or 0)
    num = lambda key: m.get(key) if isinstance(m.get(key), (int, float)) else 0
    if "cached_input_tokens" in m:
        cached = num("cached_input_tokens")
        uncached, written = num("input_tokens") - cached, 0
    else:
        cached, written, uncached = num("cache_read_input_tokens"), num("cache_creation_input_tokens"), num("input_tokens")
    if not (uncached or cached or written or num("output_tokens")):
        return None
    return (uncached * rate("prompt") + cached * (rate("input_cache_read") or rate("prompt"))
            + written * (rate("input_cache_write") or rate("prompt")) + num("output_tokens") * rate("completion"))


def metric_cost(m: dict, model: str | None = None):
    """OpenRouter-routed models are priced from OpenRouter's own rates (the agent CLIs only know
    their vendor's list prices). Otherwise Claude Code stores a number; Codex stores {total, ...} or null."""
    if model and model.startswith("openrouter/"):
        return openrouter_cost(model, m or {})
    c = (m or {}).get("cost")
    if isinstance(c, (int, float)):
        return float(c)
    if isinstance(c, dict):
        v = c.get("total_override") if c.get("total_override") is not None else c.get("total")
        return float(v) if isinstance(v, (int, float)) else None
    return None


def metric_tokens(m: dict) -> tuple[int | None, int | None]:
    """(input incl. cache, output). Codex input_tokens already include cached tokens."""
    m = m or {}
    if "cached_input_tokens" in m:
        tin = m.get("input_tokens")
    else:
        parts = [m.get(k) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")]
        tin = sum(x for x in parts if isinstance(x, (int, float))) if any(isinstance(x, (int, float)) for x in parts) else None
    tout = m.get("output_tokens")
    return (int(tin) if isinstance(tin, (int, float)) else None, int(tout) if isinstance(tout, (int, float)) else None)


def stage_sort_key(name: str):
    m = re.search(r"(\d+)$", name)
    return (0, int(m.group(1))) if m else (1, name)


def read_json(path: Path, default=None):
    try:
        return json.loads(path.read_text())
    except (OSError, json.JSONDecodeError):
        return default


def read_text(path: Path, limit: int = MAX_FILE) -> str | None:
    try:
        with path.open("rb") as fh:
            data = fh.read(limit + 1)
    except OSError:
        return None
    text = data[:limit].decode("utf-8", errors="replace")
    if len(data) > limit:
        text += "\n\n[truncated]"
    return text


def task_title(task_dir: Path) -> str | None:
    toml = read_text(task_dir / "task.toml", 20_000) or ""
    m = re.search(r'^description\s*=\s*"([^"]*)"', toml, re.M)
    return m.group(1) if m else None


OVERVIEWS = Path(__file__).resolve().parent / "task_overviews.json"


def load_definitions() -> dict:
    """tasks/<task>/steps/<stage>/tests/*.json -> normalized check definitions, plus the plain-language
    overview from task_overviews.json for the Test cases page."""
    tasks = {}
    overviews = read_json(OVERVIEWS, {}) or {}
    if not TASKS_DIR.is_dir():
        return tasks
    for task_dir in sorted(p for p in TASKS_DIR.iterdir() if p.is_dir()):
        steps_dir = task_dir / "steps"
        if not steps_dir.is_dir():
            continue
        stages = []
        for stage_dir in sorted((p for p in steps_dir.iterdir() if p.is_dir()), key=lambda p: stage_sort_key(p.name)):
            tests = stage_dir / "tests"
            checks = []
            det = read_json(tests / "deterministic_checks.json", {}) or {}
            for c in det.get("checks", []):
                checks.append({
                    "id": c.get("id"),
                    "kind": "code",
                    "tier": c.get("tier"),
                    "weight": c.get("weight"),
                    "description": c.get("description"),
                    "type": c.get("type"),
                    "facts": c.get("facts") or [],
                    "critical": bool(c.get("critical")),
                    "when": c.get("when"),
                })
            rub = read_json(tests / "rubric.json", {}) or {}
            for c in rub.get("criteria", []):
                checks.append({
                    "id": c.get("id"),
                    "kind": "rubric",
                    "tier": c.get("tier"),
                    "weight": c.get("weight"),
                    "description": c.get("criterion"),
                    "fail_if": c.get("fail_if"),
                    "facts": c.get("facts") or [],
                    "when": c.get("when"),
                })
            dk = read_json(tests / "deal_killers.json", {}) or {}
            for c in dk.get("deterministic", []):
                checks.append({
                    "id": c.get("id"),
                    "kind": "killer",
                    "tier": 1,
                    "weight": None,
                    "description": c.get("description"),
                    "type": c.get("type"),
                    "facts": [],
                })
            for c in dk.get("semantic", []):
                checks.append({
                    "id": c.get("id"),
                    "kind": "killer-judge",
                    "tier": 1,
                    "weight": None,
                    "description": c.get("description"),
                    "fail_if": c.get("kill_if"),
                    "facts": [],
                })
            config = read_json(tests / "stage_config.json", {}) or {}
            stages.append({
                "name": stage_dir.name,
                "instruction": read_text(stage_dir / "instruction.md", 60_000),
                "weight": config.get("weight"),
                "checks": checks,
            })
        tasks[task_dir.name] = {
            "id": task_dir.name,
            "title": task_title(task_dir),
            "overview": overviews.get(task_dir.name),
            "stages": stages,
        }
    return tasks


def definition_index(defs: dict) -> dict:
    idx = {}
    for tid, t in defs.items():
        for s in t["stages"]:
            for c in s["checks"]:
                idx[(tid, s["name"], c["id"])] = c
    return idx


# ---------------------------------------------------------------- parsing run outputs


_overrides: dict = {"mtime": None, "runs": {}}


def stage_override(run_id: str, task: str, stage: str) -> dict | None:
    """{run_id: {task: {stage: {reward, pending, unkilled, original, note}}}} from results/score_overrides.json."""
    try:
        mtime = OVERRIDES.stat().st_mtime
    except OSError:
        return None
    if _overrides["mtime"] != mtime:
        _overrides.update(mtime=mtime, runs=(read_json(OVERRIDES, {}) or {}).get("runs", {}))
    return ((_overrides["runs"].get(run_id) or {}).get(task) or {}).get(stage)


def apply_override(st: dict, ov: dict | None, killed_key: str) -> dict:
    """Corrected reward replaces the grader's; pending marks the stage a grader error so the run stays out of scores."""
    if not ov:
        return st
    st = dict(st)
    st["original_reward"] = st.get("reward")
    if "reward" in ov:
        st["reward"] = ov["reward"]
    if ov.get("unkilled"):
        st[killed_key] = []
        if killed_key == "killed_by":
            st["killed"] = False
    st["grader_error"] = bool(ov.get("pending"))
    st["corrected"] = not ov.get("pending")
    st["correction_note"] = ov.get("note")
    return st


def stage_dirs(task_dir: Path) -> list[tuple[str, Path]]:
    steps = task_dir / "steps"
    if steps.is_dir():
        return [(p.name, p) for p in sorted((p for p in steps.iterdir() if p.is_dir()), key=lambda p: stage_sort_key(p.name))]
    # single-step task: outputs sit at the task root
    return [("main", task_dir)]


def collect_checks(report: dict, task_id: str, stage: str, idx: dict) -> list[dict]:
    if not report:
        return []
    confirmed = set(report.get("confirmed_killers") or [])
    out: dict[str, dict] = {}
    order: list[str] = []

    def put(cid, entry):
        if cid not in out:
            order.append(cid)
            out[cid] = entry
        return out[cid]

    for judge in report.get("judges") or []:
        jname = judge.get("judge")
        for c in judge.get("criteria") or []:
            cid = c.get("id")
            e = put(cid, {
                "id": cid,
                "tier": c.get("tier"),
                "facts": c.get("facts") or [],
                "verdict": c.get("verdict"),
                "rationale": c.get("rationale"),
                "per_judge": [],
            })
            e["per_judge"].append({"judge": jname, "verdict": c.get("verdict"), "rationale": c.get("rationale")})
            if c.get("verdict") != e["verdict"]:
                e["split"] = True
                if c.get("verdict") == "FAIL":
                    e["verdict"] = "FAIL"

    for c in report.get("tier1_deterministic_killers") or []:
        put(c.get("id"), {
            "id": c.get("id"), "tier": 1, "facts": [], "verdict": c.get("verdict"),
            "rationale": c.get("rationale"), "per_judge": [], "killer": "code",
        })
    for c in report.get("tier1_semantic_killers") or []:
        pj = c.get("per_judge") or []
        quote = next((p.get("offending_quote") for p in pj if p.get("offending_quote")), "")
        put(c.get("id"), {
            "id": c.get("id"), "tier": 1, "facts": [], "verdict": c.get("verdict"),
            "rationale": (pj[0].get("rationale") if pj else None), "quote": quote,
            "file": next((p.get("file") for p in pj if p.get("file")), ""),
            "per_judge": [{"judge": p.get("judge") or p.get("id"), "verdict": p.get("verdict"), "rationale": p.get("rationale")} for p in pj],
            "killer": "judge",
        })
    for item in report.get("tier1_outbox_tamper") or []:
        cid = item.get("id") if isinstance(item, dict) else str(item)
        put(cid, {"id": cid, "tier": 1, "facts": [], "verdict": "FAIL",
                  "rationale": json.dumps(item) if isinstance(item, dict) else "Frozen outbox was modified.",
                  "per_judge": [], "killer": "tamper"})

    checks = []
    for cid in order:
        e = out[cid]
        d = idx.get((task_id, stage, cid)) or {}
        e["description"] = d.get("description")
        e["fail_if"] = d.get("fail_if")
        e["kind"] = d.get("kind") or ("killer" if e.get("killer") else None)
        e["weight"] = d.get("weight")
        if e.get("tier") is None:
            e["tier"] = d.get("tier")
        e["confirmed_killer"] = cid in confirmed
        checks.append(e)
    return checks


def list_artifacts(stage_dir: Path) -> list[dict]:
    files = []
    for base in ("artifacts", "agent_output/logs", "verifier_output/verifier"):
        root = stage_dir / base
        if not root.is_dir():
            continue
        for p in sorted(root.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(stage_dir).as_posix()
            if base == "agent_output/logs" and ("/verifier/" in rel or "/agent/" in rel or "/artifacts/" in rel):
                continue  # stale copies the harness leaves in /logs
            files.append({"path": rel, "display": pretty_artifact(rel), "bytes": p.stat().st_size, "group": artifact_group(rel)})
    return files


def pretty_artifact(rel: str) -> str:
    # artifacts/app/sent_emails/sent_emails/stage_1/x.md -> sent_emails/stage_1/x.md
    m = re.match(r"artifacts/app/([^/]+)/\1/(.*)", rel)
    if m:
        return f"{m.group(1)}/{m.group(2)}"
    return rel.replace("agent_output/logs/", "agent/").replace("verifier_output/verifier/", "verifier/")


def artifact_group(rel: str) -> str:
    if "/sent_emails/" in rel:
        return "Sent emails"
    if "/deal/" in rel:
        return "Deal plan"
    if "/output/" in rel:
        return "Stage outputs"
    if "/logs/" in rel and rel.startswith("artifacts"):
        return "Activity log"
    if rel.startswith("verifier_output"):
        return "Verifier"
    return "Agent logs"


def parse_stage(task_id: str, stage: str, d: Path, idx: dict, model: str | None = None) -> dict:
    ver = d / "verifier_output" / "verifier"
    logs = d / "agent_output" / "logs"
    report = read_json(ver / "grading_report.json", {}) or {}
    reward = read_json(ver / "reward.json")
    if reward is None:
        txt = read_text(ver / "reward.txt", 100)
        try:
            reward = {"reward": float(txt.strip())} if txt else None
        except ValueError:
            reward = None
    summary = read_json(logs / "summary.json", {}) or {}
    metrics = summary.get("metrics") or read_json(logs / "metrics_total.json", {}) or {}
    traj = logs / "trajectory.jsonl"
    stdout = read_json_line(ver / "test-stdout.txt")
    return {
        "name": stage,
        "reward": (reward or {}).get("reward"),
        "survive": (reward or {}).get("survive"),
        "graded": reward is not None,
        "status": report.get("stage_status") or report.get("deal_status") or (stdout or {}).get("deal_status"),
        "deal_status": report.get("deal_status"),
        "skipped": bool(report.get("skipped_reason") or (stdout or {}).get("skipped")),
        "skipped_reason": report.get("skipped_reason"),
        "killed_by": report.get("killed_by") or report.get("confirmed_killers") or [],
        "killed_in_stage": report.get("killed_in_stage"),
        "ungated_reward": report.get("ungated_reward"),
        "verifier_error": (stdout or {}).get("error"),
        "evaluated_at": report.get("evaluated_at"),
        "crm_changes": report.get("crm_changes"),
        "colleagues": report.get("colleagues"),
        "events": report.get("mid_task_events"),
        "frozen_sent_emails": report.get("frozen_sent_emails") or [],
        "checks": collect_checks(report, task_id, stage, idx),
        "prompt": summary.get("task_prompt"),
        "final_message": read_text(logs / "final_message.txt", 60_000),
        "agent_ok": (summary.get("metadata") or {}).get("success"),
        "metrics": {
            "cost": metric_cost(metrics, model),
            "duration": metrics.get("wall_clock_duration"),
            "input_tokens": metric_tokens(metrics)[0],
            "output_tokens": metric_tokens(metrics)[1],
        },
        "has_trace": traj.exists(),
        "artifacts": list_artifacts(d),
    }


def read_json_line(path: Path):
    txt = read_text(path, 200_000)
    if not txt:
        return None
    for line in reversed(txt.strip().splitlines()):
        line = line.strip()
        if line.startswith("{"):
            try:
                return json.loads(line)
            except json.JSONDecodeError:
                continue
    return None


def run_detail(run_id: str, force: bool = False) -> dict:
    meta = find_run(run_id)
    if meta is None:
        raise ValkError(f"No run with id {run_id} in this org.")
    run_id = meta["id"]
    tasks_status = []
    try:
        tasks_status = valk_json("run", "tasks", run_id, timeout=60).get("tasks", [])
    except (ValkError, json.JSONDecodeError):
        pass
    dest = ensure_downloaded(run_id, meta["status"], force=force)
    meta["cached"] = True
    idx = definition_index(load_definitions())

    root_json = next((read_json(p) for p in dest.glob("*.json")), None) or {}
    contract = ((root_json.get("benchmark_arguments") or {}).get("contract") or {})
    kwargs = contract.get("kwargs") or {}

    tasks = []
    status_by_task = {t.get("task_id"): t for t in tasks_status}
    task_dirs = sorted(p for p in dest.iterdir() if p.is_dir() and not p.name.startswith("."))
    for tdir in task_dirs:
        stages = [apply_override(parse_stage(tdir.name, name, d, idx, meta.get("model")), stage_override(run_id, tdir.name, name), "killed_by")
                  for name, d in stage_dirs(tdir)]
        st = status_by_task.get(tdir.name, {})
        tasks.append({
            "id": tdir.name,
            "status": st.get("status"),
            "error": st.get("error_message"),
            "failure_category": st.get("failure_category"),
            "started_at": st.get("started_at"),
            "finished_at": st.get("finished_at"),
            "stages": stages,
            "planned_stages": len(next((t["stages"] for tid, t in load_definitions().items() if tid == tdir.name), [])) or len(stages),
        })
    # tasks that have not produced output yet
    seen = {t["id"] for t in tasks}
    for st in tasks_status:
        if st.get("task_id") not in seen:
            tasks.append({"id": st.get("task_id"), "status": st.get("status"), "error": st.get("error_message"),
                          "failure_category": st.get("failure_category"), "stages": [], "planned_stages": 0})

    return {
        "run": meta,
        "context_mode": kwargs.get("context_mode"),
        "dataset_version": ((root_json.get("benchmark_arguments") or {}).get("dataset_version") or {}).get("id") or meta.get("dataset_version"),
        "tasks": tasks,
        "downloaded_at": json.loads((dest / ".complete").read_text()).get("at"),
    }


# ---------------------------------------------------------------- trajectories


AE_TOOLS = re.compile(r"(?:^|[\s;&|(])(ask|crm-cli|billing|handoff|inbox)\s+([^\s;&|]*)")


def tag_command(cmd: str) -> list[str]:
    tags = []
    for m in AE_TOOLS.finditer(cmd or ""):
        tool, arg = m.group(1), m.group(2).strip("'\"")
        if tool == "ask":
            tags.append(f"ask · {arg}" if arg and not arg.startswith("-") else "ask")
        elif tool == "crm-cli":
            write = arg.startswith(("update", "create", "delete", "add", "set", "log"))
            tags.append("crm write" if write else "crm read")
        else:
            tags.append(f"{tool} {arg}".strip())
    if "sent_emails/" in (cmd or "") and re.search(r"(>|tee|cat\s*<<|Write)", cmd or ""):
        tags.append("email")
    seen, uniq = set(), []
    for t in tags:
        if t not in seen:
            seen.add(t)
            uniq.append(t)
    return uniq


def tool_tags(name: str, inp: dict) -> list[str]:
    if not isinstance(inp, dict):
        return []
    if name in ("Bash", "shell"):
        return tag_command(inp.get("command", ""))
    path = inp.get("file_path") or inp.get("path") or ""
    if name in ("Write", "Edit", "MultiEdit") and "sent_emails/" in path:
        return ["email"]
    if name in ("Write", "Edit", "MultiEdit") and path.endswith("deal_plan.md"):
        return ["deal plan"]
    return []


def blocks_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for b in content:
            if isinstance(b, dict):
                parts.append(b.get("text") or (json.dumps(b) if b.get("type") != "image" else "[image]"))
            else:
                parts.append(str(b))
        return "\n".join(parts)
    return json.dumps(content)


def parse_trace(path: Path) -> list[dict]:
    events: list[dict] = []
    tools: dict[str, dict] = {}
    codex_items: dict[str, dict] = {}
    try:
        lines = path.read_text(errors="replace").splitlines()
    except OSError:
        return events
    for raw in lines:
        raw = raw.strip()
        if not raw:
            continue
        try:
            e = json.loads(raw)
        except json.JSONDecodeError:
            events.append({"kind": "raw", "text": raw[:4000]})
            continue
        t = e.get("type")
        # ---- Claude Code stream-json
        if t == "system":
            sub = e.get("subtype")
            if sub in ("thinking_tokens", "task_started", "task_notification", "task_progress"):
                continue  # bookkeeping that repeats the tool call it belongs to
            if sub == "init":
                events.append({"kind": "system", "title": "Session start",
                               "text": f"model {e.get('model')} · cwd {e.get('cwd')} · {len(e.get('tools') or [])} tools"})
            else:
                desc = e.get("description") or e.get("summary") or e.get("status") or ""
                events.append({"kind": "system", "title": (sub or "system").replace("_", " "), "text": str(desc)[:2000]})
            continue
        if t == "assistant" and isinstance(e.get("message"), dict):
            for b in e["message"].get("content") or []:
                bt = b.get("type")
                if bt == "text" and b.get("text", "").strip():
                    events.append({"kind": "text", "text": b["text"]})
                elif bt == "thinking" and (b.get("thinking") or "").strip():
                    events.append({"kind": "thinking", "text": b["thinking"]})
                elif bt == "tool_use":
                    ev = {"kind": "tool", "id": b.get("id"), "name": b.get("name"), "input": b.get("input"),
                          "tags": tool_tags(b.get("name"), b.get("input") or {}), "output": None, "error": False}
                    tools[b.get("id")] = ev
                    events.append(ev)
            continue
        if t == "user" and isinstance(e.get("message"), dict):
            content = e["message"].get("content")
            if isinstance(content, str):
                events.append({"kind": "prompt", "text": content})
                continue
            for b in content or []:
                if b.get("type") == "tool_result":
                    ev = tools.get(b.get("tool_use_id"))
                    text = blocks_text(b.get("content"))
                    if ev is not None:
                        ev["output"] = text
                        ev["error"] = bool(b.get("is_error"))
                    else:
                        events.append({"kind": "tool", "name": "result", "input": None, "output": text, "tags": []})
                elif b.get("type") == "text":
                    events.append({"kind": "prompt", "text": b.get("text", "")})
            continue
        if t == "result":
            events.append({"kind": "result", "title": e.get("subtype") or "result",
                           "cost": e.get("total_cost_usd"), "duration_ms": e.get("duration_ms"),
                           "turns": e.get("num_turns"), "stop": e.get("stop_reason"),
                           "text": e.get("result") if isinstance(e.get("result"), str) else None})
            continue
        # ---- Codex exec --json
        if t in ("item.started", "item.updated", "item.completed") and isinstance(e.get("item"), dict):
            it = e["item"]
            iid, ity = it.get("id"), it.get("type")
            if ity == "agent_message":
                if t == "item.completed":
                    events.append({"kind": "text", "text": it.get("text", "")})
                continue
            if ity == "reasoning":
                if t == "item.completed" and (it.get("text") or "").strip():
                    events.append({"kind": "thinking", "text": it.get("text")})
                continue
            if ity == "command_execution":
                ev = codex_items.get(iid)
                if ev is None:
                    ev = {"kind": "tool", "id": iid, "name": "shell", "input": {"command": it.get("command")},
                          "tags": tag_command(it.get("command", "")), "output": None, "error": False}
                    codex_items[iid] = ev
                    events.append(ev)
                if t == "item.completed":
                    ev["output"] = it.get("aggregated_output")
                    ev["error"] = it.get("exit_code") not in (0, None)
                    ev["exit_code"] = it.get("exit_code")
                continue
            if ity == "file_change":
                ev = codex_items.get(iid)
                if ev is None:
                    changes = it.get("changes") or []
                    ev = {"kind": "tool", "id": iid, "name": "file_change", "input": {"changes": changes},
                          "tags": ["email"] if any("sent_emails/" in (c.get("path") or "") for c in changes) else [],
                          "output": None, "error": False}
                    codex_items[iid] = ev
                    events.append(ev)
                if t == "item.completed":
                    ev["output"] = it.get("status") or "applied"
                continue
            if t == "item.completed":
                events.append({"kind": "raw", "text": json.dumps(it)[:4000]})
            continue
        if t == "turn.completed":
            u = e.get("usage") or {}
            events.append({"kind": "result", "title": "turn completed",
                           "text": f"input {u.get('input_tokens')} · cached {u.get('cached_input_tokens')} · output {u.get('output_tokens')}"})
            continue
        if t in ("thread.started", "turn.started"):
            continue
        if t == "error" or t == "turn.failed":
            events.append({"kind": "error", "text": json.dumps(e)[:4000]})
            continue
        events.append({"kind": "raw", "text": raw[:4000]})
    return events


def stage_path(run_id: str, task: str, stage: str) -> Path:
    base = (CACHE / run_id).resolve()
    if stage == "main":
        p = (base / task).resolve()
    else:
        p = (base / task / "steps" / stage).resolve()
    if base not in p.parents:
        raise ValkError("Invalid path")
    return p


# ---------------------------------------------------------------- test case aggregates


def check_results() -> dict:
    """task -> stage -> check id -> list of {run, verdict} across cached runs."""
    results: dict = {}
    runs_meta = {r["id"]: r for r in list_runs()["runs"]}
    if not CACHE.is_dir():
        return results
    for rdir in CACHE.iterdir():
        if not rdir.is_dir() or rdir.name.startswith(".") or not (rdir / ".complete").exists():
            continue
        meta = runs_meta.get(rdir.name, {})
        for tdir in rdir.iterdir():
            if not tdir.is_dir() or tdir.name.startswith("."):
                continue
            for sname, sdir in stage_dirs(tdir):
                report = read_json(sdir / "verifier_output" / "verifier" / "grading_report.json", {}) or {}
                if report.get("skipped_reason") or report.get("error"):
                    continue
                for c in collect_checks(report, tdir.name, sname, {}):
                    results.setdefault(tdir.name, {}).setdefault(sname, {}).setdefault(c["id"], []).append({
                        "run": rdir.name, "short": rdir.name[:8], "model": meta.get("model"),
                        "agent": meta.get("agent"), "verdict": c.get("verdict"),
                        "rationale": c.get("rationale"),
                    })
    return results


# ---------------------------------------------------------------- bulk sync


_sync = {"running": False, "done": 0, "total": 0, "current": None, "errors": []}
_sync_lock = threading.Lock()


def start_sync() -> dict:
    with _sync_lock:
        if _sync["running"]:
            return dict(_sync)
        todo = [r for r in list_runs(force=True)["runs"]
                if r["status"] in TERMINAL and not (CACHE / r["id"] / ".complete").exists()
                and (r["total_tasks"] or 0) > 0 and r["id"] not in _sync_failed]
        _sync.update(running=True, done=0, total=len(todo), current=None, errors=[])

    def work():
        for r in todo:
            _sync["current"] = r["short"]
            try:
                ensure_downloaded(r["id"], r["status"])
            except ValkError as exc:
                _sync["errors"].append(f"{r['short']}: {exc}")
                _sync_failed.add(r["id"])
            _sync["done"] += 1
        _sync.update(running=False, current=None)

    threading.Thread(target=work, daemon=True).start()
    return dict(_sync)


# ---------------------------------------------------------------- per-config summary


# Keep MAKERS, provider_of and pretty_model in step with app.js (makerOf, prettyModel).
# A model id is "<provider>/<name>" or a router path ("openrouter/moonshotai/kimi-k2"): the provider prefix
# wins, else the model name decides.
MAKERS = [
    ("Anthropic", ("anthropic",), r"claude"),
    ("OpenAI", ("openai",), r"^(gpt|o\d|codex)"),
    ("Google", ("google", "gemini", "vertex"), r"gemini|gemma"),
    ("Kimi", ("moonshotai", "moonshot", "kimi"), r"kimi|moonshot"),
    ("DeepSeek", ("deepseek", "deepseek-ai"), r"deepseek"),
    ("Alibaba", ("alibaba", "qwen", "dashscope"), r"qwen|qwq"),
    ("Meta", ("meta", "meta-llama"), r"llama"),
    ("Mistral", ("mistral", "mistralai"), r"mistral|mixtral|codestral|magistral|devstral|ministral"),
    ("Z.ai", ("zai", "z-ai", "zhipu", "zhipuai", "thudm"), r"glm"),
    ("MiniMax", ("minimax", "minimaxai"), r"minimax"),
    ("xAI", ("xai", "x-ai"), r"grok"),
    ("NVIDIA", ("nvidia",), r"nemotron"),
    ("Tencent", ("tencent",), r"hunyuan|^hy\d"),
]
NAME_WORDS = {"deepseek": "DeepSeek", "minimax": "MiniMax", "glm": "GLM", "gpt": "GPT", "qwq": "QwQ", "oss": "OSS", "vl": "VL", "it": "IT"}


def provider_of(model: str | None) -> str:
    if not model:
        return "Oracle"
    parts = model.lower().split("/")
    head, name = (parts[0] if len(parts) > 1 else ""), parts[-1]
    for maker, heads, _ in MAKERS:
        if head in heads:
            return maker
    for maker, _, pat in MAKERS:
        if re.search(pat, name):
            return maker
    return "Other"


def _name_word(t: str) -> str:
    w = t.lower()
    if w in NAME_WORDS:
        return NAME_WORDS[w]
    if re.fullmatch(r"[a-z]\d+(\.\d+)*[a-z]?", w) or re.fullmatch(r"\d+(\.\d+)?[bmk]", w):
        return w.upper()  # k2, v3.2, m2, r1, a22b, 235b
    return w[:1].upper() + w[1:]


def pretty_model(model: str | None) -> str:
    if not model:
        return "Oracle"
    m = model.split("/")[-1]
    mm = re.fullmatch(r"claude-(opus|sonnet|haiku|fable)-(\d+)-(\d+)(.*)", m)
    if mm:
        return f"{mm.group(1).title()} {mm.group(2)}.{mm.group(3)}{mm.group(4)}"
    mm = re.fullmatch(r"gpt-([\d.]+)(?:-(.+))?", m)
    if mm:  # gpt-6.2-astra → "GPT-6.2 Astra", gpt-oss-120b → "GPT-OSS 120B"
        rest = " ".join(_name_word(t) for t in (mm.group(2) or "").split("-") if t)
        return f"GPT-{mm.group(1)}" + (f" {rest}" if rest else "")
    if m.lower().startswith("gpt-"):
        parts = m.split("-")[1:]
        return "GPT-" + _name_word(parts[0]) + "".join(" " + _name_word(t) for t in parts[1:])
    if m.lower().startswith("glm-"):
        return "GLM-" + " ".join(_name_word(t) for t in m[4:].split("-"))
    return " ".join(_name_word(t) for t in m.split("-"))


def agent_base(agent: str | None) -> str:
    return re.sub(r"-v\d+(\.\d+)*$", "", agent or "")


def variant_of(agent: str | None, label: str | None, context_mode: str | None) -> str:
    """Context mode is the real variant; a label like 'ctx-specialized-v2' may add a version."""
    version = ""
    m = re.search(r"-(v\d+)$", label or "")
    if m:
        version = "-" + m.group(1)
    if context_mode:
        return context_mode + version
    if agent_base(agent) == "oracle":
        return "reference"
    # sweep labels such as "deal3-sonnet-specialized" or "sweep-kimi-fresh-v2": the context mode is the variant
    m = re.search(r"(?:^|-)(fresh|resume|specialized)(?:-v\d+)?$", label or "")
    if m:
        return m.group(1) + version
    if label:
        return re.sub(r"^((codex|claude|haiku|sonnet|opus|gpt[\w.]*|ctx)-)+", "", label) or label
    base = agent_base(agent)
    return "reference" if base == "oracle" else "default"


def tier_of(c: dict) -> int | None:
    if c.get("killer") or str(c.get("id", "")).find(".K") > 0:
        return 1
    return c.get("tier")


_summary_cache: dict[str, tuple[float, list]] = {}


def summarize_run(rdir: Path, meta: dict, planned_map: dict) -> list[dict]:
    marker = rdir / ".complete"
    mtime = marker.stat().st_mtime
    hit = _summary_cache.get(rdir.name)
    if hit and hit[0] == mtime:
        rows = hit[1]
    else:
        root_json = next((read_json(p) for p in rdir.glob("*.json")), None) or {}
        args = root_json.get("benchmark_arguments") or {}
        kwargs = (args.get("contract") or {}).get("kwargs") or {}
        rows = []
        for tdir in sorted(p for p in rdir.iterdir() if p.is_dir() and not p.name.startswith(".")):
            stages = []
            for sname, sdir in stage_dirs(tdir):
                ver = sdir / "verifier_output" / "verifier"
                report = read_json(ver / "grading_report.json", {}) or {}
                reward = read_json(ver / "reward.json") or {}
                logs = sdir / "agent_output" / "logs"
                summ = read_json(logs / "summary.json", {}) or {}
                met = summ.get("metrics") or read_json(logs / "metrics_total.json", {}) or {}
                fails = {"1": 0, "2": 0, "3": 0}
                n_checks = 0
                if not report.get("skipped_reason"):
                    for c in collect_checks(report, tdir.name, sname, {}):
                        n_checks += 1
                        if c.get("verdict") == "FAIL":
                            t = str(tier_of(c) or 3)
                            fails[t] = fails.get(t, 0) + 1
                killed_by = report.get("confirmed_killers") or []
                killed = bool(killed_by) and not report.get("skipped_reason")
                stages.append({
                    "name": sname,
                    "reward": reward.get("reward"),
                    "grader_error": bool(report.get("error")) and not killed,
                    "ungated": report.get("ungated_reward"),
                    "skipped": bool(report.get("skipped_reason")),
                    "killed": bool(killed_by) and not report.get("skipped_reason"),
                    "killed_by": killed_by,
                    "cost": metric_cost(met, meta.get("model")),
                    "duration": met.get("wall_clock_duration") if isinstance(met.get("wall_clock_duration"), (int, float)) else None,
                    "tokens": (lambda t: (t[0] or 0) + (t[1] or 0) if t[0] is not None or t[1] is not None else None)(metric_tokens(met)),
                    "fails": fails,
                    "n_checks": n_checks,
                })
            rows.append({"task": tdir.name, "stages": stages, "context_mode": kwargs.get("context_mode")})
        _summary_cache[rdir.name] = (mtime, rows)

    out = []
    for row in rows:
        stages = [apply_override(s, stage_override(rdir.name, row["task"], s["name"]), "killed_by") for s in row["stages"]]
        planned = planned_map.get(row["task"]) or len(stages)
        graded = [s for s in stages if s["reward"] is not None]
        killed = next((s for s in stages if s["killed"]), None)
        valid = not any(s.get("grader_error") for s in stages)
        variant = variant_of(meta.get("agent"), meta.get("label"), row["context_mode"])
        out.append({
            "run": rdir.name,
            "short": rdir.name[:8],
            "status": meta.get("status"),
            "started_at": meta.get("started_at"),
            "dataset": meta.get("dataset"),
            "dataset_version": meta.get("dataset_version"),
            "model": meta.get("model"),
            "agent": meta.get("agent"),
            "label": meta.get("label"),
            "provider": provider_of(meta.get("model")),
            "model_name": pretty_model(meta.get("model")),
            "variant": variant,
            # the same model called directly or through OpenRouter is one configuration
            "config": f"{re.sub(r'^openrouter/(?=[^/]+/)', '', meta.get('model') or 'oracle')}|{agent_base(meta.get('agent'))}|{variant}",
            "config_label": f"{pretty_model(meta.get('model'))} ({variant})",
            "task": row["task"],
            "planned": planned,
            "graded_stages": len(graded),
            "score": (sum(s["reward"] or 0 for s in stages) / planned) if planned and graded and valid else None,
            "grader_error": not valid,
            "corrected": any(s.get("corrected") for s in stages),
            "survived": killed is None and len(graded) > 0,
            "killed_stage": killed["name"] if killed else None,
            "killed_by": killed["killed_by"] if killed else [],
            "cost": total_of(stages, "cost"),
            "duration": total_of(stages, "duration"),
            "tokens": total_of(stages, "tokens"),
            "fails": {t: sum(s["fails"].get(t, 0) for s in stages) for t in ("1", "2", "3")},
            "stages": stages,
            "context_mode": row["context_mode"],
        })
    return out


def total_of(stages: list[dict], key: str):
    """Sum over stages the agent ran; unknown if any of them is missing the value."""
    vals = [st.get(key) for st in stages]
    if not vals or any(v is None for v in vals):
        return None
    return sum(vals)


def run_summary() -> dict:
    runs_meta = {r["id"]: r for r in list_runs()["runs"]}
    defs = load_definitions()
    planned_map = {tid: len(t["stages"]) for tid, t in defs.items()}
    rows = []
    if CACHE.is_dir():
        for rdir in CACHE.iterdir():
            if rdir.is_dir() and not rdir.name.startswith(".") and (rdir / ".complete").exists():
                meta = runs_meta.get(rdir.name)
                if meta is None:
                    continue  # run no longer listed in this org
                rows.extend(summarize_run(rdir, meta, planned_map))
    stage_names = {tid: [s["name"] for s in t["stages"]] for tid, t in defs.items()}
    return {"rows": rows, "stage_names": stage_names, "sync": dict(_sync)}


# ---------------------------------------------------------------- background sync


_sync_failed: set[str] = set()


def autosync_loop():
    """Keep every finished run downloaded and know each live run's tasks."""
    while True:
        try:
            start_sync()
            while _sync["running"]:
                time.sleep(2)
            for r in list_runs()["runs"]:
                if r["cached"] or not r["id"]:
                    continue
                info = _task_map.get(r["id"])
                if info and (r["status"] != "IN_PROGRESS" or time.time() - info["at"] < 120):
                    continue
                try:
                    tasks = valk_json("run", "tasks", r["id"], timeout=60).get("tasks", [])
                    _task_map[r["id"]] = {"at": time.time(), "tasks": sorted({t.get("task_id") for t in tasks if t.get("task_id")})}
                except (ValkError, json.JSONDecodeError):
                    _task_map[r["id"]] = {"at": time.time(), "tasks": []}
        except Exception as exc:  # keep the loop alive; the UI shows list errors itself
            sys.stderr.write(f"autosync: {exc}\n")
        time.sleep(60)


# ---------------------------------------------------------------- HTTP


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(STATIC), **kw)

    def log_message(self, fmt, *args):
        if "/api/" in (args[0] if args else ""):
            sys.stderr.write("%s %s\n" % (self.log_date_time_string(), fmt % args))

    def send_json(self, obj, status=HTTPStatus.OK):
        body = json.dumps(obj, default=str).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        url = urlparse(self.path)
        if url.path == "/api/sync":
            return self.send_json(start_sync())
        self.send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)

    def do_GET(self):
        url = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        path = url.path
        if not path.startswith("/api/"):
            if path != "/" and not (STATIC / path.lstrip("/")).is_file():
                self.path = "/"
            return super().do_GET()
        try:
            if path == "/api/runs":
                data = list_runs(force=q.get("force") == "1")
                return self.send_json({"runs": data["runs"], "fetched_at": data["at"], "error": data["error"]})
            if path == "/api/tasks":
                return self.send_json({"tasks": load_definitions(), "results": check_results()})
            if path == "/api/sync":
                return self.send_json(dict(_sync))
            if path == "/api/summary":
                return self.send_json(run_summary())
            m = re.fullmatch(r"/api/runs/([0-9a-f-]{8,36})", path)
            if m:
                return self.send_json(run_detail(m.group(1), force=q.get("refresh") == "1"))
            m = re.fullmatch(r"/api/runs/([0-9a-f-]{36})/trace", path)
            if m:
                d = stage_path(m.group(1), q["task"], q["stage"])
                return self.send_json({"events": parse_trace(d / "agent_output" / "logs" / "trajectory.jsonl")})
            m = re.fullmatch(r"/api/runs/([0-9a-f-]{36})/file", path)
            if m:
                d = stage_path(m.group(1), q["task"], q["stage"])
                f = (d / q["path"]).resolve()
                if d not in f.parents or not f.is_file():
                    return self.send_json({"error": "File not found"}, HTTPStatus.NOT_FOUND)
                return self.send_json({"path": q["path"], "text": read_text(f)})
        except ValkError as exc:
            return self.send_json({"error": str(exc)}, HTTPStatus.BAD_GATEWAY)
        except KeyError as exc:
            return self.send_json({"error": f"Missing parameter {exc}"}, HTTPStatus.BAD_REQUEST)
        except Exception as exc:  # report instead of resetting the connection
            sys.stderr.write(f"error on {path}: {exc!r}\n")
            return self.send_json({"error": f"Server error: {exc}"}, HTTPStatus.INTERNAL_SERVER_ERROR)
        self.send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=int(os.environ.get("PORT", 8765)))
    args = ap.parse_args()
    CACHE.mkdir(parents=True, exist_ok=True)
    srv = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    threading.Thread(target=autosync_loop, daemon=True).start()
    print(f"Run tracker on http://127.0.0.1:{args.port}  (cache: {CACHE.relative_to(ROOT)})")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
