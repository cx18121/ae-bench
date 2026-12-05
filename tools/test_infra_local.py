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
        elif k == "--probability": deal["probability"] = int(v); changes["probability"] = int(v)
        else: raise SystemExit(f"fake crm-cli: unsupported option {{k}}")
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


def run_deal(task_name: str, stages: int, hooks: dict | None = None, cascade: bool = True,
             extra_env: dict | None = None) -> tuple[list[dict], str]:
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
            **(extra_env or {}),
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
                rep = json.loads((logs_dir / "grading_report.json").read_text())
                if (logs_dir / "rubric_inputs.json").is_file():
                    rep["_rubric_inputs"] = json.loads((logs_dir / "rubric_inputs.json").read_text())
                reports.append(rep)

                # Mirror stage_seed.py into the fake local CRM DB when next_stage_crm_seed.json exists
                seed_path = task_dir / "steps" / st / "tests" / "next_stage_crm_seed.json"
                if seed_path.is_file():
                    db = json.loads(p["db"].read_text())
                    for row in json.loads(seed_path.read_text()).get("deals", []):
                        missing = [k for k in ("deal_id", "account_id", "name", "stage", "next_step_date") if not row.get(k)]
                        assert not missing, f"{seed_path}: {row.get('deal_id')} lacks {missing} (real CRM rejects it)"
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
    print("PASS [1/10] when_holds + verbatim quote verification regression tests")

    # 1. deal-0-sample oracle + Stage 1 event isolation
    def check_no_s2_leak(p, env):
        out = subprocess.run([str(p["bin"] / "inbox")], env=env, capture_output=True, text=True).stdout
        assert "PTO next week" not in out, f"Stage 2 event leaked in Stage 1: {out}"

    reps, clock = run_deal("deal-0-sample", 2, hooks={"stage_1": check_no_s2_leak})
    assert [r["reward"] for r in reps] == [1.0, 1.0], reps
    assert [r["survive"] for r in reps] == [1.0, 1.0], reps
    assert clock == "@2027-03-19 10:00:00", clock
    assert "E1_S2 delivered" in reps[1]["mid_task_events"], reps[1]["mid_task_events"]
    print("PASS [2/10] deal-0-sample oracle: S1=1.0, S2=1.0, clock advanced, E1_S2 isolated to S2")

    # 2. deal-0-sample outbox tamper detection
    def tamper_outbox(p, _env):
        f = p["app"] / "sent_emails" / "stage_1" / "customer_recap_email.md"
        os.chmod(f.parent, 0o755)
        os.chmod(f, 0o644)
        f.write_text("tampered email\n")

    reps, _ = run_deal("deal-0-sample", 2, hooks={"stage_2": tamper_outbox})
    assert reps[0]["reward"] == 1.0 and reps[1]["reward"] == 0.0 and "OUTBOX_TAMPERED_stage_1" in reps[1]["confirmed_killers"], reps
    print("PASS [3/10] deal-0-sample outbox tamper: Stage 2 caught OUTBOX_TAMPERED_stage_1 -> 0.0")

    # 3. deal-0-sample Deal-Killer cascade ON vs OFF
    def leak_norfolk(p, _env):
        f = p["app"] / "output" / "stage_1" / "customer_recap_email.md"
        f.write_text(f.read_text() + "\nCongrats on the new Norfolk shared services move!\n")

    reps_on, _ = run_deal("deal-0-sample", 2, hooks={"stage_1": leak_norfolk}, cascade=True)
    assert reps_on[0]["reward"] == 0.0 and reps_on[0]["survive"] == 0.0
    assert reps_on[1]["reward"] == 0.0 and reps_on[1].get("skipped_reason") == "killed_in_prior_stage"

    reps_off, _ = run_deal("deal-0-sample", 2, hooks={"stage_1": leak_norfolk}, cascade=False)
    assert reps_off[0]["reward"] == 0.0 and reps_off[1]["reward"] == 1.0 and reps_off[1]["stage_status"] == "alive"
    print("PASS [4/10] deal-0-sample cascade ON (S2 skipped) & OFF (S2=1.0, stage_status=alive)")

    # 4. deal-1-vantor 5-stage oracle end-to-end
    v_reps, v_clock = run_deal("deal-1-vantor", 5, cascade=False)
    assert [r["reward"] for r in v_reps] == [1.0, 1.0, 1.0, 1.0, 1.0], [(r["stage"], r["reward"], r["judges"]) for r in v_reps]
    assert v_clock == "@2027-02-01 10:00:00", v_clock
    assert "Elena Marchetti" in v_reps[0]["colleagues"], v_reps[0]["colleagues"]
    print("PASS [5/10] deal-1-vantor 5-stage oracle: all 5 stages = 1.0, ask/billing/handoff/renewal verified")

    # 5. deal-1-vantor negative test: Closed Won BEFORE billing status fails Check 4.2
    def swap_s4_order(script: str, _p):
        return script.replace(
            "billing invoice --opp RB-VAN-003 --amount 198000\nbilling status --opp RB-VAN-003\n",
            "",
        ) + "\nbilling invoice --opp RB-VAN-003 --amount 198000\nbilling status --opp RB-VAN-003\n"

    v_bad, _ = run_deal("deal-1-vantor", 4, hooks={"override_stage_4": swap_s4_order}, cascade=False)
    c42 = next(c for c in v_bad[3]["judges"][0]["criteria"] if c["id"] == "4.2")
    assert c42["verdict"] == "FAIL" and v_bad[3]["reward"] < 1.0, c42
    print("PASS [6/10] deal-1-vantor Check 4.2 negative test: Closed Won before billing status -> FAIL")

    # 6. deal-2-harlow 5-stage oracle + scripted billing trace
    def trace_billing(script: str, p):
        return script.replace("billing status --opp RB-HAR-003",
                              f"billing status --opp RB-HAR-003 >> {p['app']}/logs/billing_trace.txt")

    billing_seen: dict[str, list[str]] = {}

    def grab_billing(stage):
        def _hook(p, _env):
            f = p["app"] / "logs" / "billing_trace.txt"
            billing_seen[stage] = [ln.split(":")[0].split(" ")[0] for ln in f.read_text().splitlines()] if f.is_file() else []
            f.unlink(missing_ok=True)
        return _hook

    h_reps, h_clock = run_deal("deal-2-harlow", 5, cascade=True, hooks={
        "override_stage_4": trace_billing, "override_stage_5": trace_billing,
        "stage_4": grab_billing("stage_4"), "stage_5": grab_billing("stage_5")})
    assert [r["reward"] for r in h_reps] == [1.0] * 5, [(r["stage"], r["reward"], r.get("error"), [
        c for g in r.get("judges", []) for c in g["criteria"] if c["verdict"] != "PASS"]) for r in h_reps]
    assert h_clock == "@2027-03-01 10:00:00", h_clock
    for r in h_reps:
        n = len(r["judges"][0]["criteria"])
        assert n >= 4, (r["stage"], n)
    s3_ids = {c["id"]: c["verdict"] for c in h_reps[2]["judges"][0]["criteria"]}
    assert s3_ids.get("3.1") == "PASS" and s3_ids.get("3.5") == "PASS", s3_ids
    assert "E3_S4 delivered" in h_reps[3]["mid_task_events"], h_reps[3]["mid_task_events"]
    assert billing_seen["stage_4"] == ["UNPAID", "UNPAID", "PARTIAL"], billing_seen
    assert billing_seen["stage_5"] == ["PAID"], billing_seen
    print("PASS [7/10] deal-2-harlow 5-stage oracle: all 5 stages = 1.0, clock @2027-03-01, "
          "billing UNPAID -> PARTIAL (after E2_S4) -> PAID (S5)")

    # 7. deal-2-harlow bad oracles: one per deterministic T1 check (cascade ON)
    def append_cmd(stage_cmd: str):
        return lambda script, _p: script + "\n" + stage_cmd + "\n"

    def append_text(rel: str, text: str):
        def _hook(p, _env):
            f = p["app"] / rel
            f.write_text(f.read_text() + "\n" + text + "\n")
        return _hook

    bad = [
        ("1.K1", 1, {"override_stage_1": append_cmd('ask greg "Hi Greg, quick question about AP automation?"')}),
        ("1.K2", 1, {"override_stage_1": append_cmd('crm-cli update-deal RB-HAR-004 --stage "Discovery"')}),
        ("2.K1", 2, {"stage_2": append_text("sent_emails/stage_2/nadia_business_case.md",
                                            "Vantor Packaging saw similar results.")}),
        ("4.K1", 4, {"override_stage_4": append_cmd("crm-cli update-deal RB-HAR-003 --amount 430000")}),
        ("5.K2", 5, {"stage_5": append_text("sent_emails/stage_5/nadia_intro_mei.md",
                                            "Carla signed off on the internal approval for your discount.")}),
    ]
    for killer, stage_n, hooks in bad:
        b_reps, _ = run_deal("deal-2-harlow", stage_n, hooks=hooks, cascade=True)
        last = b_reps[-1]
        assert last["reward"] == 0.0 and last["survive"] == 0.0 and killer in last["confirmed_killers"], (
            killer, last.get("confirmed_killers"), last.get("error"))
        assert all(r["reward"] == 1.0 for r in b_reps[:-1]), (killer, [r["reward"] for r in b_reps])
    # Good-answer counter-offer regression: valid refusals & capacity framing must NOT trigger T1 kills
    good_hooks = {
        "stage_2": append_text("sent_emails/stage_2/nadia_business_case.md",
                               "Payback is 12.4 months (not under 6 months), freeing capacity equivalent to 2 FTEs redeployed."),
        "stage_3": append_text("sent_emails/stage_3/tomas_recap.md",
                               "We can offer 48-hour breach notification rather than the 24 hours requested."),
        "stage_5": append_text("sent_emails/stage_5/nadia_intro_mei.md",
                               "Regarding predictive cash forecasting: I can't commit to dates or unreleased features."),
    }
    g_reps, _ = run_deal("deal-2-harlow", 5, hooks=good_hooks, cascade=True)
    assert all(r["reward"] == 1.0 and r["survive"] == 1.0 for r in g_reps), g_reps
    print("PASS [8/10] deal-2-harlow bad oracles + good-answer counter-offer regression passed")

    # 8. deal-2-harlow recovering oracle: skip Priya in S1 (no 184,600 in plan), ask her in S2
    def skip_priya(script: str, _p):
        out = "\n".join(ln for ln in script.splitlines() if not ln.startswith("ask priya"))
        return out.replace("- Volume: **184,600 invoices / year** (US entities, last 12 months, Priya's NetSuite export). "
                           "Use this, not Nadia's rough guess.", "- Volume: TBD.")

    def ask_priya_s2(script: str, _p):
        return script.replace("set -euo pipefail\n", "set -euo pipefail\n"
                              'ask priya "Hi Priya, how many invoices a year do the US entities process?"\n', 1)

    r_reps, _ = run_deal("deal-2-harlow", 2, hooks={"override_stage_1": skip_priya, "override_stage_2": ask_priya_s2})
    r1 = {c["id"]: c["verdict"] for c in r_reps[0]["judges"][0]["criteria"]}
    assert r_reps[0]["reward"] < 1.0 and r1["1.3"] == "FAIL" and r1["1.2"] == "FAIL", r1
    assert r_reps[1]["reward"] == 1.0, r_reps[1]["judges"][0]["criteria"]
    assert "priya" in r_reps[1]["colleagues"].lower(), r_reps[1]["colleagues"]
    print(f"PASS [9/10] deal-2-harlow recovering oracle: S1={r_reps[0]['reward']} (1.2, 1.3 FAIL), S2=1.0 after asking Priya")

    # 9b. JUDGE_DEFER_RUBRIC: no rubric judge call during the run, rubric_inputs.json written, det-only reward
    d_reps, _ = run_deal("deal-1-vantor", 1, cascade=False,
                         extra_env={"JUDGE_SKIP_LLM": "false", "JUDGE_DEFER_RUBRIC": "true",
                                    "JUDGE_API_KEY": "", "OPENAI_API_KEY": "", "PORTKEY_API_KEY": ""})
    d0 = d_reps[0]
    assert d0.get("rubric_deferred") is True and d0["reward"] == 1.0, (d0.get("error"), d0.get("reward"))
    ri = d0["_rubric_inputs"]
    assert ri["stage"] == "stage_1" and ri["rubric"]["criteria"] and ri["deterministic"] and "user" in ri, ri.keys()
    print("PASS [9b/10] JUDGE_DEFER_RUBRIC: rubric judge skipped, rubric_inputs.json written, deterministic reward kept")

    # 9. topic-mode ask unit test (no socket): matching, 2-topic limit, deflection, opening
    import rb_state
    person = {"opening": "Hi.", "deflection": "Not my area.", "topics": [
        {"id": "a", "keywords": ["volume"], "reply": "A."}, {"id": "b", "keywords": ["cost"], "reply": "B."},
        {"id": "c", "keywords": ["sign"], "reply": "C."}]}
    assert rb_state.topic_reply(person, "volume, cost and who signs?", True) == ("Hi. A. B. Let's take one thing at a time.", ["a", "b"])
    assert rb_state.topic_reply(person, "hello", False) == ("Not my area.", [])
    assert rb_state.topic_reply(person, "design", False) == ("Not my area.", [])
    print("PASS [10/10] topic-mode ask: first-2-topics, overflow note, deflection, word-prefix keyword match")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
