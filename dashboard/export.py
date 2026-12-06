#!/usr/bin/env python3
"""Export a static AE-bench snapshot that any static host (Vercel) can serve.

    python3 dashboard/export.py                 # writes run-output/aebench/
    cd run-output/aebench && vercel deploy      # protected preview URL

The live dashboard asks the logged-in `valk` CLI for runs and reads the local cache; a static host can do
neither. This script calls the same functions server.py serves its /api/* routes from and writes every
answer to a JSON file under data/. The front end sees window.AEBENCH_STATIC and reads those files instead,
so the site behaves like localhost, frozen at export time. The sample deal and Tasks 1-2 are left out, as in the UI.

Finished runs never change, so each export reuses the previous export of them (run-output/.aebench-export.json
records which); live and new runs are read again. Pass --full to re-export everything.

The output lives under run-output/ (gitignored) because it holds full traces and check definitions.
A .vercel/ link folder inside it survives re-exports.
"""

import argparse
import hashlib
import json
import re
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import server as S  # noqa: E402

SAFE = re.compile(r"^[A-Za-z0-9._-]+$")
# raw agent logs are ~80% of the bytes and the Trace tab already shows them parsed: keep them out of the snapshot
RAW_LOGS = {"trajectory.jsonl", "raw_output.txt"}
# Bump when the shape of what a run exports changes, so finished runs are exported again instead of reused.
EXPORT_FORMAT = "1"
# runs read at once: each read is mostly a wait on one `valk run tasks` call
WORKERS = 8


def keep_artifact(path: str) -> bool:
    return not (path.startswith("agent_output/") and path.rsplit("/", 1)[-1] in RAW_LOGS)


def fnv1a(text: str) -> str:
    """32-bit FNV-1a of the UTF-8 bytes, hex; app.js computes the same name for a file's snapshot."""
    h = 0x811C9DC5
    for b in text.encode("utf-8"):
        h ^= b
        h = (h * 0x01000193) & 0xFFFFFFFF
    return f"{h:08x}"


def is_hidden(task_id: str | None) -> bool:
    """The sample deal and Tasks 1-2 are left out, as in the UI."""
    return bool(task_id) and re.match(r"deal-[0-2]-", task_id) is not None


def write(path: Path, obj) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    body = json.dumps(obj, default=str, separators=(",", ":")).encode()
    path.write_bytes(body)
    return len(body)


def fingerprint() -> str:
    """Changes when EXPORT_FORMAT, the server code or any task definition changes: then every run is
    exported again instead of reused."""
    h = hashlib.sha256(EXPORT_FORMAT.encode())
    for f in (HERE / "server.py", HERE / "task_overviews.json"):
        h.update(f.read_bytes() if f.exists() else b"")
    for f in sorted(S.TASKS_DIR.glob("*/steps/*/tests/*.json")):
        h.update(f"{f}:{f.stat().st_mtime_ns}".encode())
    return h.hexdigest()


def finished_marker(rid: str, status: str | None) -> float | None:
    """mtime of a finished run's download marker; None while the run can still change."""
    marker = S.CACHE / rid / ".complete"
    if status not in S.TERMINAL or not marker.exists():
        return None
    try:
        info = json.loads(marker.read_text() or "{}")
    except json.JSONDecodeError:
        return None
    return marker.stat().st_mtime if info.get("status") in S.TERMINAL else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=S.ROOT / "run-output" / "aebench")
    ap.add_argument("--no-files", action="store_true", help="skip per-run traces and files (much smaller)")
    ap.add_argument("--full", action="store_true", help="export every run again instead of reusing finished ones")
    args = ap.parse_args()
    out: Path = args.out.resolve()
    data = out / "data"

    # server.run_detail re-reads every task definition for each run; read them once for the whole export
    defs_once = S.load_definitions()
    S.load_definitions = lambda: defs_once

    # Finished runs never change, so the last export of each is reused (that is most of the time saved);
    # the manifest sits outside the deploy folder. Live runs, new runs and code or task changes export again.
    manifest_path = out.parent / ".aebench-export.json"
    fp = fingerprint() + (":nofiles" if args.no_files else "")
    try:
        manifest = json.loads(manifest_path.read_text())
    except (OSError, json.JSONDecodeError):
        manifest = {}
    reuse = {} if args.full or manifest.get("fingerprint") != fp else manifest.get("runs", {})

    # fresh output, but keep the Vercel project link and the per-run folders that may be reused
    if out.exists():
        for p in out.iterdir():
            if p.name not in (".vercel", "data"):
                shutil.rmtree(p) if p.is_dir() else p.unlink()
        if data.exists():
            for p in data.iterdir():
                if not (reuse and p.name in ("runs", "trace", "file")):
                    shutil.rmtree(p) if p.is_dir() else p.unlink()
    out.mkdir(parents=True, exist_ok=True)
    at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    total = 0

    # static assets, with the snapshot flag injected ahead of app.js
    for name in ("app.css", "app.js", "favicon.svg", "favicon-32.png", "apple-touch-icon.png"):
        shutil.copy2(S.STATIC / name, out / name)
    html = (S.STATIC / "index.html").read_text()
    flag = f'<script>window.AEBENCH_STATIC = {json.dumps({"at": at})};</script>\n  '
    assert '<script src="/app.js">' in html
    html = html.replace('<script src="/app.js">', flag + '<script src="/app.js">', 1)
    (out / "index.html").write_text(html)
    (out / "vercel.json").write_text(json.dumps({
        "$schema": "https://openapi.vercel.sh/vercel.json",
        "headers": [
            {"source": "/(.*)", "headers": [{"key": "X-Robots-Tag", "value": "noindex, nofollow"}]},
            {"source": "/data/(.*)", "headers": [{"key": "Cache-Control", "value": "public, max-age=0, must-revalidate"}]},
        ],
    }, indent=2) + "\n")
    (out / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
    # `vercel link` drops a .env.local holding an OIDC token next to .vercel/: never upload it
    (out / ".vercelignore").write_text(".env*\n.gitignore\n")

    print("Listing runs…", flush=True)
    runs = S.list_runs(force=True)
    runs_list = [r for r in runs["runs"] if not (r.get("tasks") and all(is_hidden(t) for t in r["tasks"]))]
    total += write(data / "runs.json", {"runs": runs_list, "fetched_at": runs["at"], "error": runs["error"]})

    print("Summarizing saved runs…", flush=True)
    summary = S.run_summary()
    summary["rows"] = [r for r in summary.get("rows", []) if not is_hidden(r.get("task"))]
    total += write(data / "summary.json", summary)
    total += write(data / "sync.json", {"running": False, "done": 0, "total": 0, "current": None, "errors": [], "static": True})

    print("Reading task definitions…", flush=True)
    defs = {k: v for k, v in S.load_definitions().items() if not is_hidden(k)}
    results = {k: v for k, v in S.check_results().items() if not is_hidden(k)}
    total += write(data / "tasks.json", {"tasks": defs, "results": results})

    def export_run(r: dict) -> tuple[int, float | None, str | None]:
        """Read one run and write its files. Returns (bytes written, finished marker or None, skip reason)."""
        rid = r["id"]
        for sub in ("trace", "file"):
            shutil.rmtree(data / sub / rid, ignore_errors=True)
        (data / "runs" / f"{rid}.json").unlink(missing_ok=True)
        try:
            detail = S.run_detail(rid)
        except Exception as exc:  # not downloadable (errored before output, etc.): the UI shows its error
            return 0, None, f"{rid[:8]}: {exc}"
        detail["tasks"] = [t for t in detail["tasks"] if not is_hidden(t.get("id"))]
        for t in detail["tasks"]:
            for st in t["stages"]:
                st["artifacts"] = [a for a in st.get("artifacts", []) if keep_artifact(a["path"])]
        n = write(data / "runs" / f"{rid}.json", detail)
        mark = finished_marker(rid, r.get("status"))   # the download above may have just finished it
        if not args.no_files:
            for t in detail["tasks"]:
                for st in t["stages"]:
                    tid, sname = t["id"], st["name"]
                    assert SAFE.match(tid) and SAFE.match(sname), (tid, sname)
                    d = S.stage_path(rid, tid, sname)
                    events = S.parse_trace(d / "agent_output" / "logs" / "trajectory.jsonl")
                    n += write(data / "trace" / rid / tid / f"{sname}.json", {"events": events})
                    for a in st.get("artifacts", []):
                        f = (d / a["path"]).resolve()
                        if d in f.parents and f.is_file():
                            n += write(data / "file" / rid / tid / sname / f"{fnv1a(a['path'])}.json",
                                       {"path": a["path"], "text": S.read_text(f)})
        return n, mark, None

    skipped = []
    kept = {}
    todo = []
    for r in runs_list:
        mark = finished_marker(r["id"], r.get("status"))
        if mark is not None and reuse.get(r["id"]) == mark and (data / "runs" / f"{r['id']}.json").exists():
            kept[r["id"]] = mark
        else:
            todo.append(r)
    reused = len(kept)
    print(f"Reading {len(todo)} runs ({reused} finished runs reused), {WORKERS} at a time…", flush=True)
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        for i, (r, (n, mark, skip)) in enumerate(zip(todo, pool.map(export_run, todo)), 1):
            total += n
            if mark is not None:
                kept[r["id"]] = mark
            if skip:
                skipped.append(skip)
            if i % 20 == 0 or i == len(todo):
                print(f"  {i}/{len(todo)} runs read", flush=True)

    # drop runs that are no longer listed (deleted, or only hidden tasks now)
    listed = {r["id"] for r in runs_list}
    for sub in ("trace", "file"):
        for p in (data / sub).glob("*") if (data / sub).exists() else []:
            if p.name not in listed:
                shutil.rmtree(p, ignore_errors=True)
    for p in (data / "runs").glob("*.json") if (data / "runs").exists() else []:
        if p.stem not in listed:
            p.unlink()
    manifest_path.write_text(json.dumps({"fingerprint": fp, "runs": kept}))

    files = sum(1 for p in out.rglob("*") if p.is_file() and ".vercel" not in p.parts)
    print(f"\nWrote {out.relative_to(S.ROOT)}: {files} files, {total / 1e6:.1f} MB written, "
          f"{reused} finished runs reused, snapshot {at}")
    if skipped:
        print("Run details not exported (shown as errors on their pages):\n  " + "\n  ".join(skipped))


if __name__ == "__main__":
    main()
