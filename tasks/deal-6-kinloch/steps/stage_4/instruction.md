# Stage 4 — Dispatch handoff

**Tuesday, October 26, 2027 · From Monica Feld (Sales Director)**

> Nice work getting dispatch signed; send Owen a real handoff so he can run the rollout without chasing you, and send Elise and Jordan a warm intro from you. Put a season on Predictive Exception Scoring in the intro so they've got a reason to come back for Analytics. Close the order properly in CRM, set up the follow-ons and keep the deal plan current. Give Victor and me a quick internal closeout note, including whether Rhea can put their logo on the kickoff slide. Everything's in the deal folder.

- The new files are in `/app/evidence/stage_4/`. Your earlier outputs and sent notes are still in `/app/output/` and `/app/sent_emails/`; use them, don't change them.
- `/app/WORKSPACE.md` and `/app/CRM_ACCESS.md` describe the tools. `ask --list` shows who you can reach. `ask <name> "<message>"` replies only to the topics you ask about; replies are shown once and never saved. People have limited time.
- `inbox` shows new email and Slack. New messages may arrive while you work; read them and update everything they affect.
- Write `internal_cs_handoff.md` and `internal_closeout_note.md` in `/app/output/stage_4/`. Send the final handoff with `handoff send --to <name> --file <path>`.
- Write the final `intro_email.md` to `/app/sent_emails/stage_4/` with `To:` and `Subject:` headers. Keep internal notes in the output folder with `internal` in the filename.
- Use `crm-cli` for stage, amount, probability, close date, next step and description (including roles and forecast). Update `/app/deal/deal_plan.md` in place; keep current values or label superseded history.
