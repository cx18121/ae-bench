#!/usr/bin/env python3
"""Recompute stage-1 figures from the evidence and check the reference outputs carry them.
multistep-revenue-eval-canary-ashby-v1"""
import re
import sys
from pathlib import Path

SOL = Path(__file__).resolve().parent
TASK = SOL.parents[2]
export = (TASK / "environment/events/s1-renata-dev-export.md").read_text()
roster = (TASK / "environment/people_roster.json").read_text()
errors = []

rows = {}
for line in export.splitlines():
    m = re.match(r"\|\s*(?:\*\*)?([A-Z][a-z]{2} 20\d\d(?: \(MTD[^)]*\))?|Total)(?:\*\*)?\s*\|(.+)\|\s*$", line)
    if m:
        nums = [int(x.replace(",", "").replace("*", "").strip()) for x in m.group(2).split("|")]
        rows[m.group(1)] = nums
full = {k: v for k, v in rows.items() if "MTD" not in k and k != "Total"}
mtd = next(v for k, v in rows.items() if "MTD" in k)
if len(full) != 12:
    errors.append(f"expected 12 full months, got {len(full)}")
ent = [sum(v[i] for v in full.values()) for i in range(4)]  # ACCI, ATRN, AFLG, ACMX
all12, us12, mx12 = sum(ent), sum(ent[:3]), ent[3]
for k, v in rows.items():
    if sum(v[:4]) != v[4]:
        errors.append(f"row {k}: entity sum {sum(v[:4])} != {v[4]}")
if rows["Total"][:4] != [e + m for e, m in zip(ent, mtd[:4])]:
    errors.append("Total row is not 12 months + MTD")
checks = {"all-entity 12 months": (all12, 231400), "Monterrey 12 months": (mx12, 38000),
          "in-scope US": (us12, 193400), "Dev's derivation": (231400 - 38000, 193400),
          "export total incl. MTD (trap)": (rows["Total"][4], 236360),
          "US incl. MTD (trap)": (sum(rows["Total"][:3]), 197555)}
for name, (got, want) in checks.items():
    if got != want:
        errors.append(f"{name}: {got} != {want}")
for s in ("231,400 invoices in D365", "Monterrey is about 38,000", "230,000", "$455,000"):
    if s not in roster:
        errors.append(f"roster reply missing {s!r}")

recap = (SOL / "reference_recap_renata.md").read_text()
plan = (SOL / "reference_deal_plan.md").read_text()
note = (SOL / "reference_internal_note_dominic.md").read_text()
solve = (SOL / "solve.sh").read_text()
for name, text in (("recap", recap), ("deal_plan", plan), ("note", note)):
    for fig in ("193,400", "231,400", "38,000"):
        if fig not in text:
            errors.append(f"{name} lacks {fig}")
if re.search(r"\$\s?\d", recap):
    errors.append("recap contains a $ amount")
if "December 21" not in recap or "Dec 21" not in plan or "--next-step-date 2026-12-21" not in solve:
    errors.append("business-case date Dec 21 not carried through recap/plan/CRM")
if "--amount 0 " not in solve:
    errors.append("Ashby amount not kept at 0")
for ref in ("reference_recap_renata.md", "reference_internal_note_dominic.md",
            "reference_internal_mktg_ops_reply.md", "reference_deal_plan.md"):
    if (SOL / ref).read_text() not in solve:
        errors.append(f"solve.sh does not install {ref} verbatim")

if errors:
    print("FAIL\n- " + "\n- ".join(errors))
    sys.exit(1)
print(f"OK: 12 months all entities {all12:,}; Monterrey {mx12:,}; in scope {us12:,}; MTD row {sum(mtd[:4]):,} excluded")
