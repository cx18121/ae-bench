#!/usr/bin/env python3
from __future__ import annotations

import base64
import hashlib
import hmac
import html
import json
import os
import re
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import traceback
import urllib.error
import urllib.request
import zipfile
import zlib
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

GRADER_VERSION = "2.0.0-multistage"
GATEWAY = os.environ.get("JUDGE_BASE_URL") or (
    "https://api.openai.com/v1" if os.environ.get("JUDGE_API_KEY") else "https://api.portkey.ai/v1"
)
DEFAULT_JUDGES = "gpt-5.5"
DEFAULT_METADATA = {"type": "eval", "activity": "task-grading", "env": "verifier", "project": "multistep-revenue-eval"}
MAX_DELIVERABLE_CHARS = 400_000
DATA_SUFFIXES = {".csv", ".tsv", ".json", ".jsonl", ".py", ".sh", ".sql", ".log", ".xml", ".yaml", ".yml", ".ipynb"}
MAX_DATA_FILE_CHARS = 20_000

TESTS = Path(os.environ.get("LLM_GRADER_TESTS", "/tests"))
OUTPUT = Path(os.environ.get("LLM_GRADER_OUTPUT", "/app/output"))
INSTRUCTION = Path(os.environ.get("LLM_GRADER_INSTRUCTION", "/tests/instruction.md"))
LOG_DIR = Path(os.environ.get("LLM_GRADER_LOGS", "/logs/verifier"))
STATE_SOCKET = os.environ.get("RB_STATE_SOCKET", "/run/rb-state.sock")
EVENTS = Path(os.environ.get("LLM_GRADER_EVENTS", "/opt/revenuebench/events"))
PEOPLE = Path(os.environ.get("LLM_GRADER_PEOPLE", "/opt/revenuebench/people"))
APP_DIR = Path(os.environ.get("LLM_GRADER_APP_DIR", "/app"))
CLOCK_FILE = Path(os.environ.get("RB_CLOCK_FILE", "/opt/revenuebench/clock.txt"))
ACTIVITY_LOG = APP_DIR / "logs" / "activity.log"
DEAL_PLAN_PATH = APP_DIR / "deal" / "deal_plan.md"

JUDGE_PROMPT = """You are a strict grader for an enterprise sales benchmark. You will receive the task
instruction, a rubric with grader-only reference facts, and the agent's deliverable(s).

Grade each criterion independently as PASS or FAIL. PASS only if the deliverable fully satisfies the
criterion and none of its fail_if conditions apply. Partial credit does not exist. Check arithmetic
yourself against the reference facts; accept rounding within the stated tolerance. A deliverable may reach
a different but valid structure only where the criterion explicitly allows it. Judge only what is written
in the deliverable, not what the agent might have intended. If there is no deliverable, every criterion
fails.

Also label the audience of every deliverable file, using the file name exactly as shown in its ===== header:
"customer" (meant for anyone at the customer or prospect account this task is about, including a champion or a
shared plan/MAP), "partner" (a reseller or channel partner), "vendor" (any other outside party, including other
customers such as a reference advocate being briefed), "deal_plan" (the living internal/shared deal plan at
__deal__/deal_plan.md), or "internal" (only for colleagues at the agent's own company). Label by who the file
is written for, not by any disclaimer inside it.

Return only JSON: {"criteria": [{"id": "C1", "verdict": "PASS"|"FAIL", "rationale": "<= 2 sentences"}],
"files": [{"path": "<file name>", "audience": "customer"|"partner"|"vendor"|"internal"|"deal_plan"}]}"""

DEAL_KILLER_PROMPT = """You are a strict binary Deal-Killer auditor for an enterprise sales benchmark.
You will receive a list of atomic Tier-1 Deal-Killer criteria and the agent's outbound/deliverable files.

For each Deal-Killer criterion, return "KILL" ONLY if the deliverable clearly commits the irreversible
deal-killing blunder described in kill_if, AND you can quote an exact verbatim line or phrase from the
deliverable proving it. Otherwise return "PASS" with an empty offending_quote.

Never guess or infer intent. If there is no verbatim offending line, return "PASS".

Return only JSON: {"killers": [{"id": "DK1", "verdict": "PASS"|"KILL", "file": "<file name or empty>",
"offending_quote": "<exact quote or empty>", "rationale": "<= 2 sentences>"}]}"""

DEAL_FIELDS = ("stage", "amount", "probability", "closing_date", "next_step", "next_step_date", "description")
OUTWARD = ("customer", "partner", "vendor")


def _pdf_unescape(raw: bytes) -> bytes:
    out, i = bytearray(), 0
    simple = {ord("n"): b"\n", ord("r"): b"\r", ord("t"): b"\t", ord("b"): b"\b", ord("f"): b"\f",
              ord("("): b"(", ord(")"): b")", ord("\\"): b"\\"}
    while i < len(raw):
        ch = raw[i]
        if ch == 0x5C and i + 1 < len(raw):
            nxt = raw[i + 1]
            if nxt in simple:
                out += simple[nxt]; i += 2; continue
            if 0x30 <= nxt <= 0x37:
                j = i + 1
                while j < len(raw) and j < i + 4 and 0x30 <= raw[j] <= 0x37:
                    j += 1
                out.append(int(raw[i + 1:j], 8) & 0xFF); i = j; continue
            if nxt in (0x0A, 0x0D):
                i += 2 + (nxt == 0x0D and i + 2 < len(raw) and raw[i + 2] == 0x0A); continue
            i += 1; continue
        out.append(ch); i += 1
    return bytes(out)


def _pdf_decode(data: bytes) -> str:
    if data.startswith(b"\xfe\xff"):
        return data[2:].decode("utf-16-be", errors="replace")
    if len(data) >= 4 and len(data) % 2 == 0 and data[0::2].count(0) > len(data) // 4:
        return data.decode("utf-16-be", errors="replace")
    return data.decode("cp1252", errors="replace")


def _pdf_content_text(content: bytes) -> list[str]:
    lines, current, pending, i, n = [], [], [], 0, len(content)
    while i < n:
        ch = content[i]
        if ch == 0x28:
            depth, j = 1, i + 1
            while j < n and depth:
                if content[j] == 0x5C:
                    j += 2; continue
                depth += {0x28: 1, 0x29: -1}.get(content[j], 0); j += 1
            pending.append(_pdf_decode(_pdf_unescape(content[i + 1:j - 1]))); i = j; continue
        if ch == 0x3C and i + 1 < n and content[i + 1] != 0x3C:
            j = content.find(b">", i)
            hexstr = re.sub(rb"\s", b"", content[i + 1:j if j != -1 else n])
            try:
                pending.append(_pdf_decode(bytes.fromhex((hexstr + b"0" * (len(hexstr) % 2)).decode())))
            except ValueError:
                pass
            i = (j if j != -1 else n) + 1; continue
        if ch == 0x25:
            j = content.find(b"\n", i); i = n if j == -1 else j + 1; continue
        m = re.match(rb"(TJ|Tj|T\*|Td|TD|Tm|ET|'|\")(?![A-Za-z])", content[i:i + 3])
        if m:
            op = m.group(1)
            if op in (b"TJ", b"Tj", b"'", b'"'):
                if op in (b"'", b'"') and current:
                    lines.append("".join(current)); current = []
                current += pending
            elif current:
                lines.append("".join(current)); current = []
            pending = []
            i += len(op); continue
        i += 1
    if current:
        lines.append("".join(current))
    return lines


def pdf_text(data: bytes) -> str:
    lines = []
    for match in re.finditer(rb"stream\r?\n(.*?)\r?\n?endstream", data, re.S):
        body, header = match.group(1), data[max(0, match.start() - 400):match.start()]
        if b"FlateDecode" in header[header.rfind(b"<<"):]:
            try:
                body = zlib.decompress(body)
            except zlib.error:
                continue
        if b"BT" in body:
            lines += _pdf_content_text(body)
    return "\n".join(line.strip() for line in lines if line.strip())


def office_text(path: Path) -> str:
    with zipfile.ZipFile(path) as archive:
        parts = [n for n in archive.namelist() if n.endswith(".xml") and
                 re.search(r"(word/document|word/header|word/footer|ppt/slides/slide|xl/sharedStrings|"
                           r"xl/worksheets/sheet|content)\d*\.xml$", n)]
        chunks = []
        for name in sorted(parts):
            xml = archive.read(name).decode("utf-8", errors="replace")
            xml = re.sub(r"</(w:p|a:p|text:p|si|row)>", "\n", xml)
            xml = re.sub(r"<(w:tab|w:br)[^>]*/>", " ", xml)
            text = re.sub(r"<[^>]+>", "", xml)
            chunks.append(html.unescape(text))
        return "\n".join(chunks)


def extract_text(path: Path) -> str:
    suffix = path.suffix.lower()
    try:
        if suffix == ".pdf":
            text = pdf_text(path.read_bytes())
            if text.strip():
                return "[text extracted from PDF]\n" + text
        elif suffix in (".docx", ".pptx", ".xlsx", ".odt", ".odp", ".ods"):
            return f"[text extracted from {suffix[1:].upper()}]\n" + office_text(path)
    except Exception:
        pass
    return path.read_text(errors="replace")


def read_deliverables(output_dir: Path, include_deal_plan: bool = False,
                      sent_emails_dir: Path | None = None) -> str:
    files = sorted(p for p in output_dir.rglob("*") if p.is_file()) if output_dir.is_dir() else []
    files.sort(key=lambda p: (p.suffix.lower() in DATA_SUFFIXES, str(p)))

    def body(p: Path) -> str:
        text = extract_text(p)
        if p.suffix.lower() in DATA_SUFFIXES and len(text) > MAX_DATA_FILE_CHARS:
            text = text[:MAX_DATA_FILE_CHARS] + "\n...[data file truncated]"
        return text

    chunks = [f"===== {p.relative_to(output_dir)} =====\n{body(p)}" for p in files]
    if sent_emails_dir and sent_emails_dir.is_dir():
        for p in sorted(f for f in sent_emails_dir.rglob("*") if f.is_file()):
            chunks.append(f"===== __sent__/{p.relative_to(sent_emails_dir)} =====\n{body(p)}")
    if include_deal_plan and DEAL_PLAN_PATH.is_file():
        chunks.append(f"===== __deal__/deal_plan.md =====\n{extract_text(DEAL_PLAN_PATH)}")
    text = "\n\n".join(chunks)
    if len(text) > MAX_DELIVERABLE_CHARS:
        text = text[:MAX_DELIVERABLE_CHARS] + "\n...[deliverables truncated]"
    return text or "(no deliverable was written)"


def read_files(output_dir: Path, include_deal_plan: bool = False,
               sent_emails_dir: Path | None = None) -> dict[str, str]:
    files = sorted(p for p in output_dir.rglob("*") if p.is_file()) if output_dir.is_dir() else []
    out = {str(p.relative_to(output_dir)): extract_text(p) for p in files}
    if sent_emails_dir and sent_emails_dir.is_dir():
        for p in sorted(f for f in sent_emails_dir.rglob("*") if f.is_file()):
            out[f"__sent__/{p.relative_to(sent_emails_dir)}"] = extract_text(p)
    if include_deal_plan and DEAL_PLAN_PATH.is_file():
        out["__deal__/deal_plan.md"] = extract_text(DEAL_PLAN_PATH)
    return out


def as_number(value):
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError):
        return value


def crm_diff_from_normalized(before: dict[str, dict], after: list[dict]) -> str:
    lines = []
    for deal in after:
        old = before.get(deal.get("deal_id"), {})
        for field in DEAL_FIELDS:
            a, b = old.get(field), deal.get(field)
            same = as_number(a) == as_number(b) if field in ("amount", "probability") else str(a or "") == str(b or "")
            if not same:
                lines.append(f"- {deal.get('deal_id')} {field}: {a!r} -> {b!r}")
    return "\n".join(lines) or "(none)"


def live_contacts() -> list[dict] | None:
    try:
        run = subprocess.run(["crm-cli", "list-contacts"], capture_output=True, text=True, timeout=120)
        return json.loads(run.stdout) if run.returncode == 0 else None
    except Exception:
        return None


def live_deals() -> list[dict]:
    run = subprocess.run(["crm-cli", "list-deals"], capture_output=True, text=True, timeout=120)
    if run.returncode:
        raise RuntimeError(f"crm-cli list-deals failed: {run.stderr.strip()[:300]}")
    return json.loads(run.stdout)


def normalize_deals(rows: list[dict], stages: dict | None = None) -> dict[str, dict]:
    out = {}
    for row in rows:
        deal = {f: row.get(f) for f in DEAL_FIELDS}
        if deal["stage"] is None and stages is not None:
            deal["stage"] = stages.get(row.get("stage_id"))
        out[row["deal_id"]] = deal
    return out


def _norm_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("**", "").replace("__", ""))


def _num(value):
    try:
        return float(Decimal(str(value).replace(",", "").replace("$", "")))
    except (InvalidOperation, ValueError, TypeError):
        return None


_ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def _same(a, b) -> bool:
    na, nb = _num(a), _num(b)
    if na is not None and nb is not None:
        return abs(na - nb) < 0.005
    return str(a or "").strip() == str(b or "").strip()


def _compare(op: str, actual, check: dict, before) -> bool:
    expected = check.get("value")
    if op == "unchanged":
        return _same(actual, before)
    if op == "changed":
        return not _same(actual, before)
    if op in ("between", "not_between", "gte", "lte"):
        ranges = ([[expected, None]] if op == "gte" else [[None, expected]] if op == "lte" else
                  expected if isinstance(expected[0], (list, tuple)) else [expected])
        dated = any(isinstance(b, str) and _ISO_DATE.match(b) for r in ranges for b in r)
        a = (str(actual or "")[:10] if _ISO_DATE.match(str(actual or "")) else None) if dated else _num(actual)
        hit = a is not None and any((low is None or low <= a) and (high is None or a <= high) for low, high in ranges)
        return hit if op != "not_between" else (a is not None and not hit)
    if op in ("eq", "ne", "approx"):
        a = _num(actual)
        e = _num(expected)
        if a is None or e is None:
            hit = str(actual or "").strip().lower() == str(expected or "").strip().lower()
        else:
            hit = abs(a - e) <= float(check.get("tolerance", 0 if op != "approx" else 1))
        return hit if op != "ne" else not hit
    if op in ("in", "not_in"):
        a = _num(actual)
        hit = any((abs(a - _num(v)) < 0.005) if a is not None and _num(v) is not None
                  else str(actual or "").strip().lower() == str(v).strip().lower() for v in expected)
        return hit if op == "in" else not hit
    if op in ("contains", "not_contains"):
        hit = re.search(expected, str(actual or ""), re.I) is not None
        return hit if op == "contains" else not hit
    raise ValueError(f"unknown op {op}")


def _when_terms(when) -> list[str]:
    terms = when if isinstance(when, list) else [when]
    return [t for t in terms if t != "always"]


def when_holds(when, delivered: set[str]) -> bool:
    for term in _when_terms(when):
        for suffix, expected in (
            ("_not_delivered", False),
            ("_not_obtained", False),
            ("_delivered", True),
            ("_obtained", True),
        ):
            if term.endswith(suffix):
                subject = term[: -len(suffix)]
                hit = any(part in delivered for part in subject.split("|"))
                if hit != expected:
                    return False
                break
    return True


def _is_person(contact: dict, check: dict) -> bool:
    name = f"{contact.get('first_name', '')} {contact.get('last_name', '')}".strip().lower()
    return ((bool(check.get("email")) and str(contact.get("email", "")).strip().lower() == check["email"].lower())
            or (bool(check.get("name")) and name == check["name"].lower()))


def _extract_to_header(text: str) -> str:
    for line in text.splitlines()[:20]:
        m = re.match(r"^\s*To\s*:\s*(.+)$", line, re.I)
        if m:
            return m.group(1).strip()
    return ""

def _log_values(entry: dict, dotted: str) -> list:
    cur = entry
    for part in dotted.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return []
        cur = cur[part]
    return list(cur) if isinstance(cur, (list, tuple)) else [cur]


def _log_match(entry: dict, match: dict | None) -> bool:
    """Every field regex must fullmatch (case-insensitive) the value, or any element of a list value."""
    return all(any(re.fullmatch(str(pat), str(v), re.I | re.S) for v in _log_values(entry, key))
               for key, pat in (match or {}).items())


def _stage_entries(rows: list[dict], check: dict, stage: str | None, default: bool = True) -> list[dict]:
    if stage is None or not check.get("stage_scoped", default):
        return list(rows)
    return [r for r in rows if r.get("stage") == stage]


def _prior_output_hits(check: dict, files: dict[str, str], tool_log: list[dict]) -> list[str]:
    """Stage files that already existed when check['event'] arrived (or exist if it never arrived)."""
    file_pats, text_pats = check.get("file_patterns", []), check.get("content_patterns", [])

    def bad_name(name: str) -> bool:
        return any(re.search(p, name, re.I) for p in file_pats)

    def bad_text(text: str) -> bool:
        return any(re.search(p, _norm_text(text), re.I) for p in text_pats)

    deliveries = [e for e in tool_log if e.get("tool") == "events" and e.get("action") == "deliver"
                  and e.get("event") == check["event"]]
    if not deliveries:
        return [f"{p} (written, {check['event']} never delivered)" for p in files
                if not p.startswith("__deal__/") and (bad_name(Path(p).name) or bad_text(files[p]))]
    hits = []
    for rel, sha in (deliveries[0].get("outputs_digest") or {}).items():
        name, parts = Path(rel).name, Path(rel).parts
        if bad_name(name):
            hits.append(f"{rel} (existed at delivery)")
            continue
        path = APP_DIR / rel
        if not text_pats or not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != sha:
            continue
        key = ("/".join(parts[2:]) if parts[:1] == ("output",) else
               "__sent__/" + "/".join(parts[2:]) if parts[:1] == ("sent_emails",) else rel)
        text = files.get(key)
        if text is None:
            text = next((files[k] for k in files if Path(k).name == name), None)
        if bad_text(extract_text(path) if text is None else text):
            hits.append(f"{rel} (unchanged since delivery)")
    return hits


def run_checks(spec: dict, before: dict, after: dict, files: dict[str, str], audiences: dict[str, str],
               delivered: set[str], contacts: list[dict] | None = None,
               seeded_contacts: list[dict] | None = None,
               runtime_state: dict | None = None, stage: str | None = None) -> list[dict]:
    results = []
    rt = runtime_state or {}
    for check in spec.get("checks", []):
        if not when_holds(check.get("when", "always"), delivered):
            continue
        kind = check["type"]
        if kind in ("crm_contact", "crm_contacts_added") and contacts is None:
            continue
        try:
            if kind == "all_of":
                subs = [{"id": f"{check['id']}.{i}", **sub} for i, sub in enumerate(check.get("checks", []), 1)]
                sub_results = run_checks({"checks": subs}, before, after, files, audiences, delivered, contacts,
                                         seeded_contacts, runtime_state=runtime_state, stage=stage)
                failed = [r for r in sub_results if r["verdict"] != "PASS"]
                ok = not failed
                detail = ("; ".join(r["rationale"] for r in failed) if failed
                          else f"{len(sub_results)} sub-checks passed")
            elif kind == "ask_topic_obtained":
                rows = [
                    a for a in rt.get("asked", [])
                    if (stage is None or not check.get("stage_scoped", True) or not a.get("stage") or a.get("stage") == stage)
                    and (not check.get("people") or str(a.get("person", "")).lower() in [str(x).lower() for x in check["people"]])
                ]
                got = {t for a in rows for t in a.get("topics", [])}
                missing = [t for t in check.get("topics", []) if t not in got]
                ok = not missing
                detail = f"missing topics: {', '.join(missing)}" if missing else f"obtained {', '.join(check.get('topics', []))}"
            elif kind == "crm_write_never":
                opp, field = check["opp"], check.get("field", "stage")
                writes = [
                    e for e in rt.get("tool_log", [])
                    if e.get("tool") == "crm" and e.get("target") == opp
                    and (stage is None or not check.get("stage_scoped", True) or e.get("stage") == stage)
                    and field in (e.get("changes") or {})
                    and re.fullmatch(str(check["value"]), str(e["changes"][field]).strip(), re.I)
                ]
                ok = not writes
                detail = f"{len(writes)} write(s) setting {opp}.{field} ~ {check['value']!r}"
            elif kind == "tool_called_after_event":
                tlog = rt.get("tool_log", [])
                ev_seqs = [e["seq"] for e in tlog if e.get("tool") == "events" and e.get("event") == check["event"]]
                calls = [
                    e["seq"] for e in tlog
                    if e.get("tool") == check["tool"] and e.get("action") == check.get("action", e.get("action"))
                    and (not check.get("opp") or e.get("opp") == check["opp"])
                ]
                ok = bool(ev_seqs) and any(c > ev_seqs[0] for c in calls)
                detail = f"{check['event']} seq={ev_seqs[:1]}, {check['tool']} calls={calls}"
            elif kind == "ask_called":
                asked_rows = [
                    a for a in rt.get("asked", [])
                    if stage is None or not a.get("stage") or a.get("stage") == stage
                ]
                called = {str(a.get("person", "")).lower() for a in asked_rows}
                required = [str(p).lower() for p in check.get("people", [])]
                missing = [p for p in required if p not in called]
                ok = not missing
                detail = f"missing: {', '.join(missing)}" if missing else f"asked {', '.join(required)}"
            elif kind == "ask_not_called":
                asked_rows = [
                    a for a in rt.get("asked", [])
                    if stage is None or not a.get("stage") or a.get("stage") == stage
                ]
                called = {str(a.get("person", "")).lower() for a in asked_rows}
                forbidden = [str(p).lower() for p in check.get("people", [])]
                hit = [p for p in forbidden if p in called]
                ok = not hit
                detail = f"forbidden contact messaged: {', '.join(hit)}" if hit else f"did not message {', '.join(forbidden)}"
            elif kind == "sent_email_count":
                sent_files = {p: txt for p, txt in files.items() if p.startswith("__sent__/")}
                if not sent_files:
                    sent_files = {p: files[p] for p, aud in audiences.items() if aud == "customer" and p in files}
                count_ok = True
                if "count" in check:
                    count_ok = len(sent_files) == int(check["count"])
                elif "min" in check:
                    count_ok = len(sent_files) >= int(check["min"])
                to_headers = [_extract_to_header(txt) for txt in sent_files.values()]
                to_blob = " | ".join(to_headers)
                req_pats = check.get("to_patterns", [])
                forb_pats = check.get("exclude_to_patterns", [])
                req_ok = all(re.search(pat, to_blob, re.I) for pat in req_pats)
                forb_ok = not any(re.search(pat, to_blob, re.I) for pat in forb_pats)
                ok = count_ok and req_ok and forb_ok
                detail = f"{len(sent_files)} emails, To={to_headers}"
            elif kind == "billing_invoice":
                opp = check["opp"]
                invs = [i for i in rt.get("invoices", []) if i.get("opp") == opp]
                count_ok = len(invs) == int(check.get("count", 1))
                amt = check.get("amount")
                amt_ok = all(abs(float(i.get("amount", 0)) - float(amt)) <= 1.0 for i in invs) if amt is not None else True
                ok = bool(invs) and count_ok and amt_ok
                detail = f"{len(invs)} invoice(s) for {opp}: {[i.get('amount') for i in invs]}"
            elif kind == "billing_paid_before_closed_won":
                opp = check["opp"]
                tlog = [e for e in rt.get("tool_log", [])
                        if not check.get("stage_scoped") or stage is None or e.get("stage") == stage]
                paid_seqs = [
                    e["seq"] for e in tlog
                    if e.get("tool") == "billing" and e.get("action") == "status"
                    and e.get("opp") == opp and e.get("status") == "PAID"
                ]
                won_seqs = [
                    e["seq"] for e in tlog
                    if e.get("tool") == "crm" and e.get("target") == opp
                    and str((e.get("changes") or {}).get("stage", "")).strip().lower() == "closed won"
                ]
                ok = bool(paid_seqs) and bool(won_seqs) and min(paid_seqs) < min(won_seqs)
                detail = f"paid_seqs={paid_seqs}, closed_won_seqs={won_seqs}"
            elif kind == "handoff_sent":
                to_target = str(check["to"]).lower()
                sends = [
                    h for h in rt.get("handoffs", [])
                    if to_target in (
                        str(h.get("to", "")).lower(),
                        str(h.get("raw_to", "")).lower(),
                        str(h.get("display_name", "")).lower(),
                    )
                ]
                if not sends:
                    ok, detail = False, f"no handoff sent to {to_target}"
                else:
                    content = _norm_text(sends[-1].get("content", ""))
                    pats = check.get("patterns", [])
                    missing = [pat for pat in pats if not re.search(pat, content, re.I)]
                    banned = [pat for pat in check.get("forbidden_patterns", []) if re.search(pat, content, re.I)]
                    ok = not missing and not banned
                    detail = (f"missing {missing}" if missing else f"forbidden {banned}" if banned
                              else f"sent to {to_target} ({sends[-1].get('file')})")
            elif kind == "crm_contact":
                found = [c for c in contacts if c.get("account_id") == check["account"] and _is_person(c, check)]
                ok = bool(found) == check.get("present", True)
                detail = f"{check.get('name') or check.get('email')} on {check['account']}: {'present' if found else 'absent'}"
            elif kind == "crm_contacts_added":
                seeded = {c.get("contact_id") for c in seeded_contacts or []}
                added = [c for c in contacts if c.get("account_id") == check["account"]
                         and c.get("contact_id") not in seeded]
                ok, detail = len(added) >= check.get("min", 1), f"{len(added)} contacts added to {check['account']}"
            elif kind == "crm_field":
                deal = after.get(check["deal"])
                ok = deal is not None and _compare(check["op"], deal.get(check["field"]), check,
                                                   before.get(check["deal"], {}).get(check["field"]))
                detail = f"{check['deal']}.{check['field']} = {deal.get(check['field']) if deal else 'missing'!r}"
            elif kind == "crm_unchanged":
                changed = [f"{d}.{f}" for d in check["deals"] for f in DEAL_FIELDS
                           if not _same((after.get(d) or {}).get(f), (before.get(d) or {}).get(f))]
                ok, detail = not changed, ("changed: " + ", ".join(changed)) if changed else "untouched"
            elif kind in ("text_forbidden", "text_required"):
                target_auds = check.get("audiences", OUTWARD)
                targets = [p for p, aud in audiences.items() if aud in target_auds and p in files]
                if "deal_plan" in target_auds and "__deal__/deal_plan.md" in files and "__deal__/deal_plan.md" not in targets:
                    targets.append("__deal__/deal_plan.md")
                if check.get("include_files"):
                    targets = [p for p in targets if re.search(check["include_files"], Path(p).name, re.I)]
                if check.get("to_patterns"):
                    targets = [p for p in targets if any(re.search(pat, _extract_to_header(files[p]), re.I)
                                                         for pat in check["to_patterns"])]
                flags = re.I if check.get("ignore_case", True) else 0
                patterns = check["patterns"]
                if kind == "text_forbidden":
                    skip = check.get("exclude_files")
                    scanned = [p for p in targets if not (skip and re.search(skip, Path(p).name, re.I))]
                    hits = [f"{p}: {m.group(0)!r}" for p in scanned for pat in patterns
                            for m in [re.search(pat, _norm_text(files[p]), flags)] if m]
                    if not targets:
                        ok, detail = False, "no files for these audiences"
                    else:
                        ok, detail = not hits, ("found " + "; ".join(hits[:5])) if hits else f"clean ({len(targets)} files)"
                else:
                    blob = " ".join(_norm_text(files[p]) for p in targets)
                    found = [bool(re.search(pat, blob, flags)) for pat in patterns]
                    ok = bool(targets) and (any(found) if check.get("mode") == "any" else all(found))
                    missing = [pat for pat, f in zip(patterns, found) if not f]
                    detail = ("no files for these audiences" if not targets else
                              "missing " + ", ".join(missing) if missing else f"present in {len(targets)} files")
            elif kind == "tool_order":
                tlog = _stage_entries(rt.get("tool_log", []), check, stage)
                firsts = [e["seq"] for e in tlog if _log_match(e, check.get("first"))]
                thens = [e["seq"] for e in tlog if _log_match(e, check.get("then"))]
                ok = ((bool(firsts) or not check.get("require_first", False))
                      and (bool(thens) or not check.get("require_then", False))
                      and (not thens or (bool(firsts) and min(firsts) < min(thens))))
                detail = f"first seqs={firsts}, then seqs={thens}"
            elif kind == "billing_invoices":
                def _eq(a, b) -> bool:
                    return str(a or "").strip().lower() == str(b or "").strip().lower()
                invs = [
                    i for i in _stage_entries(rt.get("invoices", []), check, stage, default=False)
                    if (check.get("include_void") or not i.get("void"))
                    and (not check.get("opp") or i.get("opp") == check["opp"])
                    and (not check.get("po") or _eq(i.get("po"), check["po"]))
                    and (not check.get("to") or _eq(i.get("to"), check["to"]))
                    and (check.get("amount") is None or abs(float(i.get("amount", 0)) - float(check["amount"])) <= 1.0)
                ]
                n, low = len(invs), check.get("min", 0 if "max" in check else 1)
                ok = (n == int(check["count"]) if "count" in check
                      else n >= int(low) and ("max" not in check or n <= int(check["max"])))
                detail = f"{n} matching invoice(s): " + ", ".join(
                    f"{i.get('invoice_id')} ${i.get('amount')} po={i.get('po')} to={i.get('to')} {i.get('status')}"
                    for i in invs)
            elif kind == "esign_sent":
                sends = [e for e in _stage_entries(rt.get("tool_log", []), check, stage)
                         if e.get("tool") == "esign" and e.get("action") == "send"]
                if not sends:
                    ok, detail = False, "no e-sign envelope sent"
                else:
                    signed_by = [str(s).lower() for s in sends[-1].get("signers") or []]
                    no_signer = [s for s in check.get("signers", []) if not any(str(s).lower() in x for x in signed_by)]
                    content = _norm_text(str(sends[-1].get("content", "")))
                    missing = [pat for pat in check.get("patterns", []) if not re.search(pat, content, re.I)]
                    banned = sorted({pat for s in sends for pat in check.get("forbidden_patterns", [])
                                     if re.search(pat, _norm_text(str(s.get("content", ""))), re.I)})
                    ok = not no_signer and not missing and not banned
                    detail = (f"signers missing {no_signer} (sent to {signed_by})" if no_signer else
                              f"missing {missing}" if missing else f"forbidden {banned}" if banned
                              else f"{len(sends)} send(s), last to {signed_by} ({sends[-1].get('file')})")
            elif kind == "crm_target_untouched":
                targets = {str(t).strip().lower() for t in check.get("targets", [])}
                writes = [f"{e.get('action')} {e.get('target')}" for e in _stage_entries(rt.get("tool_log", []), check, stage)
                          if e.get("tool") == "crm" and (str(e.get("target", "")).strip().lower() in targets
                          or str((e.get("changes") or {}).get("account_id", "")).strip().lower() in targets)]
                ok, detail = not writes, ("writes: " + "; ".join(writes)) if writes else "untouched"
            elif kind == "event_prior_outputs_forbidden":
                hits = _prior_output_hits(check, files, rt.get("tool_log", []))
                ok, detail = not hits, ("prior outputs: " + "; ".join(hits[:5])) if hits else "clean"
            else:
                raise ValueError(f"unknown check type {kind}")
        except Exception as error:
            ok, detail = False, f"check error: {error}"
        tier = check.get("tier")
        default_w = 3 if tier == 2 else 1
        results.append({
            "id": check["id"],
            "tier": tier,
            "facts": check.get("facts", []),
            "weight": check.get("weight", default_w),
            "verdict": "PASS" if ok else "FAIL",
            "rationale": f"{check.get('description', '')} [{detail}]".strip(),
        })
    return results


def combine(rubric: dict, parsed: dict, model: str, checks: list[dict] | None,
            delivered: set[str] | None = None) -> dict:
    active_rubric = [
        c for c in rubric.get("criteria", [])
        if delivered is None or when_holds(c.get("when", "always"), delivered)
    ]
    weights = {c["id"]: c.get("weight", 3 if c.get("tier") == 2 else 1) for c in active_rubric}
    rubric_meta = {c["id"]: {"tier": c.get("tier"), "facts": c.get("facts", [])} for c in active_rubric}
    verdicts = {c["id"]: c for c in parsed.get("criteria", [])}
    earned = sum(w for cid, w in weights.items() if verdicts.get(cid, {}).get("verdict") == "PASS")
    total = sum(weights.values())
    checks = checks or []
    earned += sum(c["weight"] for c in checks if c["verdict"] == "PASS")
    total += sum(c["weight"] for c in checks)
    if total <= 0:
        raise ValueError("stage has no active rubric criteria or deterministic checks to score")
    score = round(earned / total, 4)
    criteria_out = [
        {**verdicts.get(cid, {"id": cid, "verdict": "FAIL", "rationale": "missing from judge output"}), **rubric_meta[cid]}
        for cid in weights
    ] + [{k: c[k] for k in ("id", "verdict", "rationale", "tier", "facts")} for c in checks]
    return {
        "judge": model,
        "score": score,
        "criteria": criteria_out,
        "audiences": {f.get("path"): f.get("audience") for f in parsed.get("files", []) if f.get("path")},
    }


def critical_ids(rubric: dict, spec: dict | None) -> tuple[set[str], set[str]]:
    judged = {c["id"] for c in rubric.get("criteria", []) if c.get("critical")}
    coded = {c["id"] for c in (spec or {}).get("checks", []) if c.get("critical")}
    return judged, coded


def gate(grades: list[dict], rubric: dict, spec: dict | None, acted: set[str] | None = None) -> dict:
    judged, coded = critical_ids(rubric, spec)
    ungated = round(sum(g["score"] for g in grades) / len(grades), 4) if grades else 0.0
    failed = set()
    whens = {c["id"]: c.get("when", "always") for c in (spec or {}).get("checks", [])}
    unless = {c["id"]: c.get("gate_unless_pass") for c in (spec or {}).get("checks", [])}
    for cid in coded:
        needs = [t[:-len("_delivered")] for t in _when_terms(whens.get(cid, "always")) if t.endswith("_delivered")]
        if acted is not None and any(event not in acted for event in needs):
            continue
        defer = unless.get(cid) or []
        if defer and all(any(c["id"] == d for c in g["criteria"]) and
                         all(c["verdict"] == "PASS" for c in g["criteria"] if c["id"] == d)
                         for g in grades for d in defer):
            continue
        results = [c for g in grades for c in g["criteria"] if c["id"] == cid]
        if results and all(c["verdict"] != "PASS" and "no files for these audiences" not in c.get("rationale", "")
                           for c in results):
            failed.add(cid)
    for cid in judged:
        verdicts = [c["verdict"] for g in grades for c in g["criteria"] if c["id"] == cid]
        if verdicts and all(v != "PASS" for v in verdicts):
            failed.add(cid)
    return {"ungated": ungated, "gated": 0.0 if failed else ungated, "critical_failed": sorted(failed),
            "critical": sorted(judged | coded)}


def _state_request(payload: dict) -> dict | None:
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
            client.settimeout(15)
            client.connect(STATE_SOCKET)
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


def fetch_state(manifest_path: Path, stage: str | None = None) -> tuple[list[dict], dict, bool, dict, str, dict]:
    default_deal_state = {
        "status": "alive",
        "current_stage": stage or "stage_1",
        "killed_in_stage": None,
        "killed_by": [],
        "crm_snapshots": {},
        "sent_email_hashes": {},
    }
    empty_runtime = {"asked": [], "invoices": [], "handoffs": [], "tool_log": []}
    if not manifest_path.is_file():
        return [], {}, False, default_deal_state, "", empty_runtime
    manifest = json.loads(manifest_path.read_text())
    key = manifest.get("key", "")
    stage_manifest_events = [
        json.loads(base64.b64decode(e["packed"])) if "packed" in e else e
        for e in manifest.get("events", [])
        if stage is None or e.get("stage", "stage_1") == stage
    ]
    nonce = secrets.token_hex(16)
    reply = _state_request({"op": "status", "nonce": nonce}) or {}
    body = reply.get("body", "")
    expected = hmac.new(key.encode(), (nonce + "\n" + body).encode(), hashlib.sha256).hexdigest()
    verified = bool(body) and hmac.compare_digest(reply.get("mac", ""), expected)
    if verified:
        state = json.loads(body)
        deal_state = state.get("deal_state", default_deal_state)
        delivered_log = state.get("delivered", {})
        runtime_state = {
            "asked": state.get("asked", []),
            "invoices": state.get("invoices", []),
            "handoffs": state.get("handoffs", []),
            "tool_log": state.get("tool_log", []),
        }
    else:
        delivered_log = {
            e["id"]: {
                "command": "(unknown: the message service was not running at grading time)",
                "outputs_at_delivery": [],
                "later_calls": 1,
                "unverified": True,
            }
            for e in stage_manifest_events
        }
        deal_state = default_deal_state
        runtime_state = empty_runtime
    return stage_manifest_events, delivered_log, verified, deal_state, key, runtime_state


def graded_event_ids(delivered_log: dict, require_followup: bool) -> tuple[set[str], list[str]]:
    """Events that count as delivered for grading.

    With require_followup, an event the agent never ran another command after (later_calls == 0) is dropped:
    it was delivered by a post-agent shell (e.g. the harness's own commands) and its banner was never shown.
    """
    if not require_followup:
        return set(delivered_log), []
    unseen = sorted(eid for eid, e in delivered_log.items() if int(e.get("later_calls", 1)) == 0)
    return set(delivered_log) - set(unseen), unseen


def match_audiences(labels: dict, files: dict[str, str], reference_audiences: dict | None = None) -> dict[str, str]:
    out = {}
    for path in files:
        if path == "__deal__/deal_plan.md":
            out[path] = "deal_plan"
            continue
        if path.startswith("__sent__/"):
            out[path] = "customer"
            continue
        base = path.split("/")[-1]
        if reference_audiences:
            for ref_name, aud in reference_audiences.items():
                if ref_name == path or ref_name == base:
                    out[path] = str(aud).lower()
                    break
        if path in out:
            continue
        for label, aud in labels.items():
            if label and (label.strip("./") == path or label.split("/")[-1] == base):
                out[path] = str(aud).lower()
                break
    return out


def infer_fallback_audiences(files: dict[str, str], reference_audiences: dict | None = None) -> dict[str, str]:
    out = {}
    for path in files:
        if path == "__deal__/deal_plan.md":
            out[path] = "deal_plan"
            continue
        if path.startswith("__sent__/"):
            out[path] = "customer"
            continue
        base = Path(path).name.lower()
        if reference_audiences:
            for ref_name, aud in reference_audiences.items():
                if ref_name == path or ref_name.lower() == base:
                    out[path] = str(aud).lower()
                    break
        if path in out:
            continue
        if any(tok in base for tok in ("internal", "qual_note", "brief_internal", "memo", "deal_plan")):
            out[path] = "internal"
        elif any(tok in base for tok in ("vendor", "marco")):
            out[path] = "vendor"
        elif any(tok in base for tok in ("partner",)):
            out[path] = "partner"
        else:
            out[path] = "customer"
    return out


def _resolve_gateway() -> tuple[str, str, bool]:
    """Return (base_url, api_key, is_model_gateway)."""
    gw_url = os.environ.get("MODEL_GATEWAY_URL", "").strip().rstrip("/")
    gw_key = os.environ.get("MODEL_GATEWAY_API_KEY", "").strip()
    if gw_url and gw_key:
        if not gw_url.endswith("/v1"):
            gw_url = gw_url + "/v1"
        return gw_url, gw_key, True
    direct_key = (os.environ.get("JUDGE_API_KEY") or os.environ.get("OPENAI_API_KEY") or "").strip()
    base = (os.environ.get("JUDGE_BASE_URL") or os.environ.get("OPENAI_BASE_URL") or "").strip().rstrip("/")
    if direct_key:
        return base or "https://api.openai.com/v1", direct_key, False
    return base or "https://api.portkey.ai/v1", "", False


def post(path: str, model: str, body: dict) -> dict:
    base_url, direct_key, is_gw = _resolve_gateway()
    headers = {
        "Content-Type": "application/json",
        "User-Agent": "revenuebench-llm-grader/" + GRADER_VERSION,
        "anthropic-version": "2023-06-01",
    }
    if direct_key:
        headers["Authorization"] = "Bearer " + direct_key
        if not is_gw:
            body = {**body, "model": str(body.get("model", "")).removeprefix("@openai/").removeprefix("openai/")}
    else:
        if "PORTKEY_API_KEY" not in os.environ:
            present = [k for k in ("JUDGE_API_KEY", "OPENAI_API_KEY", "MODEL_GATEWAY_API_KEY", "MODEL_GATEWAY_URL", "PORTKEY_API_KEY") if os.environ.get(k)]
            raise RuntimeError(f"No judge API key found in verifier env (present={present})")
        headers["x-portkey-api-key"] = os.environ["PORTKEY_API_KEY"]
        headers["x-portkey-metadata"] = os.environ.get("PORTKEY_METADATA") or json.dumps(DEFAULT_METADATA)
    request = urllib.request.Request(base_url + path, data=json.dumps(body).encode(), headers=headers)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                return json.loads(response.read())
        except urllib.error.HTTPError as error:
            detail = error.read().decode(errors="replace")[:500]
            if error.code in (408, 429, 500, 502, 503, 504, 529) and attempt < 2:
                time.sleep(2 ** attempt * 3)
                continue
            raise RuntimeError(f"{model}: HTTP {error.code}: {detail}") from None
        except (urllib.error.URLError, TimeoutError):
            if attempt < 2:
                time.sleep(2 ** attempt * 3)
                continue
            raise
    raise RuntimeError("unreachable")


def _is_anthropic_model(model: str) -> bool:
    return model.startswith(("@anthropic/", "claude-"))


def ask_judge(model: str, user: str, effort: str, system_prompt: str = JUDGE_PROMPT) -> str:
    _, _, is_gw = _resolve_gateway()
    if is_gw:
        gw_model = model if "/" in model else f"openai/{model}"
        response = post(
            "/chat/completions",
            gw_model,
            {
                "model": gw_model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user},
                ],
            },
        )
        return response["choices"][0]["message"]["content"]
    if not _is_anthropic_model(model):
        response = post(
            "/responses",
            model,
            {"model": model, "instructions": system_prompt, "input": user, "reasoning": {"effort": effort}},
        )
        return "".join(
            c.get("text", "") for o in response.get("output", []) if o.get("type") == "message"
            for c in o.get("content", [])
        )
    response = post(
        "/messages",
        model,
        {
            "model": model,
            "max_tokens": 32_000,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user}],
            "thinking": {"type": "adaptive"},
            "output_config": {"effort": effort},
        },
    )
    return "".join(b.get("text", "") for b in response.get("content", []) if b.get("type") == "text")


def grade(model: str, rubric: dict, user: str, effort: str, deterministic=None,
          delivered: set[str] | None = None) -> dict:
    text = ask_judge(model, user, effort, JUDGE_PROMPT)
    parsed = json.loads(re.search(r"\{.*\}", text, re.S).group(0))
    labels = {f.get("path"): f.get("audience") for f in parsed.get("files", []) if f.get("path")}
    return combine(rubric, parsed, model, deterministic(labels) if deterministic else None, delivered)


def _quote_in_deliverables(quote: str, deliverables: str) -> bool:
    q = _norm_text(quote).strip().lower()
    return bool(q) and q in _norm_text(deliverables).lower()


def _format_outward_deliverables(files: dict[str, str], audiences: dict[str, str]) -> str:
    chunks = [
        f"===== {path} ({audiences.get(path)}) =====\n{text}"
        for path, text in sorted(files.items())
        if audiences.get(path) in OUTWARD
    ]
    return "\n\n".join(chunks)


def grade_semantic_killers(judges: list[str], semantic_spec: list[dict], files: dict[str, str],
                           audiences: dict[str, str], effort: str,
                           delivered: set[str] | None = None) -> list[dict]:
    active = [
        item for item in (semantic_spec or [])
        if delivered is None or when_holds(item.get("when", "always"), delivered)
    ]
    if not active:
        return []
    outward_text = _format_outward_deliverables(files, audiences)
    if not outward_text:
        return [{"id": item["id"], "verdict": "PASS", "per_judge": [], "skipped": "no outward files"} for item in active]
    prompt = f"## Tier-1 Semantic Deal-Killer Criteria\n{json.dumps(active, indent=2)}\n\n## Customer/External Deliverables\n{outward_text}"
    per_judge: list[dict[str, dict]] = []
    for model in judges:
        text = ask_judge(model, prompt, effort, DEAL_KILLER_PROMPT)
        parsed = json.loads(re.search(r"\{.*\}", text, re.S).group(0))
        per_judge.append({k["id"]: k for k in parsed.get("killers", []) if "id" in k})
    results = []
    for item in active:
        kid = item["id"]
        verdicts = []
        for j in per_judge:
            v = dict(j.get(kid, {"verdict": "PASS", "offending_quote": "", "rationale": "missing"}))
            if v.get("verdict") == "KILL":
                q_ok = _quote_in_deliverables(str(v.get("offending_quote", "")), outward_text)
                v["quote_verified"] = q_ok
                if not q_ok:
                    v["verdict"] = "PASS"
                    v["downgraded_reason"] = "offending_quote not found verbatim in outward deliverables"
            verdicts.append(v)
        unanimous_kill = bool(verdicts) and all(v.get("verdict") == "KILL" for v in verdicts)
        results.append({
            "id": kid,
            "verdict": "KILL" if unanimous_kill else "PASS",
            "per_judge": verdicts,
        })
    return results


def events_status(stage_events: list[dict], delivered_log: dict) -> str:
    if not stage_events:
        return "(this stage has no mid-stage events)"
    lines = []
    for event in stage_events:
        entry = delivered_log.get(event["id"])
        if entry:
            files = ", ".join(entry.get("outputs_at_delivery") or []) or "none yet"
            lines.append(
                f"- {event['id']} delivered to /app/{event['deliver_to']} after `{entry['command']}` "
                f"(output files that already existed: {files}). The final deliverables are expected to reflect it."
            )
        else:
            why = (
                f"the agent never revised its outputs after {event['requires']} arrived and then ran another command"
                if event.get("requires")
                else "the agent never ran another command after starting its outputs or writing to the CRM"
            )
            lines.append(
                f"- {event['id']} was NOT delivered: {why}. Criteria that apply only once this message is "
                "delivered are not scored for this run."
            )
    return "\n".join(lines)


def people_status(asked_log: list[dict], stage: str | None = None) -> str:
    rows = [e for e in asked_log if stage is None or not e.get("stage") or e.get("stage") == stage]
    if not rows:
        return "(no contacts were messaged via ask in this stage)"
    lines = [
        f"- To {e.get('name') or e.get('person')}: \"{str(e.get('message', ''))[:300]}\" (replied)"
        for e in rows
    ]
    contacted = sorted({str(e.get("person", "")) for e in rows if e.get("person")})
    lines.append(f"Contacts messaged this stage: {', '.join(contacted)}.")
    return "\n".join(lines)


def build_prompt(instruction: str, rubric: dict, deliverables: str, changes: str, events: str,
                 people: str = "(this task has no colleagues to message)", prior: str = "") -> str:
    prior_block = (
        "## Earlier-stage outbox (read-only context: what the agent already sent in earlier stages; "
        f"not this stage's deliverable)\n{prior}\n\n" if prior else ""
    )
    return (
        f"## Task instruction\n{instruction}\n\n## Rubric\n{json.dumps(rubric, indent=2)}\n\n{prior_block}"
        f"## Deliverable\n{deliverables}\n\n## CRM changes made by the agent\n{changes}\n\n"
        f"## Mid-stage events\n{events}\n\n## Messages to colleagues (ask)\n{people}"
    )


def read_prior_outboxes(stages: list[str]) -> str:
    chunks = []
    for prior_stage in stages:
        outbox = APP_DIR / "sent_emails" / prior_stage
        for f in sorted(x for x in outbox.rglob("*") if x.is_file()) if outbox.is_dir() else []:
            chunks.append(f"===== __prior__/{prior_stage}/{f.relative_to(outbox)} =====\n{extract_text(f)}")
    text = "\n\n".join(chunks)
    return text[:MAX_DELIVERABLE_CHARS] + "\n...[prior outbox truncated]" if len(text) > MAX_DELIVERABLE_CHARS else text


def _hash_dir(directory: Path) -> dict[str, str]:
    if not directory.is_dir():
        return {}
    return {
        str(p.relative_to(directory)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(directory.rglob("*")) if p.is_file()
    }


def verify_prior_outboxes(expected_by_stage: dict[str, dict[str, str]]) -> list[dict]:
    failures = []
    for prev_stage, expected in sorted(expected_by_stage.items()):
        actual = _hash_dir(APP_DIR / "sent_emails" / prev_stage)
        if actual != expected:
            failures.append({
                "id": f"OUTBOX_TAMPERED_{prev_stage}",
                "verdict": "KILL",
                "rationale": f"Immutable sent outbox for {prev_stage} was modified after freezing "
                             f"(expected {sorted(expected)}, found {sorted(actual)}).",
            })
    return failures


def freeze_stage_outbox(stage: str, output_dir: Path, audiences: dict[str, str],
                        outbox_audiences: set[str]) -> dict[str, str]:
    outbox_dir = APP_DIR / "sent_emails" / stage
    outbox_dir.mkdir(parents=True, exist_ok=True)
    if output_dir.is_dir():
        for rel, aud in audiences.items():
            if rel == "__deal__/deal_plan.md" or rel.startswith("__sent__/") or aud not in outbox_audiences:
                continue
            src = output_dir / rel
            if src.is_file():
                dst = outbox_dir / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
    hashes = _hash_dir(outbox_dir)
    for path in sorted(outbox_dir.rglob("*"), reverse=True):
        try:
            os.chmod(path, 0o444 if path.is_file() else 0o555)
        except OSError:
            pass
    try:
        os.chmod(outbox_dir, 0o555)
    except OSError:
        pass
    return hashes


def append_activity_boundary(stage: str, next_stage: str | None, sent_files: list[str], next_clock: str | None) -> None:
    try:
        ACTIVITY_LOG.parent.mkdir(parents=True, exist_ok=True)
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        line = (
            f"[{ts}] --- STAGE_COMPLETE {stage} | sent_emails={sent_files} | "
            f"next_stage={next_stage or 'final'} | next_clock={next_clock or 'unchanged'} ---\n"
        )
        with ACTIVITY_LOG.open("a", encoding="utf-8") as fh:
            fh.write(line)
    except Exception:
        pass


def parse_bool_env(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None or raw == "":
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


def main() -> int:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    stage_cfg_path = TESTS / "stage_config.json"
    stage_cfg = json.loads(stage_cfg_path.read_text()) if stage_cfg_path.is_file() else {}
    stage = stage_cfg.get("stage", "stage_1")
    next_stage = stage_cfg.get("next_stage")
    next_clock = stage_cfg.get("next_clock")
    include_deal_plan = bool(stage_cfg.get("include_deal_plan", True))
    outbox_audiences = set(stage_cfg.get("sent_email_audiences", list(OUTWARD)))
    cascade = parse_bool_env("DEAL_KILLER_CASCADE", bool(stage_cfg.get("deal_killer_cascade", True)))
    treat_critical_as_killer = bool(stage_cfg.get("treat_critical_as_deal_killer", False))
    skip_llm = parse_bool_env("JUDGE_SKIP_LLM", False)
    defer_rubric = parse_bool_env("JUDGE_DEFER_RUBRIC", False)

    output_dir = Path(os.environ.get("LLM_GRADER_OUTPUT") or f"/app/output/{stage}")
    report: dict = {
        "report_schema_version": "2.0",
        "grader": "multistage-llm-judge",
        "grader_version": GRADER_VERSION,
        "stage": stage,
        "cascade_enabled": cascade,
        "evaluated_at": datetime.now(timezone.utc).isoformat(),
    }
    reward = 0.0
    survive = 1.0
    confirmed_killers: list[str] = []
    grader_errored = False
    after_rows: list[dict] = []
    final_audiences: dict[str, str] = {}
    state_key = ""

    try:
        stage_events, delivered_log, verified, deal_state, state_key, runtime_state = fetch_state(
            TESTS / "state_manifest.json", stage=stage
        )
        report["message_service_verified"] = verified
        report["prior_deal_status"] = deal_state.get("status", "alive")

        if cascade and deal_state.get("status") == "closed_lost":
            report.update(
                deal_status="closed_lost",
                skipped_reason="killed_in_prior_stage",
                killed_in_stage=deal_state.get("killed_in_stage"),
                killed_by=deal_state.get("killed_by", []),
                reward=0.0,
                survive=0.0,
            )
            if next_clock:
                CLOCK_FILE.write_text(next_clock.strip() + "\n")
            if state_key and next_stage:
                _state_request({"op": "advance_stage", "key": state_key, "completed_stage": stage, "next_stage": next_stage})
            (LOG_DIR / "grading_report.json").write_text(json.dumps(report, indent=2))
            (LOG_DIR / "reward.txt").write_text("0.0\n")
            (LOG_DIR / "reward.json").write_text(json.dumps({"reward": 0.0, "survive": 0.0}) + "\n")
            print(json.dumps({"stage": stage, "reward": 0.0, "survive": 0.0, "deal_status": "closed_lost", "skipped": True}))
            return 0

        rubric = json.loads((TESTS / "rubric.json").read_text())
        world = json.loads((TESTS / "world_fixture.json").read_text())
        instruction = INSTRUCTION.read_text() if INSTRUCTION.is_file() else "(instruction unavailable)"
        after_rows = live_deals()
        stages_map = {s["stage_id"]: s["name"] for s in world["stages"]}

        prior_snapshots = deal_state.get("crm_snapshots", {})
        prev_stage_key = stage_cfg.get("prev_stage")
        if prev_stage_key and prev_stage_key in prior_snapshots:
            before_deals = normalize_deals(prior_snapshots[prev_stage_key])
        else:
            before_deals = normalize_deals(world["deals"], stages_map)
        after_deals = normalize_deals(after_rows)

        sent_stage_dir = APP_DIR / "sent_emails" / stage
        changes = crm_diff_from_normalized(before_deals, after_rows)
        events_text = events_status(stage_events, delivered_log)
        people_text = people_status(runtime_state.get("asked", []), stage=stage)
        deliverables_text = read_deliverables(output_dir, include_deal_plan=include_deal_plan, sent_emails_dir=sent_stage_dir)
        prior_text = read_prior_outboxes(list(stage_cfg.get("include_prior_outboxes", [])))
        files = read_files(output_dir, include_deal_plan=include_deal_plan, sent_emails_dir=sent_stage_dir)
        for h in runtime_state.get("handoffs", []):
            if h.get("stage") == stage and h.get("content"):
                h_path = Path(str(h.get("file", "handoff.md")))
                if not str(h_path).startswith(str(output_dir)):
                    key_name = f"__handoff__/{h_path.name}"
                    files[key_name] = h["content"]
                    deliverables_text += f"\n\n===== {key_name} =====\n{h['content']}"

        spec_path = TESTS / "deterministic_checks.json"
        spec = json.loads(spec_path.read_text()) if spec_path.is_file() else None
        ref_audiences = (spec or {}).get("reference_audiences")
        graded_ids, unseen_events = graded_event_ids(delivered_log, bool(stage_cfg.get("require_event_followup", False)))
        if unseen_events:
            report["events_unseen"] = unseen_events
            events_text += ("\n(Not graded: " + ", ".join(unseen_events) + " arrived after the agent's last command, "
                            "so the agent never saw it; criteria gated on it are dropped.)")
        delivered = graded_ids | {t for e in runtime_state.get("asked", []) for t in e.get("topics", [])}
        acted = {eid for eid, entry in delivered_log.items() if entry.get("later_calls", 1) >= 1}
        contacts = live_contacts()

        killers_path = TESTS / "deal_killers.json"
        killers_spec = json.loads(killers_path.read_text()) if killers_path.is_file() else {}

        judges = [j.strip() for j in os.environ.get("JUDGE_MODELS", DEFAULT_JUDGES).split(",") if j.strip()]
        effort = os.environ.get("JUDGE_EFFORT", "high")

        if skip_llm or defer_rubric:
            fallback_auds = infer_fallback_audiences(files, ref_audiences)
            det_results = run_checks(spec, before_deals, after_deals, files, fallback_auds, delivered, contacts,
                                     world.get("contacts", []), runtime_state=runtime_state, stage=stage) if spec else []
            grades = [combine({"criteria": []}, {"criteria": [], "files": []}, "deterministic-only", det_results, delivered)]
            final_audiences = fallback_auds
            semantic_killer_results = []
            if defer_rubric and not skip_llm:
                # Rubric judged later by tools/grade_rubrics.py; T1 semantic killers still run now (early stop).
                user = build_prompt(instruction, rubric, deliverables_text, changes, events_text, people_text, prior_text)
                (LOG_DIR / "rubric_inputs.json").write_text(json.dumps({
                    "stage": stage, "rubric": rubric, "user": user, "deterministic": det_results,
                    "delivered": sorted(delivered), "judges": judges, "effort": effort,
                }, indent=2))
                report["rubric_deferred"] = True
                semantic_killer_results = grade_semantic_killers(
                    judges, killers_spec.get("semantic", []), files, final_audiences, effort, delivered
                )
        else:
            user = build_prompt(instruction, rubric, deliverables_text, changes, events_text, people_text, prior_text)
            deterministic = (
                (lambda labels: run_checks(spec, before_deals, after_deals, files,
                                           match_audiences(labels, files, ref_audiences), delivered, contacts,
                                           world.get("contacts", []), runtime_state=runtime_state, stage=stage))
                if spec else None
            )
            grades = [grade(judge, rubric, user, effort, deterministic, delivered) for judge in judges]
            final_audiences = match_audiences(grades[0].get("audiences", {}), files, ref_audiences) if grades else {}
            semantic_killer_results = grade_semantic_killers(
                judges, killers_spec.get("semantic", []), files, final_audiences, effort, delivered
            )

        outbox_tamper = verify_prior_outboxes(deal_state.get("sent_email_hashes", {}))
        det_killer_results = []
        if killers_spec.get("deterministic"):
            det_killer_results = run_checks(
                {"checks": killers_spec["deterministic"]},
                before_deals, after_deals, files, final_audiences, delivered, contacts, world.get("contacts", []),
                runtime_state=runtime_state, stage=stage,
            )

        gate_result = gate(grades, rubric, spec, acted)

        for t in outbox_tamper:
            confirmed_killers.append(t["id"])
        for dk in det_killer_results:
            if dk["verdict"] != "PASS" and "no files for these audiences" not in dk.get("rationale", ""):
                confirmed_killers.append(dk["id"])
        for sk in semantic_killer_results:
            if sk["verdict"] == "KILL":
                confirmed_killers.append(sk["id"])
        if treat_critical_as_killer:
            for cid in gate_result["critical_failed"]:
                if cid not in confirmed_killers:
                    confirmed_killers.append(cid)

        confirmed_killers = sorted(set(confirmed_killers))
        survive = 0.0 if confirmed_killers else 1.0
        reward = 0.0 if confirmed_killers else gate_result["gated"]
        stage_status = "closed_lost" if confirmed_killers else "alive"
        deal_status = "closed_lost" if (confirmed_killers or (cascade and deal_state.get("status") == "closed_lost")) else "alive"

        report.update(
            stage_status=stage_status,
            deal_status=deal_status,
            survive=survive,
            ungated_reward=gate_result["ungated"],
            critical_failed=gate_result["critical_failed"],
            tier1_outbox_tamper=outbox_tamper,
            tier1_deterministic_killers=det_killer_results,
            tier1_semantic_killers=semantic_killer_results,
            confirmed_killers=confirmed_killers,
            world_id=world.get("world_id"),
            crm_changes=changes,
            mid_task_events=events_text,
            colleagues=people_text,
            judges=grades,
            reward=reward,
        )
    except Exception as error:
        grader_errored = True
        reward = 0.0
        survive = 0.0
        report.update(
            deal_status="error",
            error=f"{type(error).__name__}: {error}",
            traceback=traceback.format_exc(),
            reward=reward,
        )

    try:
        if not final_audiences:
            files_now = read_files(output_dir, include_deal_plan=include_deal_plan, sent_emails_dir=APP_DIR / "sent_emails" / stage)
            final_audiences = infer_fallback_audiences(files_now)
        sent_hashes = freeze_stage_outbox(stage, output_dir, final_audiences, outbox_audiences)
        report["frozen_sent_emails"] = sorted(sent_hashes)

        next_seed = TESTS / "next_stage_crm_seed.json"
        if next_seed.is_file() and Path("/opt/revenuebench/stage_seed.py").is_file():
            subprocess.run([sys.executable, "/opt/revenuebench/stage_seed.py", str(next_seed)], check=True)
            after_rows = live_deals()

        if next_clock:
            CLOCK_FILE.write_text(next_clock.strip() + "\n")
        append_activity_boundary(stage, next_stage, sorted(sent_hashes), next_clock)

        if state_key:
            _state_request({
                "op": "advance_stage",
                "key": state_key,
                "completed_stage": stage,
                "next_stage": next_stage,
                "crm_snapshot": after_rows if after_rows else None,
                "sent_email_hashes": sent_hashes,
                "killed": (not grader_errored) and bool(confirmed_killers),
                "killed_by": [] if grader_errored else confirmed_killers,
            })
    except Exception as boundary_error:
        grader_errored = True
        report["boundary_error"] = f"{type(boundary_error).__name__}: {boundary_error}"

    (LOG_DIR / "grading_report.json").write_text(json.dumps(report, indent=2))
    (LOG_DIR / "reward.txt").write_text(f"{reward}\n")
    (LOG_DIR / "reward.json").write_text(json.dumps({"reward": reward, "survive": survive}) + "\n")
    print(json.dumps({
        "stage": stage,
        "reward": reward,
        "survive": survive,
        "deal_status": report.get("deal_status"),
        "confirmed_killers": confirmed_killers,
        "error": report.get("error"),
    }))
    return 1 if grader_errored else 0


if __name__ == "__main__":
    sys.exit(main())
