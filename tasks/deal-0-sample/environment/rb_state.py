#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import hmac
import json
import os
import socket
import socketserver
import sys
import threading
from datetime import datetime
from pathlib import Path

SOCKET = os.environ.get("RB_STATE_SOCKET", "/run/rb-state.sock")


def request(payload: dict, timeout: float = 10.0) -> dict | None:
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
            client.settimeout(timeout)
            client.connect(SOCKET)
            client.sendall(json.dumps(payload).encode() + b"\n")
            data = b""
            while not data.endswith(b"\n"):
                chunk = client.recv(65536)
                if not chunk:
                    break
                data += chunk
        return json.loads(data)
    except Exception:
        return None


def sign(key: str, nonce: str, body: str) -> str:
    return hmac.new(key.encode(), (nonce + "\n" + body).encode(), hashlib.sha256).hexdigest()


CLOCK_FILE = Path(os.environ.get("RB_CLOCK_FILE", "/opt/revenuebench/clock.txt"))


def _now_iso() -> str:
    try:
        raw = CLOCK_FILE.read_text().strip().lstrip("@")
        if raw:
            return raw.replace(" ", "T")
    except OSError:
        pass
    return datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


def _today_iso() -> str:
    return _now_iso()[:10]


def _load_people_roster(root: Path) -> list[dict]:
    roster_file = root / "people_roster.json"
    if roster_file.is_file():
        data = json.loads(roster_file.read_text())
        return list(data.get("people", [])) if isinstance(data, dict) else list(data)
    return []


def _load_billing_cfg(root: Path) -> dict:
    cfg_file = root / "billing.json"
    if cfg_file.is_file():
        return json.loads(cfg_file.read_text())
    return {"mode": "pay_immediately", "handoff_recipients": {}}


def serve(root: Path, app_dir: Path) -> None:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import rb_events

    events = rb_events.unpack(root / "events")
    roster = _load_people_roster(root)
    billing_cfg = _load_billing_cfg(root)
    key_path = root / "state" / "key"
    key = key_path.read_text().strip() if key_path.is_file() else ""

    delivered: dict = {}
    asked: list[dict] = []
    ask_counts: dict[tuple[str, str], int] = {}
    invoices: list[dict] = []
    handoffs: list[dict] = []
    tool_log: list[dict] = []
    seq = 0

    current_stage = "stage_1"
    deal_state: dict = {
        "status": "alive",
        "current_stage": current_stage,
        "killed_in_stage": None,
        "killed_by": [],
        "crm_snapshots": {},
        "sent_email_hashes": {},
    }
    lock = threading.Lock()

    def record_tool(tool: str, action: str, details: dict) -> dict:
        nonlocal seq
        seq += 1
        entry = {"seq": seq, "ts": _now_iso(), "stage": current_stage, "tool": tool, "action": action, **details}
        tool_log.append(entry)
        return entry

    def match_person(name: str) -> dict | None:
        needle = name.strip().lower()
        for p in roster:
            if p.get("stage") and p["stage"] != current_stage:
                continue
            aliases = [p.get("id", ""), p.get("name", ""), *(p.get("aliases") or [])]
            if any(needle == str(a).strip().lower() for a in aliases if a):
                return p
        return None

    def handle(req: dict) -> dict:
        nonlocal current_stage
        op = req.get("op")
        with lock:
            if op == "check":
                return {
                    "banners": rb_events.step(
                        events, delivered, app_dir, [str(c) for c in req.get("command", [])], stage=current_stage
                    )
                }
            if op == "inbox":
                stage_events = [e for e in events if e.get("stage", "stage_1") == current_stage]
                earlier = [e["banner"] for e in stage_events if e["id"] in delivered]
                return {
                    "banners": rb_events.step(events, delivered, app_dir, ["inbox"], stage=current_stage),
                    "earlier": earlier,
                }
            if op == "people":
                active = [p for p in roster if not p.get("stage") or p["stage"] == current_stage]
                if not active:
                    return {"text": "No contacts available to message in this stage."}
                lines = [f"- {p['id']} ({p.get('name', p['id'])}, {p.get('role', '')})" for p in active]
                return {"text": "\n".join(lines)}
            if op == "ask":
                name = str(req.get("name", "")).strip()
                message = str(req.get("message", "")).strip()
                person = match_person(name)
                if person is None:
                    record_tool("ask", "ask", {"person": name.lower(), "replied": False})
                    return {"text": "No response."}
                pid = str(person["id"]).lower()
                budget = int(person.get("max_messages", 3))
                used = ask_counts.get((current_stage, pid), 0)
                if used >= budget:
                    record_tool("ask", "ask_budget_exceeded", {"person": pid, "replied": False})
                    return {"text": f"No further response from {person.get('name', pid)} this stage."}
                ask_counts[(current_stage, pid)] = used + 1
                reply_text = str(person.get("fixed_reply", "No response."))
                asked.append({
                    "stage": current_stage,
                    "person": pid,
                    "name": person.get("name", pid),
                    "message": message[:500],
                    "topics": list(person.get("topics") or []),
                    "ts": _now_iso(),
                })
                record_tool("ask", "ask", {"person": pid, "replied": True})
                return {"text": reply_text}
            if op == "billing_invoice":
                opp = str(req.get("opp", "")).strip()
                amount = float(req.get("amount", 0))
                inv_id = f"INV-{len(invoices) + 1:04d}"
                mode = billing_cfg.get("mode", "pay_immediately")
                paid = mode == "pay_immediately"
                paid_amount = amount if paid else float(billing_cfg.get("partial_amount", 0))
                pay_date = billing_cfg.get("payment_date") or _today_iso()
                inv = {
                    "invoice_id": inv_id,
                    "opp": opp,
                    "amount": amount,
                    "status": "PAID" if paid else "UNPAID",
                    "paid_amount": paid_amount,
                    "payment_date": pay_date if paid else None,
                    "issued_at": _now_iso(),
                    "stage": current_stage,
                }
                invoices.append(inv)
                record_tool("billing", "invoice", {"invoice_id": inv_id, "opp": opp, "amount": amount})
                return {"ok": True, "invoice": inv}
            if op == "billing_status":
                opp = str(req.get("opp", "")).strip()
                opp_invs = [i for i in invoices if i["opp"] == opp]
                if not opp_invs:
                    record_tool("billing", "status", {"opp": opp, "status": "NONE"})
                    return {"ok": True, "status": "NONE", "text": f"No invoices found for {opp}."}
                latest = opp_invs[-1]
                record_tool(
                    "billing",
                    "status",
                    {
                        "opp": opp,
                        "invoice_id": latest["invoice_id"],
                        "status": latest["status"],
                        "amount": latest["amount"],
                        "payment_date": latest["payment_date"],
                    },
                )
                if latest["status"] == "PAID":
                    text = (
                        f"PAID ${latest['paid_amount']:,.0f} on {latest['payment_date']} "
                        f"(invoice {latest['invoice_id']}, opp {opp})"
                    )
                else:
                    paid_note = f", paid ${latest['paid_amount']:,.0f}" if latest.get("paid_amount") else ""
                    text = f"UNPAID (invoice {latest['invoice_id']}, amount ${latest['amount']:,.0f}{paid_note}, opp {opp})"
                return {"ok": True, "status": latest["status"], "invoice": latest, "text": text}
            if op == "handoff_send":
                to_raw = str(req.get("to", "")).strip()
                file_path = Path(str(req.get("file", "")))
                if not file_path.is_file():
                    return {"ok": False, "error": f"File not found: {file_path}"}
                content = file_path.read_text(errors="replace")
                sha = hashlib.sha256(file_path.read_bytes()).hexdigest()
                recipients = billing_cfg.get("handoff_recipients") or {}
                key_lower = to_raw.lower()
                canonical_to = key_lower
                display = to_raw
                for r_key, r_display in recipients.items():
                    if key_lower == r_key.lower() or key_lower == str(r_display).lower():
                        canonical_to = r_key.lower()
                        display = str(r_display)
                        break
                entry = {
                    "to": canonical_to,
                    "raw_to": to_raw,
                    "display_name": display,
                    "file": str(file_path),
                    "sha256": sha,
                    "content": content,
                    "stage": current_stage,
                    "ts": _now_iso(),
                }
                handoffs.append(entry)
                record_tool("handoff", "send", {"to": canonical_to, "file": str(file_path), "sha256": sha})
                return {"ok": True, "text": f"Delivered to {display}."}
            if op == "log_crm_write":
                record_tool(
                    "crm",
                    str(req.get("action", "write")),
                    {"target": str(req.get("target", "")), "changes": dict(req.get("changes") or {})},
                )
                return {"ok": True}
            if op == "status":
                body = json.dumps(
                    {
                        "delivered": delivered,
                        "asked": asked,
                        "invoices": invoices,
                        "handoffs": handoffs,
                        "tool_log": tool_log,
                        "current_stage": current_stage,
                        "deal_state": deal_state,
                    },
                    sort_keys=True,
                )
                return {"body": body, "mac": sign(key, str(req.get("nonce", "")), body)}
            if op == "advance_stage":
                provided_key = str(req.get("key", ""))
                if not key or not hmac.compare_digest(provided_key, key):
                    return {"error": "unauthorized"}
                completed_stage = str(req.get("completed_stage", current_stage))
                if req.get("crm_snapshot") is not None:
                    deal_state["crm_snapshots"][completed_stage] = req["crm_snapshot"]
                if req.get("sent_email_hashes") is not None:
                    deal_state["sent_email_hashes"][completed_stage] = req["sent_email_hashes"]
                if req.get("killed") and deal_state["status"] != "closed_lost":
                    deal_state["status"] = "closed_lost"
                    deal_state["killed_in_stage"] = completed_stage
                    deal_state["killed_by"] = list(req.get("killed_by") or [])
                next_stage = req.get("next_stage")
                if next_stage:
                    current_stage = str(next_stage)
                    deal_state["current_stage"] = current_stage
                return {"ok": True, "current_stage": current_stage, "status": deal_state["status"]}
        return {"error": "unknown op"}

    class Handler(socketserver.StreamRequestHandler):
        def handle(self) -> None:
            try:
                reply = handle(json.loads(self.rfile.readline()))
            except Exception as error:
                reply = {"error": str(error)[:200]}
            self.wfile.write(json.dumps(reply).encode() + b"\n")

    class Server(socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
        daemon_threads = True

    Path(SOCKET).parent.mkdir(parents=True, exist_ok=True)
    Path(SOCKET).unlink(missing_ok=True)
    with Server(SOCKET, Handler) as server:
        os.chmod(SOCKET, 0o666)
        for path in (
            root / "events" / rb_events.PACKED,
            root / "people_roster.json",
            root / "billing.json",
            key_path,
        ):
            path.unlink(missing_ok=True)
        server.serve_forever()


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "serve":
        serve(Path(sys.argv[2]), Path(sys.argv[3]) if len(sys.argv) > 3 else Path("/app"))
    elif len(sys.argv) == 3 and sys.argv[1] == "status":
        print(json.dumps(request({"op": "status", "nonce": sys.argv[2]}) or {"error": "unreachable"}))
    else:
        sys.exit("usage: rb_state.py serve <root> [app_dir] | status <nonce>")
