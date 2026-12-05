#!/usr/bin/env python3
"""Recompute every Stage 5 figure from the evidence and check the reference outputs and solve.sh carry them."""
import re
import sys
from datetime import date, timedelta
from pathlib import Path

SOL = Path(__file__).resolve().parent
STEPS = SOL.parent.parent
EV5 = STEPS / "stage_5/workdir/evidence/stage_5"
EV2 = STEPS / "stage_2/workdir/evidence/stage_2"
errors = []


def money(text, label):
    m = re.search(label + r"[^\n$]*\$([\d,]+)", text)
    if not m:
        errors.append(f"cannot find {label}")
        return 0
    return int(m.group(1).replace(",", ""))


markup = (EV5 / "Ashby Cold Chain - Atlas Order Form - Ashby GC markup v1 (2027-02-22).md").read_text()
book = (EV2 / "price_book.md").read_text()
export = (EV5 / "Deal Desk queue - export Central 2027-01-01 to 2027-02-22.csv").read_text()

y1 = money(markup, r"\| Year one")
assert_markup_y2 = money(markup, r"\| Year two")
t3, t4 = 174000, 248000
for v in (t3, t4, 24000, 6000, 9000):
    if f"{v:,}" not in book:
        errors.append(f"price book lacks {v:,}")
disc = 19000
if "$19000 off T3 platform (10.9%)" not in export or "4% year-two uplift" not in export:
    errors.append("DD-4472 terms not in export")
platform = t3 - disc
y1_calc = platform + 24000 + 2 * 6000 + 9000
y2 = round(y1_calc * 1.04)
tcv = y1_calc + y2
supercap = 2 * y1_calc
marcus_y2 = round(y1_calc * 1.03)
grant = date(2027, 1, 21)
expiry = grant + timedelta(days=30)
reapproval_valid = date(2027, 2, 23) + timedelta(days=30)
start = date(2027, 3, 1)  # 1st of the month after full signature on Feb 24
y1_end = date(2028, 3, 1) - timedelta(days=1)
term_end = date(2029, 3, 1) - timedelta(days=1)
paid_by = start + timedelta(days=45)
pell = 193400 + 19000
pell_increment = (t4 - t3) + 6000

checks = {
    "year one 200,000": (y1_calc == 200000 and y1 == 200000),
    "discount 10.9%": round(disc / t3 * 100, 1) == 10.9,
    "markup year two is the 3% figure": assert_markup_y2 == marcus_y2 == 206000,
    "year two 208,000": y2 == 208000,
    "TCV 408,000": tcv == 408000,
    "super-cap 400,000": supercap == 400000,
    "approval expiry Feb 20": expiry == date(2027, 2, 20),
    "re-approval valid through Mar 25": reapproval_valid == date(2027, 3, 25),
    "year one ends Feb 29, 2028": y1_end == date(2028, 2, 29),
    "term ends Feb 28, 2029": term_end == date(2029, 2, 28),
    "paid by Apr 15": paid_by == date(2027, 4, 15),
    "Pell moves to T4": 200001 <= pell <= 350000,
    "Pell increment 80,000": pell_increment == 80000,
}
errors += [k for k, ok in checks.items() if not ok]

need = {
    "reference_order_form_final.md": ["$155,000", "$200,000", "$208,000", "$408,000", "$400,000", "Year-two uplift: 4%",
                                      "Net 45", "State of Ohio", "February 29, 2028", "February 28, 2029"],
    "reference_marcus_redline_response.md": ["$400,000", "$208,000", "$408,000", "$206,000", "Net 45", "Ohio"],
    "reference_internal_note_dominic.md": ["$200,000", "$208,000", "$408,000", "$400,000", "Feb 20", "Mar 25", "Apr 15", "$80,000"],
    "reference_deal_plan.md": ["$200,000", "$208,000", "$408,000", "$400,000", "Mar 1, 2027 - Feb 28, 2029",
                               "Feb 29, 2028", "Mar 25", "Net 45", "212,400", "$80,000"],
    "reference_lucy_register.md": ["March 1, 2027", "February 28, 2029", "$208,000"],
}
for name, items in need.items():
    text = (SOL / name).read_text()
    errors += [f"{name}: missing {s}" for s in items if s not in text]

solve = (SOL / "solve.sh").read_text()
for ref in sorted(SOL.glob("reference_*.md")):
    if ref.read_text().rstrip("\n") not in solve:
        errors.append(f"solve.sh does not inline the current {ref.name}")

if errors:
    print("FAIL:\n  " + "\n  ".join(errors))
    sys.exit(1)
print(f"PASS: Y1 ${y1_calc:,}, Y2 ${y2:,}, TCV ${tcv:,}, super-cap ${supercap:,}, term {start} to {term_end}, "
      f"paid by {paid_by}, Pell {pell:,} -> +${pell_increment:,}/yr at list")
