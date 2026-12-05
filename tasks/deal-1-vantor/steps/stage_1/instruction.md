# Stage 1 — Prospecting and First Conversation

**Date:** Wednesday, December 9, 2026

**From Dominic Pace (Sales Director):**

> Riley, three accounts in your territory came in off the AP webinar: Kestrel Corrugated, Halden Foods and Vantor Packaging. Reach out to each, find out who's actually interested, and get the CRM right. For anyone who's in, send a recap and start a deal plan in `/app/deal/deal_plan.md`.

## Notes
- Read `/app/WORKSPACE.md`, `/app/CRM_ACCESS.md`, and `/app/evidence/stage_1/account_list.md`.
- Reach out to each contact via `ask <name> "<message>"`. Remember `ask` replies are not saved automatically — record any facts you need in `/app/deal/deal_plan.md` or the CRM.
- Update the CRM via `crm-cli`:
  - Mark uninterested opps `Closed Lost` and record the loss reason in `--description`.
  - Move any interested opp to `Discovery` and record the champion and economic buyer / signer roles in `--description`.
- Send your recap email by writing it under `/app/sent_emails/stage_1/` with `To:` and `Subject:` headers.
