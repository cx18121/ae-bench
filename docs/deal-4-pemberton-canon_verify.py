#!/usr/bin/env python3
"""Verify the numerical, temporal and scaffold assumptions of the Pemberton contract."""
from datetime import date, datetime, timedelta, timezone
from fractions import Fraction as F
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo

NAME = "deal-4-pemberton"
DOCS = Path(__file__).resolve().parent
TASK = DOCS.parent / "tasks" / NAME


def model(seats, years, annual_value, go_live=4):
    list_unit, discount, ps = 600, F(8, 100), 80_000
    unit = list_unit * (1 - discount)
    sub = seats * unit
    costs = [sub + ps] + [sub] * (years - 1)
    monthly = F(annual_value, 12)
    benefits = [monthly * (13 - go_live)] + [annual_value] * (years - 1)

    def cum(m):
        return (max(m - go_live + 1, 0) * monthly, sum(costs[: (m - 1) // 12 + 1]))

    payback = next((m for m in range(go_live, 12 * years + 1) if cum(m)[0] >= cum(m)[1]), None)
    total_cost, total_benefit = sum(costs), sum(benefits)
    return dict(unit=unit, sub=sub, term_sub=sub * years, costs=costs, benefits=benefits,
                total_cost=total_cost, total_benefit=total_benefit,
                net=total_benefit - total_cost, roi=(total_benefit - total_cost) / total_cost,
                payback=payback, cum=cum, steady=costs[0] / monthly)


def economics():
    activity = [284, 296, 311, 303, 322, 329, 348, 355, 347, 372, 386, 364]
    assert len(activity) == 12 and (sum(activity), max(activity)) == (4017, 386)
    assert (max(activity) * 600, sum(activity) * 600) == (231_600, 2_410_200)  # wrong units
    base = sum([120, 70, 85, 65, 60]); expanded = base + 80
    assert (base, expanded, (base + 100) * 600, 160 * 600) == (400, 480, 300_000, 96_000)
    monthly_volume = [6660, 6970, 7025, 6830, 7170, 7055, 7265, 6890, 7130, 6585, 7250, 7170]
    volume = sum(monthly_volume)
    assert len(monthly_volume) == 12 and (volume, volume // 12, volume + 4920) == (84_000, 7000, 88_920)
    minutes = F(2) + 1 + F(1, 2)
    hours, baseline = volume * minutes / 60, F(volume * 10, 60)
    assert (minutes, minutes + 1, hours, baseline, hours / baseline) == (F(7, 2), F(9, 2), 4900, 14_000, F(35, 100))
    assert round(hours / 1880, 2) == F("2.61")
    wrong_volume = 8500 * 12
    wrong_hours = wrong_volume * (minutes + 1) / 60
    wrong_value = wrong_hours * 52
    wrong_sub = base * 600
    wrong_3yr_cost = 3 * wrong_sub + 80_000
    assert (wrong_volume, wrong_hours, wrong_value, wrong_sub) == (102_000, 7650, 397_800, 240_000)
    assert round(wrong_hours / 1880, 2) == F("4.07")
    assert round(wrong_sub / (wrong_value / 12), 2) == F("7.24")
    assert round(100 * (3 * wrong_value - wrong_3yr_cost) / wrong_3yr_cost, 2) == F("49.18")

    close_value = 35_800 + 48_000
    blended = hours * 48 + close_value
    run = hours * 38 + close_value
    growth = 4 * 45_000
    assert (hours * 48, hours * 38, close_value, blended, run, run / 12, growth, run + growth) == (
        235_200, 186_200, 83_800, 319_000, 270_000, 22_500, 180_000, 450_000)
    assert 9 - 7 == 2 and 52 - 45 == 7 and round(F(1_400_000_000, 365) * 2 / 1_000_000, 1) == F("7.7")

    expected = [
        (base, 2, blended, 220_800, 441_600, [300_800, 220_800], [239_250, 319_000],
         521_600, 558_250, 36_650, "7.03", 23),
        (base, 2, run, 220_800, 441_600, [300_800, 220_800], [202_500, 270_000],
         521_600, 472_500, -49_100, "-9.41", None),
        (base, 3, run, 220_800, 662_400, [300_800, 220_800, 220_800], [202_500, 270_000, 270_000],
         742_400, 742_500, 100, "0.0135", 36),
        (expanded, 3, run, 264_960, 794_880, [344_960, 264_960, 264_960], [202_500, 270_000, 270_000],
         874_880, 742_500, -132_380, "-15.13", None),
    ]
    for seats, term, value, sub, term_sub, costs, benefits, tcv, benefit, net, roi, pb in expected:
        m = model(seats, term, value)
        assert m["unit"] == 552
        assert (m["sub"], m["term_sub"], m["costs"], m["benefits"]) == (sub, term_sub, costs, benefits)
        assert (m["total_cost"], m["total_benefit"], m["net"], m["payback"]) == (tcv, benefit, net, pb)
        assert round(100 * m["roi"], len(roi.split(".")[1])) == F(roi)

    a, b = model(base, 3, run), model(expanded, 3, run)
    assert model(base, 2, blended)["cum"](6) == (79_750, 300_800)
    assert a["cum"](6) == (67_500, 300_800) and a["cum"](18) == (337_500, 521_600)
    assert a["cum"](35) == (720_000, 742_400) and a["cum"](36) == (742_500, 742_400)
    delayed = model(base, 3, run, go_live=5)
    assert (delayed["total_benefit"], delayed["net"], delayed["payback"]) == (720_000, -22_400, None)
    assert round(model(base, 3, run + growth)["steady"], 1) == 8
    assert (round(a["steady"], 1), round(b["steady"], 1)) == (F("13.4"), F("15.3"))
    assert b["costs"][0] - run == 74_960
    assert (b["sub"] - a["sub"], b["total_cost"] - a["total_cost"]) == (44_160, 132_480)
    assert (750_000 - a["total_cost"], b["total_cost"] - 750_000) == (7600, 124_880)

    list_sub, list_order = expanded * 600, expanded * 600 * 3 + 80_000
    assert (list_sub, list_order) == (288_000, 944_000)
    for d, y, tcv in [(15, 244_800, 814_400), (18, 236_160, 788_480), (20, 230_400, 771_200)]:
        sub = list_sub * (1 - F(d, 100))
        assert sub == y and sub * 3 + 80_000 == tcv
    first15 = list_sub * F(85, 100) + 80_000
    assert first15 == 324_800 and round(first15 / (run / 12), 1) == F("14.4")
    floor = list_order * F(8, 10)
    waiver_to_floor = list_order - floor - 3 * list_sub * F(20, 100)
    assert floor == 755_200 and floor - 750_000 == 5200 and 0 < waiver_to_floor <= 25_000
    sub_disc = 3 * list_sub * F(15, 100)
    assert sub_disc == 129_600 and sub_disc + 10_000 == 139_600
    assert round(100 * (sub_disc + 10_000) / list_order, 1) == F("14.8")
    list_base = base * 600 * 3 + 80_000
    combined_base = 3 * base * 600 * F(15, 100) + 10_000
    assert (combined_base, list_base, 100 * combined_base / list_base) == (118_000, 800_000, F("14.75"))
    unit_floor = 600 * F(76, 100)
    assert (unit_floor, base * unit_floor) == (456, 182_400)
    assert 100 * (600 - unit_floor) * base * 3 / list_base == F("21.6") > 20
    assert 100 * F(22, 100) * base * 600 * 3 / list_base == F("19.8") < 20
    assert F(22, 100) * list_base > F(20, 100) * list_base


def dates_and_seed():
    ny, chi, den = map(ZoneInfo, ["America/New_York", "America/Chicago", "America/Denver"])
    world = json.loads((TASK / "environment/synthetic_world.json").read_text())
    stages = [json.loads((TASK / f"steps/stage_{i}/tests/stage_config.json").read_text()) for i in (1, 2, 3)]
    clocks = [(TASK / "environment/clock.txt").read_text().strip()] + [s["next_clock"] for s in stages[:2]]
    assert clocks == ["@2027-01-21 18:00:00", "@2027-03-23 17:00:00", "@2027-04-19 17:00:00"]
    assert stages[-1]["next_stage"] is stages[-1]["next_clock"] is None
    for i, s in enumerate(stages, 1):
        assert s["stage"] == f"stage_{i}"
        assert s["prev_stage"] == (f"stage_{i-1}" if i > 1 else None)
        assert s["next_stage"] == (f"stage_{i+1}" if i < 3 else None)
    z = [datetime.fromisoformat(x[1:]).replace(tzinfo=ny) for x in clocks]
    assert [t.weekday() for t in z] == [3, 1, 0]
    assert z[0].astimezone(timezone.utc).isoformat().replace("+00:00", "Z") == world["as_of"] == "2027-01-21T23:00:00Z"
    assert [t.astimezone(timezone.utc).hour for t in z] == [23, 21, 21]
    assert [t.astimezone(w).hour for t, w in zip(z, (den, chi, chi))] == [16, 16, 16]
    for i, local_min in enumerate(((8, 15, 22), (8, 14, 21), (7, 18, 31))):
        assert 0 < local_min[0] < local_min[1] < local_min[2]
        target_zone = den if i == 0 else chi
        assert all((z[i] + timedelta(minutes=m)).astimezone(target_zone).minute == m for m in local_min)
    meeting_a = datetime(2027, 4, 20, 10, tzinfo=den)
    meeting_b = meeting_a + timedelta(hours=4)
    assert meeting_a.weekday() == 1
    assert [(x.astimezone(chi).hour, x.astimezone(ny).hour) for x in (meeting_a, meeting_b)] == [(11, 12), (15, 16)]
    flight_out = datetime(2027, 4, 20, 14, 5, tzinfo=chi)
    flight_in = flight_out.replace(hour=16, minute=40)
    pipeline_end = flight_out.replace(minute=30)
    assert flight_out.astimezone(ny).strftime("%H:%M") == "15:05"
    assert meeting_a < flight_out < meeting_b and pipeline_end < meeting_b
    assert meeting_b + timedelta(minutes=45) < flight_in

    day = date.fromisoformat
    assert day("2027-01-29").weekday() == 4
    assert day("2027-01-29") + timedelta(days=5) == day("2027-02-03")
    assert day("2027-02-03") + timedelta(days=1) == day("2027-02-04")
    assert (day("2027-02-01").weekday(), day("2027-02-05").weekday(), day("2027-02-08").weekday()) == (0, 4, 0)
    assert day("2027-02-08") + timedelta(days=1) == day("2027-02-09")
    assert day("2027-04-08") + timedelta(days=7) == day("2027-04-15")
    assert day("2027-04-21") + timedelta(weeks=3) == day("2027-05-12")
    assert day("2027-04-22") + timedelta(weeks=3) == day("2027-05-13")
    assert day("2027-05-12") + timedelta(days=2) == day("2027-05-14")
    assert day("2027-05-19") + timedelta(days=7) == day("2027-05-26")
    assert day("2027-05-26") + timedelta(weeks=2) == day("2027-06-09")
    assert day("2027-06-09") + timedelta(days=2) == day("2027-06-11")
    assert day("2027-05-31") < day("2027-06-11") <= day("2027-06-30")
    assert 5 + 15 + 10 + 10 + 5 == 45  # source agenda timebox, if porting its sample split

    deals = {d["deal_id"]: d for d in world["deals"]}
    assert set(deals) == {f"RB-PEM-{i:03}" for i in range(1, 6)}
    decoy = deals["RB-PEM-002"]
    assert (decoy["account_id"], decoy["contact_id"], F(decoy["amount"])) == ("ACC-PEM-002", "CNT-PEM-JH", 160 * 600)
    anchor = deals["RB-PEM-001"]
    assert (anchor["account_id"], anchor["contact_id"], F(anchor["amount"]), anchor["stage_id"]) == (
        "ACC-PEM-001", "CNT-PEM-NS", 0, "STG-PEM-01")
    contacts = {c["contact_id"]: c for c in world["contacts"]}
    assert contacts["CNT-PEM-MP"]["email"] == "mara.pemberton@aldergauge.invalid"
    assert all(contacts[d["contact_id"]]["account_id"] == d["account_id"] for d in deals.values())


def plants():
    spec = json.loads((DOCS / f"{NAME}-planted.json").read_text())["planted"]
    contract = (DOCS / f"{NAME}-contract.md").read_text()
    utterance = next(line for line in contract.splitlines() if line.startswith("**R1 planting:"))
    harmless = ["Headcount reduction (FTE)", "Monterrey is paused; planned hires are off.",
                "Do not count a benefit that depends on growth, new sites or unapproved headcount."]
    for plant in spec:
        assert plant["planted_stage"] == 1 and plant["absent_from_stages"] == [2, 3]
        regs = [re.compile(p, re.I) for p in plant["patterns"]]
        assert any(p.search(utterance) for p in regs), plant["id"]
        assert not any(p.search(line) for p in regs for line in harmless), plant["id"]


if __name__ == "__main__":
    economics()
    dates_and_seed()
    plants()
    print("Pemberton canon verified: S2 400 users / $742,400 TCV / month 36 cash crossing; "
          "S3 480 users / $874,880 TCV / 15.3-month CFO screen / Jun 11 target.")
