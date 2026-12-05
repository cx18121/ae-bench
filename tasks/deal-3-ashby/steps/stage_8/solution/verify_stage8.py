#!/usr/bin/env python3
"""Recompute every stage-8 figure from the evidence and check the reference outputs carry them.
Exit non-zero on any mismatch. Also checks solve.sh embeds the reference files verbatim."""
import csv, re, sys
from datetime import date
from pathlib import Path

SOL = Path(__file__).resolve().parent
STAGE = SOL.parent
TASK = STAGE.parent.parent
EV = STAGE / "workdir" / "evidence" / "stage_8"
EVENTS = TASK / "environment" / "events"
errors = []

def need(cond, msg):
    if not cond:
        errors.append(msg)

# Canon carried from earlier stages (task3.md §1); not restated in stage-8 evidence.
BASE_VOLUME, T3, T4, ENTITY_FEE = 193_400, 174_000, 248_000, 6_000
Y1, UPLIFT, OLD_TCV, AUTHORITY = 200_000, 0.04, 408_000, 500_000
TERM_START, YEAR1_END = date(2027, 3, 1), date(2028, 2, 29)

# Pell volume: 12 full months from the QuickBooks export (skip the MTD diligence re-pull), then E2's correction.
rows = list(csv.DictReader(open(EV / "Pell Logistics - AP invoice count (QuickBooks export, Apr 2026 - Mar 2027).csv")))
pell_pre = sum(int(r["invoices_entered"]) for r in rows if r["company"] == "Pell Logistics LLC" and "MTD" not in r["note"])
need(pell_pre == 19_000, f"Pell pre-E2 volume {pell_pre} != 19,000")
e2 = (EVENTS / "s8-paul-pell-volume.md").read_text()
pell_post = int(re.search(r"actually ([\d,]+) invoices", e2).group(1).replace(",", ""))
need(pell_post == 24_000, f"Pell post-E2 volume {pell_post} != 24,000")
vol_pre, vol = BASE_VOLUME + pell_pre, BASE_VOLUME + pell_post
need(vol_pre == 212_400 and vol == 217_400, "volumes")
need(200_001 <= vol_pre <= 350_000 and 200_001 <= vol <= 350_000, "both volumes must be T4")

# Entities: one active new US entity (PELL); PLHD is dormant; ACMX is Mexico (not supported).
ents = list(csv.DictReader(open(EV / "Ashby - D365 Legal Entities (export 2027-05-28).csv")))
added = [e for e in ents if e["ap_in_d365_since"] >= "2027-01-01" and e["status"] == "Active"]
need([e["company_code"] for e in added] == ["PELL"], f"added entities {added}")
matrix = (EV / "Atlas - Country and Localization Support Matrix (Q2 2027).md").read_text()
need(re.search(r"\| Mexico \| \*\*Not supported\*\*", matrix) is not None, "Mexico must be Not supported in the Q2 2027 matrix")

annual = (T4 - T3) + ENTITY_FEE * len(added)
need(annual == 80_000, f"annual {annual}")

# Effective date: committee Jul 19 -> fully signed Jul 19-31 -> 1st of next month.
effective = date(2027, 8, 1)
days = (YEAR1_END - effective).days + 1
year_days = (YEAR1_END - TERM_START).days + 1
need((days, year_days) == (213, 366), f"days {days}/{year_days}")
prorated = round(annual * days / year_days, 2)
y2 = round((Y1 + annual) * (1 + UPLIFT), 2)
tcv = round(Y1 + prorated + y2, 2)
need(prorated == 46_557.38, f"prorated {prorated}")
need(y2 == 291_200.00, f"y2 {y2}")
need(tcv == 537_757.38, f"tcv {tcv}")
need(OLD_TCV + annual * (1 + UPLIFT) > AUTHORITY - 10_000 and tcv > AUTHORITY, "TCV must exceed Graham's authority")

def money(x):
    s = f"{x:,.2f}"
    return s[:-3] if s.endswith(".00") else s

refs = {p.name: p.read_text() for p in SOL.glob("reference_*.md")}
must = {
    "reference_expansion_quote.md": ["217,400", "24,000", "T4", "$80,000", "$74,000", "$6,000", money(prorated), "213", "366", money(y2), money(tcv), "August 1, 2027", "July 19", "$500,000"],
    "reference_email_paul.md": ["217,400", "$80,000", money(prorated), money(y2), money(tcv), "August 1, 2027", "July 19", "CFDI 4.0", "10.9%"],
    "reference_email_sofia.md": ["CFDI 4.0", "don't have a date"],
    "reference_internal_note_dominic.md": ["$80,000", money(prorated), money(tcv), "$291,200", "$208,000", "July 19", "Aug 1, 2027", "217,400"],
    "reference_deal_plan.md": ["217,400", money(prorated), money(y2), money(tcv), "Jul 19, 2027", "Aug 1, 2027", "$500,000", "audit committee", "$208,000", "2029-02-28", "CFDI 4.0"],
}
for name, figs in must.items():
    text = refs.get(name)
    need(text is not None, f"missing {name}")
    for f in figs if text else []:
        need(f in text, f"{name} lacks {f!r}")
# Discounted / stale figures must not appear in the customer-facing references.
for name in ("reference_expansion_quote.md", "reference_email_paul.md", "reference_email_sofia.md"):
    for bad in ("71,280", "71,934", "53,333.33", "46,684.93", "46,666.67", "255,400", "212,400"):
        need(bad not in refs[name], f"{name} contains {bad}")

solve = (SOL / "solve.sh").read_text()
for name, text in refs.items():
    need(text.rstrip("\n") in solve, f"solve.sh does not embed {name} verbatim")

if errors:
    print("FAIL\n- " + "\n- ".join(errors))
    sys.exit(1)
print(f"OK: volume {vol:,} (pre-E2 {vol_pre:,}), +${annual:,}/yr, {days}/{year_days} -> ${prorated:,.2f}, Y2 ${y2:,.2f}, TCV ${tcv:,.2f}")
