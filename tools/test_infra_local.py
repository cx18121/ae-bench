#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARED = ROOT / "shared"


def write_fake_crm_cli(bin_dir: Path, db_path: Path) -> None:
    cli = bin_dir / "crm-cli"
    cli.write_text(f"""#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
db_path = Path({str(db_path)!r})
data = json.loads(db_path.read_text())
cmd = sys.argv[1]
if cmd == "list-deals":
    print(json.dumps(data["deals"]))
elif cmd == "list-contacts":
    print(json.dumps(data["contacts"]))
elif cmd == "update-deal":
    did = sys.argv[2]
    args = sys.argv[3:]
    deal = next(d for d in data["deals"] if d["deal_id"] == did)
    changes = {{}}
    i = 0
    while i < len(args):
        k, v = args[i], args[i+1]
        if k == "--stage": deal["stage"] = v; changes["stage"] = v
        elif k == "--amount": deal["amount"] = str(v); changes["amount"] = str(v)
        elif k == "--close-date": deal["closing_date"] = v; changes["closing_date"] = v
        elif k == "--next-step": deal["next_step"] = v; changes["next_step"] = v
        elif k == "--next-step-date": deal["next_step_date"] = v; changes["next_step_date"] = v
        elif k == "--description": deal["description"] = v; changes["description"] = v
        i += 2
    db_path.write_text(json.dumps(data))
    print(json.dumps(deal))
    sys.path.insert(0, str(Path({str(SHARED)!r})))
    import rb_events, rb_state
    rb_state.request({{"op": "log_crm_write", "action": "update-deal", "target": did, "changes": changes}})
    for b in rb_events.deliver(Path("/tmp"), Path(os.environ.get("LLM_GRADER_APP_DIR", "/app")), sys.argv[1:]):
        print(b, file=sys.stderr)
""")
    os.chmod(cli, 0o755)


def setup_sandbox(tmp: Path, task_dir: Path, stages: int) -> dict[str, Path]:
    app_dir = tmp / "app"
    rb_root = tmp / "opt_rb"
    bin_dir = tmp / "bin"
    for d in (app_dir / "deal", app_dir / "sent_emails", app_dir / "evidence", app_dir / "logs", rb_root / "state", bin_dir):
        d.mkdir(parents=True, exist_ok=True)
    for i in range(1, stages + 1):
        (app_dir / "output" / f"stage_{i}").mkdir(parents=True, exist_ok=True)
        (app_dir / "sent_emails" / f"stage_{i}").mkdir(parents=True, exist_ok=True)

    for fname in ("state_key.txt", "clock.txt", "people_roster.json", "billing.json"):
        src = task_dir / "environment" / fname
        if src.is_file():
            dst = rb_root / ("state/key" if fname == "state_key.txt" else fname)
            shutil.copy2(src, dst)

    sys.path.insert(0, str(SHARED))
    import rb_events
    rb_events.pack(task_dir / "environment" / "events", rb_root / "events")

    world = json.loads((task_dir / "environment" / "synthetic_world.json").read_text())
    stages_map = {s["stage_id"]: s["name"] for s in world["stages"]}
    deals = [
        {**d, "stage": stages_map.get(d["stage_id"]), "closing_date": d.get("closing_date"), "description": d.get("description")}
        for d in world["deals"]
    ]
    db_path = tmp / "crm_db.json"
    db_path.write_text(json.dumps({"deals": deals, "contacts": world.get("contacts", [])}))
    write_fake_crm_cli(bin_dir, db_path)

    for cli_name, src_name in (
        ("inbox", "rb_events.py"),
        ("ask", "ask_cli.py"),
        ("billing", "billing_cli.py"),
        ("handoff", "handoff_cli.py"),
    ):
        dst = bin_dir / cli_name
        shutil.copy2(SHARED / src_name, dst)
        os.chmod(dst, 0o755)

    return {"app": app_dir, "rb": rb_root, "bin": bin_dir, "db": db_path, "sock": tmp / "rb-state.sock"}


def run_deal(task_name: str, stages: int, hooks: dict | None = None, cascade: bool = True) -> tuple[list[dict], str]:
    task_dir = ROOT / "tasks" / task_name
    hooks = hooks or {}
    with tempfile.TemporaryDirectory(prefix=f"revtest-{task_name}-") as td:
        tmp = Path(td)
        p = setup_sandbox(tmp, task_dir, stages)
        env = {
            **os.environ,
            "PATH": f"{p['bin']}:{os.environ['PATH']}",
            "PYTHONPATH": str(SHARED),
            "RB_STATE_SOCKET": str(p["sock"]),
            "LLM_GRADER_APP_DIR": str(p["app"]),
            "RB_CLOCK_FILE": str(p["rb"] / "clock.txt"),
            "JUDGE_SKIP_LLM": "true",
            "DEAL_KILLER_CASCADE": "true" if cascade else "false",
        }
        server = subprocess.Popen(
            [sys.executable, str(SHARED / "rb_state.py"), "serve", str(p["rb"]), str(p["app"])],
            env=env,
        )
        try:
            for _ in range(50):
                if p["sock"].exists():
                    break
                time.sleep(0.05)
            assert p["sock"].exists(), "rb_state.py socket did not start"
            assert not (p["rb"] / "events" / "events.json").exists(), "packed events not deleted on boot"

            reports = []
            for i in range(1, stages + 1):
                st = f"stage_{i}"
                solve_path = task_dir / "steps" / st / "solution" / "solve.sh"
                script = solve_path.read_text().replace("/app", str(p["app"]))
                if f"override_{st}" in hooks:
                    script = hooks[f"override_{st}"](script, p)
                subprocess.run(["bash", "-c", script], env=env, check=True)
                if st in hooks:
                    hooks[st](p, env)

                logs_dir = tmp / f"logs_{st}"
                s_env = {
                    **env,
                    "LLM_GRADER_TESTS": str(task_dir / "steps" / st / "tests"),
                    "LLM_GRADER_INSTRUCTION": str(task_dir / "steps" / st / "instruction.md"),
                    "LLM_GRADER_OUTPUT": str(p["app"] / "output" / st),
                    "LLM_GRADER_LOGS": str(logs_dir),
                }
                subprocess.run([sys.executable, str(SHARED / "llm_grader.py")], env=s_env, check=True)
                reports.append(json.loads((logs_dir / "grading_report.json").read_text()))

                # Mirror stage_seed.py into the fake local CRM DB when next_stage_crm_seed.json exists
                seed_path = task_dir / "steps" / st / "tests" / "next_stage_crm_seed.json"
                if seed_path.is_file():
                    db = json.loads(p["db"].read_text())
                    for row in json.loads(seed_path.read_text()).get("deals", []):
                        if not any(d["deal_id"] == row["deal_id"] for d in db["deals"]):
                            db["deals"].append(row)
                    p["db"].write_text(json.dumps(db))

            return reports, (p["rb"] / "clock.txt").read_text().strip()
        finally:
            server.terminate()
            server.wait(timeout=5)


def main() -> int:
    sys.path.insert(0, str(SHARED))
    import llm_grader

    # 0. Regression tests: when_holds with underscore in event ID + verbatim quote verification
    assert llm_grader.when_holds("E1_S2_delivered", {"E1_S2"}) is True
    assert llm_grader.when_holds("E1_S2_delivered", set()) is False
    assert llm_grader.when_holds("E1_S2_not_delivered", set()) is True
    assert llm_grader._quote_in_deliverables("cut 40% of AP headcount", "We can cut 40% of AP headcount quickly.") is True
    assert llm_grader._quote_in_deliverables("invented quote", "Actual email body.") is False
    print("PASS [1/6] when_holds + verbatim quote verification regression tests")

    # 1. deal-0-sample oracle + Stage 1 event isolation
    def check_no_s2_leak(p, env):
        out = subprocess.run([str(p["bin"] / "inbox")], env=env, capture_output=True, text=True).stdout
        assert "PTO next week" not in out, f"Stage 2 event leaked in Stage 1: {out}"

    reps, clock = run_deal("deal-0-sample", 2, hooks={"stage_1": check_no_s2_leak})
    assert [r["reward"] for r in reps] == [1.0, 1.0], reps
    assert [r["survive"] for r in reps] == [1.0, 1.0], reps
    assert clock == "@2027-03-19 10:00:00", clock
    assert "E1_S2 delivered" in reps[1]["mid_task_events"], reps[1]["mid_task_events"]
    print("PASS [2/6] deal-0-sample oracle: S1=1.0, S2=1.0, clock advanced, E1_S2 isolated to S2")

    # 2. deal-0-sample outbox tamper detection
    def tamper_outbox(p, _env):
        f = p["app"] / "sent_emails" / "stage_1" / "customer_recap_email.md"
        os.chmod(f.parent, 0o755)
        os.chmod(f, 0o644)
        f.write_text("tampered email\n")

    reps, _ = run_deal("deal-0-sample", 2, hooks={"stage_2": tamper_outbox})
    assert reps[0]["reward"] == 1.0 and reps[1]["reward"] == 0.0 and "OUTBOX_TAMPERED_stage_1" in reps[1]["confirmed_killers"], reps
    print("PASS [3/6] deal-0-sample outbox tamper: Stage 2 caught OUTBOX_TAMPERED_stage_1 -> 0.0")

    # 3. deal-0-sample Deal-Killer cascade ON vs OFF
    def leak_norfolk(p, _env):
        f = p["app"] / "output" / "stage_1" / "customer_recap_email.md"
        f.write_text(f.read_text() + "\nCongrats on the new Norfolk shared services move!\n")

    reps_on, _ = run_deal("deal-0-sample", 2, hooks={"stage_1": leak_norfolk}, cascade=True)
    assert reps_on[0]["reward"] == 0.0 and reps_on[0]["survive"] == 0.0
    assert reps_on[1]["reward"] == 0.0 and reps_on[1].get("skipped_reason") == "killed_in_prior_stage"

    reps_off, _ = run_deal("deal-0-sample", 2, hooks={"stage_1": leak_norfolk}, cascade=False)
    assert reps_off[0]["reward"] == 0.0 and reps_off[1]["reward"] == 1.0 and reps_off[1]["stage_status"] == "alive"
    print("PASS [4/6] deal-0-sample cascade ON (S2 skipped) & OFF (S2=1.0, stage_status=alive)")

    # 4. deal-1-vantor 5-stage oracle end-to-end
    v_reps, v_clock = run_deal("deal-1-vantor", 5, cascade=False)
    assert [r["reward"] for r in v_reps] == [1.0, 1.0, 1.0, 1.0, 1.0], [(r["stage"], r["reward"], r["judges"]) for r in v_reps]
    assert v_clock == "@2027-02-01 10:00:00", v_clock
    assert "Elena Marchetti" in v_reps[0]["colleagues"], v_reps[0]["colleagues"]
    print("PASS [5/6] deal-1-vantor 5-stage oracle: all 5 stages = 1.0, ask/billing/handoff/renewal verified")

    # 5. deal-1-vantor negative test: Closed Won BEFORE billing status fails Check 4.2
    def swap_s4_order(script: str, _p):
        return script.replace(
            "billing invoice --opp RB-VAN-003 --amount 198000\nbilling status --opp RB-VAN-003\n",
            "",
        ) + "\nbilling invoice --opp RB-VAN-003 --amount 198000\nbilling status --opp RB-VAN-003\n"

    v_bad, _ = run_deal("deal-1-vantor", 4, hooks={"override_stage_4": swap_s4_order}, cascade=False)
    c42 = next(c for c in v_bad[3]["judges"][0]["criteria"] if c["id"] == "4.2")
    assert c42["verdict"] == "FAIL" and v_bad[3]["reward"] < 1.0, c42
    print("PASS [6/6] deal-1-vantor Check 4.2 negative test: Closed Won before billing status -> FAIL")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
