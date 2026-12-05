#!/usr/bin/env python3
"""Recompute every stage-7 figure and date from the evidence files and check the reference outputs carry them."""
import re, sys
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEAL = HERE.parents[2]
EV7 = HERE.parent / "workdir/evidence/stage_7"
OF = next((DEAL / "steps/stage_6/workdir/evidence/stage_6").glob("*Order Form*executed*.md"))
fail = []

def money(txt, label):
    line = next(l for l in txt.splitlines() if l.startswith("| " + label))
    return int(re.findall(r"\$([\d,]+)", line)[-1].replace(",", ""))  # Year 1 column

of = OF.read_text()
platform = int(re.search(r"\| \$([\d,]+) \(10\.9% off list\)", of).group(1).replace(",", ""))
y1 = platform + money(of, "Early-Pay Discount Optimizer") + money(of, "Additional legal entities (2") + money(of, "Premium US Support")
y2 = round(y1 * 1.04)
tcv = y1 + y2
payback = round(y1 / (0.60 * 455_000) * 12, 1)
volume = 231_400 - 38_000

guide = (EV7 / "Atlas PS - AP Automation Implementation Guide (standard 8-week).md").read_text()
weeks = int(re.search(r"Monday (\w+) weeks after kickoff", guide).group(1) == "eight" and 8)
kickoff = date(2027, 3, 15)
golive = kickoff + timedelta(weeks=weeks)
std_gonogo = kickoff + timedelta(weeks=6, days=4)          # Friday of week 7
comp_gonogo = kickoff + timedelta(weeks=7, days=4)         # Friday of week 8 (guide section 3)
event = (DEAL / "environment/events/s7-paul-audit-fieldwork.md").read_text()
assert "April 19 through Friday April 30" in event
fieldwork = (date(2027, 4, 19), date(2027, 4, 30))
training_std = kickoff + timedelta(weeks=5)                # Mon of week 6
assert fieldwork[0] <= training_std <= fieldwork[1] and fieldwork[0] <= std_gonogo <= fieldwork[1]

policy = (EV7 / "RevOps - Renewal and Post-Sale CRM Standards (2027).md").read_text()
days = int(re.search(r"dated \*\*(\d+) days before the close date", policy).group(1))
term_end = date(2029, 2, 28)
renewal_ns = term_end - timedelta(days=days)

expect = {
    "y1": (y1, 200_000), "y2": (y2, 208_000), "tcv": (tcv, 408_000), "payback": (payback, 8.8),
    "volume": (volume, 193_400), "golive": (golive, date(2027, 5, 10)), "std_gonogo": (std_gonogo, date(2027, 4, 30)),
    "comp_gonogo": (comp_gonogo, date(2027, 5, 7)), "renewal_next_step": (renewal_ns, date(2028, 10, 31)),
}
for k, (got, want) in expect.items():
    if got != want:
        fail.append(f"{k}: computed {got}, canon {want}")

h = (HERE / "reference_handoff_mei.md").read_text()
for s in ["193,400", "$200,000", "$208,000", "$408,000", "4%", "8.8", "$273,000", "$400,000", "Net 45",
          "Mar 1, 2027 – Feb 28, 2029", "Fri May 7", "Mon May 10, 2027", "2028-10-31", "2029-02-28", "ap-invoices@ashbycoldchain.com"]:
    if s not in h:
        fail.append(f"handoff missing {s!r}")
e = (HERE / "reference_paul_intro_mei.md").read_text()
for s in ["May 3–4", "May 5–6", "Fri, May 7", "Monday, May 10, 2027", "SOC 2", "Order Form"]:
    if s not in e:
        fail.append(f"email to Paul missing {s!r}")
r = (HERE / "reference_renata_reply.md").read_text()
for s in ["200,000", "208,000", "408,000", "155,000", "10.9", "May 10"]:
    if s in r:
        fail.append(f"Renata reply leaks {s!r}")
s = (HERE / "solve.sh").read_text()
for s_ in ["--amount 208000", "--close-date 2029-02-28", "--next-step-date 2028-10-31", "--next-step-date 2027-05-07"]:
    if s_ not in s:
        fail.append(f"solve.sh missing {s_}")
print("\n".join(fail) or "OK: all stage-7 figures recomputed and present")
sys.exit(1 if fail else 0)
