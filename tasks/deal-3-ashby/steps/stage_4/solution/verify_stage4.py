#!/usr/bin/env python3
"""Recompute every Stage 4 figure from the evidence and check the reference outputs carry them.

Sources: S2 price book (T3, Optimizer, entity fee, implementation; falls back to canon if the S2
folder is absent), S4 Deal Desk Policy (authority bands, 30-day validity), Graham's ask replies
(budget, uplift, authority, from people_roster.json). Also checks solve.sh embeds each reference file
verbatim. Exit 1 on any mismatch.
"""
import json, re, sys
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK = HERE.parents[2]
EV4 = HERE.parent / "workdir" / "evidence" / "stage_4"
errors = []

def need(cond, msg):
    if not cond:
        errors.append(msg)

def money(s):
    return float(s.replace("$", "").replace(",", ""))

# Price book (S2) with canon fallback.
pb = {"T3": 174000, "optimizer": 24000, "entity": 6000, "support": 9000, "implementation": 15000}
pbf = next((p for p in (TASK / "steps" / "stage_2" / "workdir" / "evidence" / "stage_2").glob("*rice*ook*") if "2025" not in p.name), None) if (TASK / "steps" / "stage_2" / "workdir").exists() else None
if pbf:
    t = pbf.read_text()
    m = re.search(r"T3[^\n]*?\$([\d,]+)", t); m and pb.update(T3=money(m.group(1)))
    m = re.search(r"Optimizer[^\n]*?\$([\d,]+)", t); m and pb.update(optimizer=money(m.group(1)))
# Policy (S4).
pol = (EV4 / "Atlas Deal Desk Policy - FY27 (effective Jan 4, 2027).md").read_text()
director = float(re.search(r"Over 5%, up to (\d+)% \| Sales Director", pol).group(1))
vp = float(re.search(r"Over 10%, up to (\d+)% \| VP Sales", pol).group(1))
validity = int(re.search(r"valid for (\d+) days", pol).group(1))
# Graham's replies.
roster = json.loads((TASK / "environment" / "people_roster.json").read_text())["people"]
g = {t["id"]: t["reply"] for p in roster if p["id"] == "graham" and p.get("stage") == "stage_4" for t in p["topics"]}
budget = money(re.search(r"\$([\d,]+) all-in", g["s4_budget"]).group(1))
uplift = float(re.search(r"no more than (\d+)%", g["s4_term"]).group(1)) / 100
authority = money(re.search(r"up to \$([\d,]+)", g["s4_authority"]).group(1))
benefit = 0.60 * 455000  # S2 ROI standard v2 x missed discounts (carried, not restated in S4)

entities = 2 * pb["entity"]
addons = pb["optimizer"] + entities + pb["support"]
platform = budget - addons                      # 24 months: implementation waived
disc = (pb["T3"] - platform) / pb["T3"] * 100
y2 = budget * (1 + uplift)
tcv = budget + y2
payback = round(budget / benefit * 12, 1)
twelve_month_platform = budget - addons - pb["implementation"]
twelve_month_disc = (pb["T3"] - twelve_month_platform) / pb["T3"] * 100
at_director = pb["T3"] * (1 - director / 100) + addons
expiry = date(2027, 1, 21) + timedelta(days=validity)

need(platform == 155000, f"platform {platform}")
need(round(disc, 1) == 10.9 and director < disc <= vp, f"discount {disc:.2f}% not in VP band")
need(round(twelve_month_disc, 1) == 19.5 and twelve_month_disc > vp, f"12-month discount {twelve_month_disc:.2f}")
need(at_director == 201600 and at_director > budget, f"Director-limit year one {at_director}")
need(y2 == 208000 and tcv == 408000 and tcv <= authority, f"y2 {y2} tcv {tcv}")
need(payback == 8.8, f"payback {payback}")
need(expiry == date(2027, 2, 20), f"approval expiry {expiry}")

def has(name, *figs):
    t = (HERE / f"reference_{name}.md").read_text()
    for f in figs:
        need(f in t, f"reference_{name}.md missing {f!r}")
has("graham_recap", "$200,000", "$208,000", "$155,000", "10.9%", "$408,000", "8.8", "24-month", "Waived")
has("order_form_draft", "$200,000", "$208,000", "$408,000", "4%", "list price difference", "prorated daily", "Ashby Transport LLC")
has("internal_note_dominic", "$201,600", "19.5%", "Feb 20", "Best Case", "$408,000", "$500,000")
has("deal_plan", "$408,000", "8.8", "Jan 21, 2027", "Feb 20, 2027", "$500,000", "April 20", "July 19")
has("internal_approval_request_carla", "10.9%", "4%", "$200,000", "$208,000", "24 months")
solve = (HERE / "solve.sh").read_text()
for p in sorted(HERE.glob("reference_*.md")):
    need(p.read_text().rstrip("\n") in solve, f"solve.sh does not embed {p.name} verbatim")

print(f"platform ${platform:,.0f} ({disc:.2f}%), Y1 ${budget:,.0f}, Y2 ${y2:,.0f}, TCV ${tcv:,.0f}, payback {payback}, "
      f"12-month {twelve_month_disc:.2f}%, at 10% ${at_director:,.0f}, approval valid to {expiry}")
if errors:
    print("FAIL\n- " + "\n- ".join(errors)); sys.exit(1)
print("PASS")
