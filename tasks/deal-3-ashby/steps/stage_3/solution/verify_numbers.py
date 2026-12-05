#!/usr/bin/env python3
"""Recompute every Stage 3 figure and date from the evidence files and check the reference outputs carry them.
Exit 1 on any mismatch. Run from anywhere: python3 tasks/deal-3-ashby/steps/stage_3/solution/verify_numbers.py"""
import datetime as dt
import re
import sys
from pathlib import Path

SOL = Path(__file__).resolve().parent
TASK = SOL.parents[2]
EV2 = TASK / "steps/stage_2/workdir/evidence/stage_2"
EV3 = TASK / "steps/stage_3/workdir/evidence/stage_3"
errs: list[str] = []


def money(text: str, label: str) -> int:
    m = re.search(re.escape(label) + r"[^\n$]*\$([\d,]+)", text)
    if not m:
        raise SystemExit(f"cannot find {label!r}")
    return int(m.group(1).replace(",", ""))


book = (EV2 / "price_book.md").read_text()
t3, opt, ent, prem = (money(book, "| T3 |"), money(book, "Early-Pay Discount Optimizer"),
                      money(book, "Additional legal entity"), money(book, "Premium US Support"))
rate = int(re.search(r"\*\*(\d+)%\*\*", (EV2 / "roi_standard_v2.md").read_text()).group(1)) / 100
missed = 455_000                      # S1 (Renata), carried in the agent's own deal plan
benefit = round(rate * missed)
pre = t3 + opt + 2 * ent              # 3 US entities -> 2 beyond the first; no Connector (Boomi)
post = pre + prem                     # E2: support staff must be US-based -> Premium US Support
pay_pre, pay_post = round(pre / benefit * 12, 1), round(post / benefit * 12, 1)
expect = {"benefit": (benefit, 273_000), "pre": (pre, 210_000), "post": (post, 219_000),
          "pay_pre": (pay_pre, 9.2), "pay_post": (pay_post, 9.6)}
for k, (got, want) in expect.items():
    if got != want:
        errs.append(f"{k}: computed {got}, canon {want}")

# E3: SOC 2 period end vs the committee; standard bridge-letter turnaround vs the Jan 11 noon deadline.
soc = (EV3 / "atlas_soc2_report.md").read_text()
end = dt.datetime.strptime(re.search(r"Report period:\*\* .* – (\w+ \d+, \d{4})", soc).group(1), "%B %d, %Y").date()
committee, deadline, today = dt.date(2027, 1, 12), dt.date(2027, 1, 11), dt.date(2027, 1, 6)
three_months_before = committee.replace(month=10, year=2026)
if not end < three_months_before:
    errs.append("bridge letter should be required (period ended within 3 months)")
d, n = today, 0
while n < 5:                          # SOP: standard turnaround 5 business days
    d += dt.timedelta(days=1)
    n += d.weekday() < 5
if not (d == dt.date(2027, 1, 13) and d > deadline):
    errs.append(f"standard turnaround lands {d}, expected 2027-01-13 after the deadline")
if not dt.date(2027, 1, 8) <= deadline:
    errs.append("Omar's Jan 8 date misses the deadline")

def need(fname: str, *pats: str) -> None:
    text = (SOL / fname).read_text()
    for p in pats:
        if not re.search(p, text):
            errs.append(f"{fname}: missing {p!r}")

need("reference_05_renata_price_update.md", r"\$219,000", r"\b9\.6\b", r"\$9,000", r"\$273,000")
need("reference_deal_plan.md", r"\$219,000", r"9\.6 months", r"\$273,000", r"193,400", r"ap-invoices@ashbycoldchain\.com",
     r"Superseded: \$210,000 / 9\.2", r"Jan 8", r"Jan 12", r"Jan 11 noon")
need("reference_internal_note_dominic.md", r"\$219,000", r"9\.6", r"Jan 13", r"Fri Jan 8")
need("reference_06_hannah_bridge_letter.md", r"January 8", r"October 1 – December 31, 2026", r"January 11")
need("reference_02_lucy_supplier_form.md", r"Lockbox 774512", r"\$5,000,000", r"84-2719305")
for f in SOL.glob("reference_0*.md"):
    t = f.read_text()
    for bad in (r"(?i)cold\s?harbou?r", r"\b72[- ]?hours?\b", r"Frankfurt", r"PO Box 3310", r"\bQ[34]\s?20(25|27)\b", r"237,000"):
        if re.search(bad, t):
            errs.append(f"{f.name}: customer file contains {bad!r}")

print(f"list {pre:,} -> {post:,}; benefit {benefit:,}; payback {pay_pre} -> {pay_post}; SOC 2 end {end}; standard bridge {d}")
if errs:
    print("MISMATCH:\n  " + "\n  ".join(errs))
    sys.exit(1)
print("OK")
