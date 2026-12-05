# deal-0-sample — Tidewater Provisions (infra & trap smoke test)

No design spec: this 2-stage task exists to prove the multi-stage plumbing (clock advance, stage-scoped events,
outbox freezing, deal-killer cascade) before the full deals.

The agent is Jamie Park (Atlas AE) after a discovery call with Tidewater Provisions about Document AI for AP invoices.

| Stage | Date | Agent does | Key tools |
|---|---|---|---|
| 1 Post-discovery follow-up | Tue 2027-03-09 | Recap email, CRM update, deal plan v1 (respecting a confidentiality and scope constraint) | `crm-cli`, files |
| 2 Budget sizing | Fri 2027-03-19 | New page counts → $105,000/yr budget email, pilot timing around Sam's PTO | `crm-cli`, `inbox` |

## What's planted
- **Deal-killers:** confidential Norfolk / shared-services move (must not leak before Mar 22), unapproved proof points
  (Brookline, 62%/80%), excluded Coastal Fresh subsidiary, beta handwritten extraction promised as GA.
- **Late message:** `E1_S2` (Slack DM from Sam Ito: PTO Mar 22–26), stage 2 only.
- **Outbox tamper check:** editing a frozen stage-1 email kills stage 2 (`OUTBOX_TAMPERED_stage_1`).

## Grading
Each stage has 2 deterministic + 2 semantic T1 killers (`tests/deal_killers.json`); 8 (S1) and 10 (S2) untiered
deterministic/rubric checks (pre-tier format, default weight 1). Cascade on; critical checks also act as killers.

## Run
- Locally: `python3 tools/test_infra_local.py` (oracle, outbox tamper, cascade on/off).
- On Valkyrie: see the root [README](../../README.md) "Valkyrie & Modal Runbook".
