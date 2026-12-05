#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARED = ROOT / "shared"
TASKS = ROOT / "tasks"

sys.path.insert(0, str(ROOT / "tools"))
import sync_shared  # noqa: E402


def validate_task(task_dir: Path) -> list[str]:
    problems: list[str] = []
    config_path = task_dir / "task.toml"
    if not config_path.is_file():
        return [f"{task_dir.name}: missing task.toml"]

    try:
        config = tomllib.loads(config_path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        return [f"{task_dir.name}: invalid task.toml: {exc}"]

    steps = config.get("steps")
    if not isinstance(steps, list) or not steps:
        problems.append("task.toml must declare at least one [[steps]] entry")
        step_names: list[str] = []
    else:
        step_names = [s.get("name", "") for s in steps if isinstance(s, dict)]

    env_dir = task_dir / "environment"
    for required in ("Dockerfile", "synthetic_world.json", "state_key.txt", "clock.txt"):
        if not (env_dir / required).is_file():
            problems.append(f"environment/{required} is missing")

    if (env_dir / "Dockerfile").is_file() and (env_dir / "Dockerfile").read_bytes() != (SHARED / "Dockerfile.template").read_bytes():
        problems.append("environment/Dockerfile differs from shared/Dockerfile.template (run tools/sync_shared.py)")
    for name in sync_shared.ENV_SHARED_FILES:
        dst = env_dir / name
        if not dst.is_file() or dst.read_bytes() != (SHARED / name).read_bytes():
            problems.append(f"environment/{name} is out of sync with shared/{name} (run tools/sync_shared.py)")

    state_key = (env_dir / "state_key.txt").read_text().strip() if (env_dir / "state_key.txt").is_file() else ""
    if len(state_key) < 16:
        problems.append("environment/state_key.txt must be at least 16 chars")

    for json_file in (
        env_dir / "synthetic_world.json",
        env_dir / "events" / "manifest.json",
        env_dir / "people_roster.json",
        env_dir / "billing.json",
    ):
        if json_file.is_file():
            try:
                parsed = json.loads(json_file.read_text())
                if json_file.name == "manifest.json":
                    for ev in parsed.get("events", []):
                        st = ev.get("stage", "stage_1")
                        if step_names and st not in step_names:
                            problems.append(f"events/manifest.json event {ev.get('id')} targets unknown stage {st!r}")
                if json_file.name == "people_roster.json":
                    for person in parsed.get("people", []):
                        st = person.get("stage")
                        if st and step_names and st not in step_names:
                            problems.append(f"people_roster.json person {person.get('id')} targets unknown stage {st!r}")
            except json.JSONDecodeError as exc:
                problems.append(f"{json_file.relative_to(task_dir)}: invalid JSON: {exc}")

    for idx, name in enumerate(step_names):
        step_dir = task_dir / "steps" / name
        if not (step_dir / "instruction.md").is_file():
            problems.append(f"steps/{name}/instruction.md is missing")
        tests_dir = step_dir / "tests"
        for req in ("test.sh", "llm_grader.py", "stage_config.json", "rubric.json", "deterministic_checks.json", "world_fixture.json", "state_manifest.json"):
            if not (tests_dir / req).is_file():
                problems.append(f"steps/{name}/tests/{req} is missing")
        if (tests_dir / "llm_grader.py").is_file() and (tests_dir / "llm_grader.py").read_bytes() != (SHARED / "llm_grader.py").read_bytes():
            problems.append(f"steps/{name}/tests/llm_grader.py is out of sync (run tools/sync_shared.py)")
        if (tests_dir / "test.sh").is_file() and (tests_dir / "test.sh").read_bytes() != (SHARED / "test.sh").read_bytes():
            problems.append(f"steps/{name}/tests/test.sh is out of sync (run tools/sync_shared.py)")
        expected_prev = step_names[idx - 1] if idx > 0 else None
        expected_next = step_names[idx + 1] if idx + 1 < len(step_names) else None
        det_count, rub_count = 0, 0
        for jf in ("stage_config.json", "rubric.json", "deterministic_checks.json", "deal_killers.json", "state_manifest.json", "next_stage_crm_seed.json"):
            p = tests_dir / jf
            if p.is_file():
                try:
                    data = json.loads(p.read_text())
                    if jf == "state_manifest.json" and state_key and data.get("key") != state_key:
                        problems.append(f"steps/{name}/tests/state_manifest.json key mismatches environment/state_key.txt")
                    if jf == "stage_config.json":
                        if data.get("stage") != name:
                            problems.append(f"steps/{name}/tests/stage_config.json stage={data.get('stage')!r} != {name!r}")
                        if data.get("prev_stage") != expected_prev:
                            problems.append(f"steps/{name}/tests/stage_config.json prev_stage={data.get('prev_stage')!r} != {expected_prev!r}")
                        if data.get("next_stage") != expected_next:
                            problems.append(f"steps/{name}/tests/stage_config.json next_stage={data.get('next_stage')!r} != {expected_next!r}")
                    if jf == "deterministic_checks.json":
                        checks = data.get("checks", [])
                        det_count = len(checks)
                        seen_ids: set[str] = set()
                        for chk in checks:
                            cid = chk.get("id", "")
                            if not cid or not chk.get("type") or not str(chk.get("description", "")).strip():
                                problems.append(f"steps/{name}/tests/deterministic_checks.json: check missing id/type/description: {chk}")
                            if cid in seen_ids:
                                problems.append(f"steps/{name}/tests/deterministic_checks.json: duplicate check id {cid!r}")
                            seen_ids.add(cid)
                    if jf == "rubric.json":
                        criteria = data.get("criteria", [])
                        rub_count = len(criteria)
                        seen_rids: set[str] = set()
                        for crit in criteria:
                            cid = crit.get("id", "")
                            if not cid or not str(crit.get("criterion", "")).strip() or not str(crit.get("fail_if", "")).strip():
                                problems.append(f"steps/{name}/tests/rubric.json: criterion {cid!r} must have non-empty id, criterion, and fail_if")
                            if cid in seen_rids:
                                problems.append(f"steps/{name}/tests/rubric.json: duplicate criterion id {cid!r}")
                            seen_rids.add(cid)
                    if jf == "deal_killers.json":
                        for sk in data.get("semantic", []):
                            sid = sk.get("id", "")
                            if not sid or not str(sk.get("description", "")).strip() or not str(sk.get("kill_if", "")).strip():
                                problems.append(f"steps/{name}/tests/deal_killers.json: semantic killer {sid!r} must have id, description, and kill_if")
                except json.JSONDecodeError as exc:
                    problems.append(f"steps/{name}/tests/{jf}: invalid JSON: {exc}")
        if det_count == 0 and rub_count == 0:
            problems.append(f"steps/{name}: has 0 deterministic checks and 0 rubric criteria")

    for p in task_dir.rglob("*"):
        if p.is_symlink():
            problems.append(f"{p.relative_to(task_dir)} is a symlink (rejected by Valkyrie archive)")

    return problems


def main() -> int:
    targets = [Path(arg).resolve() for arg in sys.argv[1:]] if len(sys.argv) > 1 else sorted(
        p for p in TASKS.iterdir() if p.is_dir() and (p / "task.toml").is_file()
    )
    if not targets:
        print("No tasks found under tasks/", file=sys.stderr)
        return 1
    any_error = False
    for task_dir in targets:
        problems = validate_task(task_dir)
        if problems:
            any_error = True
            print(f"FAIL {task_dir.name}:")
            for prob in problems:
                print(f"  - {prob}")
        else:
            print(f"OK   {task_dir.name}")
    return 1 if any_error else 0


if __name__ == "__main__":
    raise SystemExit(main())
