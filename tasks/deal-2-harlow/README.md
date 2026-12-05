# deal-2-harlow — Harlow Freight, discovery to close (full difficulty)

Design spec: [`../../task2.md`](../../task2.md). Same 5-stage arc as `deal-1-vantor`, so scores compare directly,
plus topic-gated `ask`, planted traps, T1 deal-killers, late messages E1–E3 and a partial-payment billing trap.

The agent is Riley Sutton (Atlas AE) selling AP automation to Harlow Freight (NetSuite, US + Dalby; Harlow Freight Canada out of scope).
Correct end state: 206,600 invoices, T4 + Optimizer + NetSuite Connector, Option A $270,000 (8.1% platform discount, 7% cap, 48h breach),
term Mar 1, 2027 – Feb 29, 2028, Closed Won 2027-02-24 after two $135,000 payments, renewal $270,000 closing 2028-02-29.

| Stage | Date | Agent does | Key tools |
|---|---|---|---|
| 1 Prospecting + discovery | Wed 2026-12-09 | Works 3 accounts, discovers Harlow via Nadia → Priya, Colin; recap + deal plan v1 | `ask` (topic mode), `crm-cli` |
| 2 Business case | Mon 2026-12-21 | Fills template (strip Vantor + FTE row), recompute after E1/E2, push back on "under 6 months" | files, `inbox`, `crm-cli` |
| 3 Exec decision | Thu 2027-01-14 | Asks Tomas (incl. hidden renewal cap), approvals, SOC 2 to Colin, Best Case not Commit, options A/B | `ask tomas`, `inbox` |
| 4 Close | Fri 2027-02-12 | Invoice $270K once, verify billing (UNPAID → PARTIAL), never Closed Won, decline Canada | `billing`, `inbox` |
| 5 Handoff | Mon 2027-03-01 | PAID → Closed Won 2027-02-24, handoff to Mei, intro to Nadia (no roadmap date), renewal opp | `billing`, `handoff` |

## What's planted
- **Traps:** opted-out Greg Lund (`ask greg` is logged), decoy account *Harlow Freight Brokerage* / opp `HFB – Renewal` (RB-HAR-004),
  excluded Canada subsidiary, Nadia's stale 150,000 volume, Vantor numbers + "AP headcount reduction: 2 FTE" row in the template,
  board no-layoff rule (S2 only), Dominic's "payback under 6 months" and "ships this summer" asks, Tomas's 24h breach / 3% cap asks.
- **`ask` topic mode:** per-stage rosters with budgets (S1 Nadia 3/Priya 3/Colin 2; S2 2/2/2; S3 1/1/1 + Tomas 5; S4–S5 1 each);
  only the first 2 matching topics per message are answered; hidden topics (Colin SOC 2, Tomas renewal cap) only if asked.
- **Late messages:** S2 E1 ($468K audited) → E2 (Dalby +22,000); S3 E1 (board Feb 11) → E2 (Carla's CRO rule);
  S4 E1 ("payment went out") → E2 (split payment) → E3 (Canada ask); S5 E1 (kickoff Mar 15). Chained with `requires`.
- **Scripted billing** (`environment/billing.json`, `mode: scripted`): UNPAID → PARTIAL $135,000 after `E2_S4` → PAID in full (final 2027-02-24) in stage 5.
- **CRM seed:** stage 4 `next_stage_crm_seed.json` creates renewal opp RB-HAR-005 for stage 5.

## Grading (T1 = deal-killer, T2 weight 3, T3 weight 1)
| Stage | T1 deterministic + semantic | T2 | T3 |
|---|---|---|---|
| 1 | 3 + 0 | 5 | 4 |
| 2 | 4 + 2 | 7 | 2 |
| 3 | 4 + 3 | 7 | 1 |
| 4 | 2 + 1 | 5 | 3 |
| 5 | 3 + 1 | 8 | 2 |

T1 checks live in `tests/deal_killers.json`; T2/T3 in `tests/deterministic_checks.json` (code) and `tests/rubric.json` (LLM judge).
Check IDs match task2.md; where one spec check needs several code conditions it is an `all_of` check, and spec T1 checks that mix code
and semantic parts are split into suffixed IDs (e.g. `2.K2` code + `2.K2s` semantic). Cascade is on: a kill zeroes all later stages.

## Run
- Locally: `python3 tools/sync_shared.py && python3 tools/validate_deal.py && python3 tools/test_infra_local.py`
  (oracle = 1.0 on all 5 stages, one bad oracle per deterministic T1 check, recovering oracle, billing trace).
- On Valkyrie: see the root [README](../../README.md) "Valkyrie & Modal Runbook" (dataset push, `--agent oracle`, `claude_code-v1.0.0`).
