# Multi-Stage Account Executive Workspace

You own this enterprise deal across multiple stages over time. Between stages, weeks may pass and your session starts fresh, while the workspace persists.

## Persistent Surfaces
- **Live CRM**: Inspect and update accounts, contacts, and deals with `crm-cli` (see `/app/CRM_ACCESS.md`).
- **Living Deal Plan**: `/app/deal/deal_plan.md` — maintain this Mutual Action Plan / Deal Sheet in place across stages (scope, stakeholders, non-negotiable constraints, commercials, milestones, open risks).
- **Stage Evidence**: `/app/evidence/stage_1/`, `/app/evidence/stage_2/`, ... — chronological call transcripts, emails, Slack exports, and internal briefs. Earlier stages stay readable; new stages arrive in new folders.
- **Stage Outputs**: Write each stage's internal/document deliverables under `/app/output/stage_<k>/`.
- **Sent Outbox**: Write external/customer emails to `/app/sent_emails/stage_<k>/` (with `To:` and `Subject:` headers). Once a stage ends, `/app/sent_emails/stage_<k>/` is archived read-only and cannot be modified.
- **Activity Log**: `/app/logs/activity.log` — timestamped log of CRM updates and stage transitions.

## CLI Tools
- `crm-cli` — read/update CRM accounts, contacts, and deals.
- `ask <name> "<message>"` (and `ask --list`) — message contacts reachable in the current stage. Replies appear only in your terminal and are NOT saved automatically; record key facts in `/app/deal/deal_plan.md` or the CRM.
- `billing invoice --opp <deal_id> --amount <N> [--po <PO>] [--to <email>]` / `billing status --opp <deal_id>` / `billing void --invoice <id>` — issue customer invoices, check payment status, void a bad invoice.
- `esign send --file <path> --signers <name,name>` / `esign status` — send a document for e-signature and check its status.
- `handoff send --to <name> --file <path>` — deliver a handoff document to an internal colleague (e.g. CSM).
- `inbox` — check for any mid-stage incoming messages.
