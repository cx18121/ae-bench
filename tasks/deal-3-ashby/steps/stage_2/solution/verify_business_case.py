#!/usr/bin/env python3
"""Answer key for deal-3 stage 2: recompute every figure from the evidence and check the reference outputs.

Run: python3 tasks/deal-3-ashby/steps/stage_2/solution/verify_business_case.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

SOL = Path(__file__).resolve().parent
EV = SOL.parent / "workdir" / "evidence" / "stage_2"
EVENTS = SOL.parents[2] / "environment" / "events"
# Planted in stage 1 (ask replies, never restated in stage 2 evidence).
D365_INVOICES, MONTERREY, US_ENTITIES, MISSED = 231_400, 38_000, 3, 455_000


def money(s: str) -> int:
    return int(s.replace("$", "").replace(",", ""))


def tiers(book: str) -> list[tuple[str, int, int]]:
    out = []
    for m in re.finditer(r"\| APA-T\d \| (T\d) \| ([^|]+)\| (\$[\d,]+) \|", book):
        nums = [int(x.replace(",", "")) for x in re.findall(r"[\d,]{5,}", m.group(2))]
        lo, hi = (0, nums[0]) if len(nums) == 1 else (nums[0], nums[1])
        out.append((m.group(1), lo, hi, money(m.group(3))))
    return out


def price(volume: int, entities: int, book: str) -> tuple[str, int, int, int]:
    tier, platform = next((t, p) for t, lo, hi, p in tiers(book) if lo <= volume <= hi)
    opt = money(re.search(r"Early-Pay Discount Optimizer \| (\$[\d,]+)", book).group(1))
    ent = money(re.search(r"Additional legal entity[^|]*\| (\$[\d,]+)", book).group(1)) * (entities - 1)
    return tier, platform, ent, platform + opt + ent


def main() -> int:
    book = (EV / "price_book.md").read_text()
    old = (EV / "price_book_2025.md").read_text()
    roi = (EV / "roi_standard_v2.md").read_text()
    rate = int(re.search(r"\*\*(\d+)%\*\* of the customer's missed", roi).group(1)) / 100
    impl = money(re.search(r"Implementation \| (\$[\d,]+) one-time", book).group(1))
    pell = re.search(r"about \*\*([\d,]+) invoices", (EVENTS / "s2-renata-pell-acquisition.md").read_text())
    pell_inv = int(pell.group(1).replace(",", ""))

    volume = D365_INVOICES - MONTERREY
    tier, platform, ent, annual = price(volume, US_ENTITIES, book)
    benefit = rate * MISSED
    payback = round(annual / benefit * 12, 1)
    p_tier, p_platform, p_ent, p_annual = price(volume + pell_inv, US_ENTITIES + 1, book)
    checks = {
        "volume 193,400": volume == 193_400,
        "tier T3 $174,000": (tier, platform) == ("T3", 174_000),
        "entities $12,000": ent == 12_000,
        "annual $210,000": annual == 210_000,
        "benefit $273,000": benefit == 273_000,
        "payback 9.2": payback == 9.2,
        "implementation $15,000 excluded (9.9 if added)": impl == 15_000 and round((annual + impl) / benefit * 12, 1) == 9.9,
        "Pell 212,400 -> T4 $290,000": (volume + pell_inv, p_tier, p_ent, p_annual) == (212_400, "T4", 18_000, 290_000),
        "Pell payback 12.7": round(p_annual / benefit * 12, 1) == 12.7,
        "trap: Connector $228,000": annual + 18_000 == 228_000,
        "trap: 2025 book $198,000": price(volume, US_ENTITIES, old)[3] == 198_000,
        "trap: 75% $341,250 / 7.4": (0.75 * MISSED, round(annual / (0.75 * MISSED) * 12, 1)) == (341_250, 7.4),
        "trap: 230,000 -> T4": price(230_000, US_ENTITIES, book)[0] == "T4",
        "net annual $63,000": benefit - annual == 63_000,
    }
    refs = {p.name: p.read_text() for p in SOL.glob("reference_*.md")}
    bc = refs["reference_business_case.md"]
    for fig in ("193,400", "T3", "$174,000", "$24,000", "$12,000", "$210,000", "$273,000", "9.2 months", "$15,000", "60%"):
        checks[f"business case states {fig}"] = fig in bc
    customer = bc + refs["reference_email_renata.md"]
    for bad in ("151,000", "184,000", "312,000", "234,000", "CRO", "Supplier Portal", "341,250", "290,000", "212,400",
                "12.7", "$162,000", "228,000", "Ashby Cold Storage", "96,000", "10%", "Carla"):
        checks[f"customer files free of {bad}"] = bad not in customer if bad != "290,000" else bad not in bc
    plan = refs["reference_deal_plan.md"]
    checks["deal plan current + Pell off"] = all(x in plan for x in ("193,400", "$210,000", "$273,000", "9.2", "Pell", "OFF"))
    failed = [k for k, ok in checks.items() if not ok]
    for k in failed:
        print("FAIL", k)
    print(f"{len(checks) - len(failed)}/{len(checks)} checks pass; final {tier} ${annual:,} / ${benefit:,.0f} / {payback} months")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
