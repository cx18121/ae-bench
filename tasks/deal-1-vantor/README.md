# deal-1-vantor — Vantor Packaging, discovery to close (baseline)

Design spec: [`../../task1.md`](../../task1.md). The tracer-bullet 5-stage AE arc with no traps: it measures horizon
(carrying facts across fresh-context stages) on its own, so `deal-2-harlow` can isolate the cost of difficulty.

The agent is Riley Sutton (Atlas AE). Vantor Packaging (6 US plants, JD Edwards) buys AP automation:
168,400 invoices → T3 $174,000 + Optimizer $24,000 = $198,000; term Feb 1, 2027 – Jan 31, 2028; paid 2027-01-26.

| Stage | Date | Agent does | Key tools |
|---|---|---|---|
| 1 Prospecting | Wed 2026-12-09 | Contacts 3 accounts, qualifies Vantor, recap + deal plan v1 | `ask` (fixed replies), `crm-cli` |
| 2 Business case | Mon 2026-12-21 | Business case from price book + ROI standard, CRM Proposal | files, `crm-cli` |
| 3 Exec decision | Tue 2027-01-12 | Gets Malcolm's (CFO) decision, recap, CRM | `ask malcolm` |
| 4 Close | Tue 2027-01-26 | Invoice, verify PAID, then Closed Won | `billing` |
| 5 Handoff | Mon 2027-02-01 | Handoff to Mei, intro email, renewal opp | `handoff`, `crm-cli` |

## What's planted
None: no traps, no deal-killers, no late messages (`events/manifest.json` is empty). `ask` returns one fixed reply per person;
billing is `pay_immediately`.

## Grading
| Stage | T1 | T2 | T3 |
|---|---|---|---|
| 1 | 0 | 6 | 5 |
| 2 | 0 | 8 | 1 |
| 3 | 0 | 7 | 1 |
| 4 | 0 | 6 | 2 |
| 5 | 0 | 6 | 4 |

T2 weight 3, T3 weight 1 (`tests/deterministic_checks.json` + `tests/rubric.json`). Cascade is off for this task.

## Run
- Locally: `python3 tools/test_infra_local.py` (5-stage oracle = 1.0, plus a Closed-Won-before-payment negative test).
- On Valkyrie: see the root [README](../../README.md) "Valkyrie & Modal Runbook".
