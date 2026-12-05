#!/usr/bin/env python3
"""Export a static AEBench snapshot that any static host (Vercel) can serve.

    python3 dashboard/export.py                 # writes run-output/aebench/
    cd run-output/aebench && vercel deploy      # protected preview URL

The live dashboard asks the logged-in `valk` CLI for runs and reads the local cache; a static host can do
neither. This script calls the same functions server.py serves its /api/* routes from and writes every
answer to a JSON file under data/. The front end sees window.AEBENCH_STATIC and reads those files instead,
so the site behaves like localhost, frozen at export time. The sample deal and Tasks 1-2 are left out, as in the UI.

The output lives under run-output/ (gitignored) because it holds full traces and check definitions.
A .vercel/ link folder inside it survives re-exports.
"""

import argparse
import hashlib
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import server as S  # noqa: E402

SAFE = re.compile(r"^[A-Za-z0-9._-]+$")
# raw agent logs are ~80% of the bytes and the Trace tab already shows them parsed: keep them out of the snapshot
RAW_LOGS = {"trajectory.jsonl", "raw_output.txt"}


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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=S.ROOT / "run-output" / "aebench")
    ap.add_argument("--no-files", action="store_true", help="skip per-run traces and files (much smaller)")
    args = ap.parse_args()
    out: Path = args.out.resolve()

    # fresh output, but keep the Vercel project link
    if out.exists():
        for p in out.iterdir():
            if p.name != ".vercel":
                shutil.rmtree(p) if p.is_dir() else p.unlink()
    out.mkdir(parents=True, exist_ok=True)
    data = out / "data"
    at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    total = 0

    # static assets, with the snapshot flag injected ahead of app.js
    for name in ("app.css", "app.js"):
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

    skipped = []
    for i, r in enumerate(runs_list, 1):
        rid = r["id"]
        print(f"[{i}/{len(runs_list)}] run {r.get('short', rid[:8])}", flush=True)
        try:
            detail = S.run_detail(rid)
        except Exception as exc:  # not downloadable (errored before output, etc.): the UI shows its error
            skipped.append(f"{rid[:8]}: {exc}")
            continue
        detail["tasks"] = [t for t in detail["tasks"] if not is_hidden(t.get("id"))]
        for t in detail["tasks"]:
            for st in t["stages"]:
                st["artifacts"] = [a for a in st.get("artifacts", []) if keep_artifact(a["path"])]
        total += write(data / "runs" / f"{rid}.json", detail)
        if args.no_files:
            continue
        for t in detail["tasks"]:
            for st in t["stages"]:
                tid, sname = t["id"], st["name"]
                assert SAFE.match(tid) and SAFE.match(sname), (tid, sname)
                d = S.stage_path(rid, tid, sname)
                events = S.parse_trace(d / "agent_output" / "logs" / "trajectory.jsonl")
                total += write(data / "trace" / rid / tid / f"{sname}.json", {"events": events})
                for a in st.get("artifacts", []):
                    f = (d / a["path"]).resolve()
                    if d in f.parents and f.is_file():
                        total += write(data / "file" / rid / tid / sname / f"{fnv1a(a['path'])}.json",
                                       {"path": a["path"], "text": S.read_text(f)})

    files = sum(1 for p in out.rglob("*") if p.is_file() and ".vercel" not in p.parts)
    print(f"\nWrote {out.relative_to(S.ROOT)}: {files} files, {total / 1e6:.1f} MB of data, snapshot {at}")
    if skipped:
        print("Run details not exported (shown as errors on their pages):\n  " + "\n  ".join(skipped))


if __name__ == "__main__":
    main()
