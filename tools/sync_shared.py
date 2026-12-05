#!/usr/bin/env python3
from __future__ import annotations

import base64
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARED = ROOT / "shared"
TASKS = ROOT / "tasks"

ENV_SHARED_FILES = [
    "revenuebench_settings.py",
    "seed_crm.py",
    "crm_cli.py",
    "rb_events.py",
    "rb_state.py",
    "ask_cli.py",
    "billing_cli.py",
    "handoff_cli.py",
    "esign_cli.py",
    "stage_seed.py",
    "inbox_hook.sh",
    "rb_sitecustomize.py",
    "entrypoint.sh",
    "CRM_ACCESS.md",
    "WORKSPACE.md",
]


def _build_state_manifest(env_dir: Path) -> dict:
    key = (env_dir / "state_key.txt").read_text().strip()
    events_dir = env_dir / "events"
    manifest_path = events_dir / "manifest.json"
    packed_events = []
    if manifest_path.is_file():
        manifest = json.loads(manifest_path.read_text())
        for event in manifest.get("events", []):
            body = {
                **{k: v for k, v in event.items() if k != "file"},
                **({"deliver_on": manifest["deliver_on"]} if manifest.get("deliver_on") else {}),
                "content_b64": base64.b64encode((events_dir / event["file"]).read_bytes()).decode(),
            }
            packed_events.append({
                "id": event["id"],
                "stage": event.get("stage", "stage_1"),
                "packed": base64.b64encode(json.dumps(body).encode()).decode(),
            })
    return {"key": key, "events": packed_events, "people": []}


def sync_task(task_dir: Path) -> None:
    env_dir = task_dir / "environment"
    env_dir.mkdir(parents=True, exist_ok=True)
    for name in ENV_SHARED_FILES:
        dst = env_dir / name
        shutil.copy2(SHARED / name, dst)
        if name in ("crm_cli.py", "rb_events.py", "rb_state.py", "ask_cli.py", "billing_cli.py", "handoff_cli.py", "esign_cli.py", "stage_seed.py", "entrypoint.sh"):
            os.chmod(dst, 0o755)
    shutil.copy2(SHARED / "Dockerfile.template", env_dir / "Dockerfile")
    if not (env_dir / "people_roster.json").is_file():
        (env_dir / "people_roster.json").write_text(json.dumps({"people": []}, indent=2) + "\n")
    if not (env_dir / "billing.json").is_file():
        (env_dir / "billing.json").write_text(json.dumps({"mode": "pay_immediately", "handoff_recipients": {}}, indent=2) + "\n")

    world_src = env_dir / "synthetic_world.json"
    state_manifest = _build_state_manifest(env_dir) if (env_dir / "state_key.txt").is_file() else None

    steps_dir = task_dir / "steps"
    if not steps_dir.is_dir():
        return
    for step_dir in sorted(p for p in steps_dir.iterdir() if p.is_dir()):
        tests_dir = step_dir / "tests"
        tests_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(SHARED / "llm_grader.py", tests_dir / "llm_grader.py")
        os.chmod(tests_dir / "llm_grader.py", 0o755)
        shutil.copy2(SHARED / "test.sh", tests_dir / "test.sh")
        os.chmod(tests_dir / "test.sh", 0o755)
        if world_src.is_file():
            shutil.copy2(world_src, tests_dir / "world_fixture.json")
        if state_manifest is not None:
            (tests_dir / "state_manifest.json").write_text(json.dumps(state_manifest, indent=2) + "\n")
        inst = step_dir / "instruction.md"
        if inst.is_file():
            shutil.copy2(inst, tests_dir / "instruction.md")


def main() -> int:
    if len(sys.argv) > 1:
        targets = []
        for arg in sys.argv[1:]:
            if arg.startswith("-"):
                print(f"Unknown option: {arg} (usage: sync_shared.py [task_dir ...])", file=sys.stderr)
                return 2
            p = Path(arg).resolve()
            if not (p / "task.toml").is_file():
                print(f"Not a task folder (missing task.toml): {arg}", file=sys.stderr)
                return 2
            targets.append(p)
    else:
        targets = sorted(p for p in TASKS.iterdir() if p.is_dir() and (p / "task.toml").is_file())
    for task_dir in targets:
        sync_task(task_dir)
        print(f"synced {task_dir.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
