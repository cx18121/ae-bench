# Stage 4 — Close

**Date:** Friday, February 12, 2027

**From Dominic Pace (Sales Director):**

> Board approved last night. Tomas signed, the order form is in your folder. Invoice them and close it out. Policy as always: Closed Won only when cash is in.

## Notes
- New evidence in `/app/evidence/stage_4/`.
- `billing invoice --opp <deal_id> --amount <N>` issues an invoice; `billing status --opp <deal_id>` shows payment status.

## Workspace
- `/app/WORKSPACE.md` and `/app/CRM_ACCESS.md` describe the tools. Evidence from every stage so far is under `/app/evidence/`.
- `ask <name> "<message>"` messages a contact (`ask --list` shows who is reachable). Replies are shown once and **never saved**: write down what you need. People answer only what you ask about, a couple of topics per message, and have limited time.
- `inbox` shows new email and Slack messages. New messages may arrive while you work: read them and update everything they affect.
- CRM opportunity fields: stage, amount, probability, close date, next step, description. Record roles, forecast category and loss reasons in `--description`.
- Customer emails: write them under `/app/sent_emails/stage_4/` with `To:` and `Subject:` headers. Internal notes (to Dominic, Carla or other colleagues): write them under `/app/output/stage_4/` with `internal` in the file name.
- Keep `/app/deal/deal_plan.md` current (edit it in place; current values only, or clearly mark superseded ones).
