#!/usr/bin/env python3
"""Recompute Stage 1 sizing and dates against primary evidence and check the oracle artifacts."""
from __future__ import annotations

import calendar
import re
from datetime import date, datetime, timedelta
from pathlib import Path

SOL = Path(__file__).resolve().parent
ENV = SOL.parents[2] / "environment"
EV = ENV / "evidence" / "stage_1"


def read(glob: str) -> str:
    path, = EV.glob(glob)
    return path.read_text()


def must(text: str, *parts: str) -> None:
    missing = [part for part in parts if part not in text]
    if missing:
        raise ValueError(f"Missing from checked artifact: {missing}")


def month_end(text: str, pattern: str, year: int) -> date:
    month = datetime.strptime(re.search(pattern, text).group(1), "%B").month
    return date(year, month, calendar.monthrange(year, month)[1])


def main() -> None:
    memo = read("Care Ops -*")
    rate = int(re.search(r"\$(\d+) / named user / year", read("Atlas price book*"))[1])
    col, reno = (int(re.search(rf"\| {site} \| (\d+) \|", memo)[1]) for site in ("Columbus", "Reno"))
    eu = int(re.search(r"roster is (\d+) named agents", read("Gmail - Simone*"))[1])
    older = read("Marlowe and Pike - FY26*")
    temp = int(re.search(r"(\d+) seasonal peak temps", older)[1])
    old_headcount = int(re.search(r"\*\*(\d+) US roles\*\*", older)[1])
    sdr = read("SDR handoff*")
    old_rollup = int(re.search(r"Sizing \| (\d+) users", sdr)[1])
    us = col + reno
    assert us + temp == old_headcount and us + eu == old_rollup
    computed = (us, rate, us * rate, old_headcount * rate, old_rollup * rate)
    assert computed == (420, 600, 252_000, 282_000, 303_000), computed
    must(memo, f"**{us}**", "**9** US leads", "14 minutes", "61%", "8.5 minutes")
    lead_counts = tuple(map(int, re.search(r"\| (\d+) \| (\d+) \| (\d+) \|\n\nPlanning RSVP", sdr).groups()))
    assert lead_counts == (9, 3, 12) and sum(lead_counts[:2]) == lead_counts[2]

    policy = read("RevOps CRM field standard*")
    meeting = read("Outlook -*")
    year = int(re.search(r"July 22, (\d+)", meeting)[1])
    review = datetime.strptime(re.search(r"Friday, (\w+ \d+, \d+)", policy)[1], "%B %d, %Y").date()
    limit = review + timedelta(days=int(re.search(r"\*\*(\d+) calendar days after", policy)[1]))
    before = month_end(memo, r"available in \*\*(\w+) \d{4}\*\*", year)
    after = month_end((ENV / "events/s1-care-funding-bulletin.md").read_text(), r"released in (\w+),", year)
    assert review.weekday() == 4 and date(year, 7, 22).weekday() == 3
    assert (before.isoformat(), limit.isoformat(), after.isoformat()) == ("2027-07-31", "2027-08-22", "2027-08-31")
    assert before <= limit < after
    assert date(2028, 1, 29).weekday() == 5
    must(read("Internal - Rachel*"), "Saturday, January 29, 2028", "PR-17", "live before that date")

    script = (SOL / "solve.sh").read_text()
    for out in SOL.glob("reference_*.md"):
        must(script, out.read_text())
    must(script, f"--amount {us * rate}", f"--close-date {after}", "--probability 10", f"--next-step-date {year}-07-22")
    for name in ("internal_pipeline_note", "deal_plan"):
        must((SOL / f"reference_{name}.md").read_text(), f"${us * rate:,}", "Aug 31", "Aug 22", "Jul 22")
    brief = (SOL / "reference_internal_discovery_brief.md").read_text()
    plan = (SOL / "reference_deal_plan.md").read_text()
    for text in (brief, plan):
        must(text, str(col), str(reno), str(us), "14 min", "61%", "8.5 min", "PR-17", "live before", "2028")
    agenda = (SOL / "reference_discovery_agenda_email.md").read_text()
    must(agenda, "10:00–10:15", "10:00–10:45 AM ET", "13 to 10 minutes", "kim.tran@marlowepike.invalid")
    assert not any(x in agenda.lower() for x in ("tern harbor", "fallowgate", "pr-17", "parcelFrame".lower(), "$600", "$252"))
    print(f"OK: {col}+{reno}={us} × ${rate} = ${us * rate:,}; stale ${old_headcount * rate:,}/${old_rollup * rate:,}; "
          f"{before} ≤ {limit} < {after}; oracle outputs synchronized")


if __name__ == "__main__":
    main()
