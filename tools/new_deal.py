#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import secrets
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASKS = ROOT / "tasks"


def build_task_toml(deal_id: str, stages: int, judge_model: str) -> str:
    step_blocks = []
    for i in range(1, stages + 1):
        step_blocks.append(f"""[[steps]]
name = "stage_{i}"

[steps.agent]
timeout_sec = 1200.0

[steps.verifier]
timeout_sec = 600.0
network_mode = "allowlist"
allowed_hosts = ["api.openai.com"]

[steps.verifier.env]
JUDGE_API_KEY = "${{openai-api-key}}"
JUDGE_MODELS = "{judge_model}"
JUDGE_EFFORT = "medium"
JUDGE_DEFER_RUBRIC = "false"
DEAL_KILLER_CASCADE = "true"
""")
    steps_toml = "\n".join(step_blocks)
    return f"""schema_version = "1.4"
artifacts = ["/app/output", "/app/deal", "/app/sent_emails", "/app/logs"]

[task]
name = "multistep-revenue/{deal_id}"
version = "0.1.0"
description = "Multi-stage AE deal ({stages} stages): {deal_id}"
authors = [{{ name = "Multi-Step Revenue Eval" }}]
keywords = ["revenue-eval", "multi-stage", "sales-ae", "django-crm"]

[metadata]
role = "sales-ae"
local_timezone = "America/New_York"
stages = {stages}
grading = "llm-judge"

[agent]
timeout_sec = 1800.0
network_mode = "no-network"

[verifier]
timeout_sec = 600.0
network_mode = "allowlist"
allowed_hosts = ["api.openai.com"]

[environment]
network_mode = "no-network"
build_timeout_sec = 1200.0
cpus = 2
memory_mb = 4096
storage_mb = 10240
gpus = 0

[environment.healthcheck]
command = "curl -sf http://localhost:8000/en/123/789-login/ >/dev/null"
interval_sec = 2.0
timeout_sec = 5.0
start_period_sec = 20.0
start_interval_sec = 2.0
retries = 10

{steps_toml}"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Scaffold a new multi-stage Harbor deal task.")
    parser.add_argument("deal_id", help="Folder name / deal id (e.g. deal-2-outbound-discovery)")
    parser.add_argument("--stages", type=int, default=2, help="Number of stages (default: 2)")
    parser.add_argument("--judge-model", default="gpt-5.5", help="Default verifier judge model")
    parser.add_argument("--start-clock", default="@2027-03-09 16:00:00", help="Initial libfaketime timestamp")
    args = parser.parse_args()

    task_dir = TASKS / args.deal_id
    if task_dir.exists():
        print(f"Task already exists: {task_dir}", file=sys.stderr)
        return 1

    env_dir = task_dir / "environment"
    (env_dir / "events").mkdir(parents=True, exist_ok=True)
    (env_dir / "evidence" / "stage_1").mkdir(parents=True, exist_ok=True)

    (task_dir / "task.toml").write_text(build_task_toml(args.deal_id, args.stages, args.judge_model))
    (env_dir / "state_key.txt").write_text(secrets.token_hex(32) + "\n")
    (env_dir / "clock.txt").write_text(args.start_clock + "\n")
    (env_dir / "events" / "manifest.json").write_text(json.dumps({"events": []}, indent=2) + "\n")
    (env_dir / "synthetic_world.json").write_text(
        json.dumps({"world_id": args.deal_id, "stages": [], "accounts": [], "contacts": [], "deals": []}, indent=2) + "\n"
    )
    (env_dir / "evidence" / "stage_1" / "README.txt").write_text("Place Stage 1 evidence files here.\n")

    weight = round(1.0 / args.stages, 4)
    for i in range(1, args.stages + 1):
        stage_name = f"stage_{i}"
        step_dir = task_dir / "steps" / stage_name
        (step_dir / "tests").mkdir(parents=True, exist_ok=True)
        (step_dir / "solution").mkdir(parents=True, exist_ok=True)
        if i > 1:
            (step_dir / "workdir" / "evidence" / stage_name).mkdir(parents=True, exist_ok=True)
            (step_dir / "workdir" / "evidence" / stage_name / "README.txt").write_text(
                f"Place Stage {i} incoming evidence files here.\n"
            )

        (step_dir / "instruction.md").write_text(
            f"# Stage {i}: {args.deal_id}\n\n"
            f"Read `/app/WORKSPACE.md`, `/app/CRM_ACCESS.md`, and `/app/evidence/{stage_name}/`.\n\n"
            f"Write your Stage {i} deliverables under `/app/output/{stage_name}/`, update `/app/deal/deal_plan.md`, "
            f"and keep the CRM accurate via `crm-cli`.\n"
        )
        stage_cfg = {
            "stage": stage_name,
            "prev_stage": f"stage_{i - 1}" if i > 1 else None,
            "next_stage": f"stage_{i + 1}" if i < args.stages else None,
            "next_clock": None,
            "sent_email_audiences": ["customer", "partner", "vendor"],
            "include_deal_plan": True,
            "deal_killer_cascade": True,
        }
        (step_dir / "tests" / "stage_config.json").write_text(json.dumps(stage_cfg, indent=2) + "\n")
        (step_dir / "tests" / "rubric.json").write_text(
            json.dumps({"schema_version": "1.1.0", "reference_facts": {}, "criteria": []}, indent=2) + "\n"
        )
        (step_dir / "tests" / "deterministic_checks.json").write_text(
            json.dumps({"checks": [], "reference_audiences": {}}, indent=2) + "\n"
        )
        (step_dir / "tests" / "deal_killers.json").write_text(
            json.dumps({"deterministic": [], "semantic": []}, indent=2) + "\n"
        )
        solve_path = step_dir / "solution" / "solve.sh"
        solve_path.write_text(f"#!/bin/bash\nset -euo pipefail\nmkdir -p /app/output/{stage_name} /app/deal\n")
        os.chmod(solve_path, 0o755)

    sys.path.insert(0, str(ROOT / "tools"))
    import sync_shared
    sync_shared.sync_task(task_dir)
    print(f"Created {task_dir.relative_to(ROOT)} ({args.stages} stages)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
