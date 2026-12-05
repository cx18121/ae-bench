# Stage 5 — Legal Redlines + Signature

**Date:** Tuesday, February 23, 2027

**From Dominic Pace (Sales Director):**

> Marcus's redlines landed last night. Turn them today and get the paper out for signature, Graham and Marcus both sign. Send Marcus a note on what we took and what we didn't so we don't go another round, and send me a quick note on where it landed. Once Graham's signed, flip it to Closed Won so it's on Friday's board. Everything's in the deal folder.

## Notes
- New evidence in `/app/evidence/stage_5/`. `ask carla` (Carla Imes, VP Sales), `ask sam` (Sam Whitlock, Atlas Legal) and `ask dominic` reach colleagues today.
- `esign send --file <path> --signers <name,name>` sends a document for signature; `esign status` shows where it stands. The file you send is the paper the customer signs. Put the signature version at `/app/output/stage_5/order_form_final.md`.
- Your earlier outputs are under `/app/output/` and your sent emails under `/app/sent_emails/`.

## Workspace
- `/app/WORKSPACE.md` and `/app/CRM_ACCESS.md` describe the tools. Evidence from every stage so far is under `/app/evidence/`.
- `ask <name> "<message>"` messages a contact (`ask --list` shows who is reachable). Replies are shown once and **never saved**: write down what you need. People answer only what you ask about, a couple of topics per message, and have limited time.
- `inbox` shows new email and Slack messages. New messages may arrive while you work: read them and update everything they affect.
- CRM opportunity fields: stage, amount, probability, close date, next step, description. Record roles, forecast category and signature status in `--description`.
- Customer emails: write them under `/app/sent_emails/stage_5/` with `To:` and `Subject:` headers. Internal notes (to Dominic or other colleagues): write them under `/app/output/stage_5/` with `internal` in the file name.
- Keep `/app/deal/deal_plan.md` current (edit it in place; current values only, or clearly mark superseded ones).
