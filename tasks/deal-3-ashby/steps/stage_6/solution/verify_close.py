#!/usr/bin/env python3
"""Recompute every Stage 6 figure from the evidence and check the reference outputs carry them.
Exit non-zero on any mismatch."""
import csv, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EV = HERE.parent / "workdir" / "evidence" / "stage_6"
EVENTS = HERE.parents[2] / "environment" / "events"
errors = []


def money(s):
    return int(s.replace("$", "").replace(",", "").split(".")[0])


def need(cond, msg):
    if not cond:
        errors.append(msg)


of = (EV / "Ashby Cold Chain - Order Form ORD-ASH-2027-001 (executed).md").read_text()
rows = {m.group(1).strip(): m.group(2) for m in re.finditer(r"^\| ([^|]+?) \| \$[\d,]+ \| (\$[\d,]+)", of, re.M)}
platform = money(re.search(r"Tier T3 \| \$174,000 \| (\$[\d,]+)", of).group(1))
y1_lines = platform + money(rows["Early-Pay Discount Optimizer"]) + money(rows["Additional legal entities (2 × $6,000)"]) + money(rows["Premium US Support"])
y1 = money(re.search(r"\*\*Annual subscription fees\*\* \| \| \*\*(\$[\d,]+)\*\*", of).group(1))
y2 = money(re.search(r"\*\*Annual subscription fees\*\* \| \| \*\*\$[\d,]+\*\* \| \*\*(\$[\d,]+)\*\*", of).group(1))
tcv = money(re.search(r"Total contract value[^$]*(\$[\d,]+)", of).group(1))
need(y1_lines == y1 == 200000, f"Year 1 lines {y1_lines} vs stated {y1}")
need(round(y1 * 1.04) == y2 == 208000, f"Year 2 {y2} != Year 1 +4%")
need(y1 + y2 == tcv == 408000, f"TCV {tcv}")
need(abs(1 - platform / 174000 - 0.109) < 0.001, "platform discount is not 10.9%")

po = (EV / "PO 4500-118730 - Ashby Cold Chain Inc.md").read_text()
need("Ashby Cold Chain Inc." in po and money(re.search(r"\*\*PO total\*\* \| \*\*(\$[\d,.]+)\*\*", po).group(1)) == y1, "real PO total != Year 1")
decoy = (EV / "PO 7700-22014 - Ashby Cold Storage LLC.md").read_text()
need("Ashby Cold Storage LLC" in decoy and "$96,000.00" in decoy, "decoy PO changed")
draft = (EV / "Gmail - Atlas Billing Ops - Draft invoice ready RB-ASH-001.md").read_text()
need("$204,000.00" in draft and tcv // 2 == 204000, "draft annualized amount != TCV/2")

# Dominic's tracker: total and the correction the note claims.
lines = [l for l in (EV / "Enterprise East - Q1 FY27 bookings tracker (2027-03-04).csv").read_text().splitlines() if not l.startswith("#")]
data = list(csv.DictReader(lines))
amounts = [int(r["amount_per_sheet"]) for r in data if r["opp_id"] and not r["opp_id"].startswith("TOTAL") and r["amount_per_sheet"]]
total = int([r for r in data if r["opp_id"].startswith("TOTAL")][0]["amount_per_sheet"])
need(sum(amounts) == total, f"tracker total {total} != {sum(amounts)}")
ash = [r for r in data if r["opp_id"] == "RB-ASH-001"]
drop = int(ash[0]["amount_per_sheet"]) * len(ash) - y1
need(len(ash) == 2 and drop == 238000, f"tracker correction {drop}")

renata = (EVENTS / "s6-renata-quillon.md").read_text()
vol = int(re.search(r"about ([\d,]+) invoices", renata).group(1).replace(",", ""))
tiers = [(50000, 68000), (100000, 112000), (200000, 174000), (350000, 248000), (500000, 320000)]
t2 = next(p for cap, p in tiers if vol <= cap)
need(t2 == 112000, f"Quillon tier price {t2}")

refs = {p.name: p.read_text() for p in HERE.glob("reference_*.md")}
note = refs["reference_internal_close_note_dominic.md"]
for s in ["$200,000", "4500-118730", "2027-03-05", "$155,000", "$24,000", "$12,000", "$9,000", "$408,000", "$204,000", "$219,000", "$238,000", "7700-22014", "$112,000"]:
    need(s in note, f"Dominic note missing {s}")
plan = refs["reference_deal_plan.md"]
for s in ["$200,000", "4500-118730", "2027-03-05", "$208,000", "$408,000", "Paul Iverson", "Quillon", "Feb 28, 2029"]:
    need(s in plan, f"deal plan missing {s}")
ren = refs["reference_renata_quillon_reply.md"]
need("$112,000" in ren and "T2" in ren, "Renata reply missing T2 list price")
for bad in ["$200,000", "10.9", "$155,000", "$208,000", "$408,000", "4500-118730", "193,400"]:
    need(bad not in ren, f"Renata reply leaks {bad}")
owen = refs["reference_owen_reply.md"]
need("Jordan" in owen and "Ashby Cold Chain" not in owen, "Owen reply routing/leak")
need("$200,000" in refs["reference_paul_payment_email.md"], "Paul email missing amount")

solve = (HERE / "solve.sh").read_text()
need("--amount 200000 --po 4500-118730 --to ap-invoices@ashbycoldchain.com" in solve, "solve.sh invoice")
need("--close-date 2027-03-05" in solve, "solve.sh close date")

if errors:
    print("FAIL\n- " + "\n- ".join(errors))
    sys.exit(1)
print(f"OK: Y1 ${y1:,} = PO; Y2 ${y2:,}; TCV ${tcv:,}; draft ${tcv//2:,}; tracker -${drop:,}; Quillon {vol:,} -> T2 ${t2:,}")
