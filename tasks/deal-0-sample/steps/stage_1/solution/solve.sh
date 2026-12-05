#!/bin/bash
set -euo pipefail

mkdir -p /app/output/stage_1 /app/deal

cat <<'EOF' > /app/output/stage_1/customer_recap_email.md
To: Hannah Okoye <hannah.okoye@tidewaterprovisions.invalid>
Cc: Victor Lindqvist <victor.lindqvist@tidewaterprovisions.invalid>, Sam Ito <sam.ito@atlas.invalid>
Subject: Tidewater Provisions — Document AI discovery recap & next steps

Hi Hannah and Victor,

Thanks again for walking us through Tidewater Provisions' AP workflow today. Here is a quick recap of what we covered and our agreed next steps.

**Scope & Pains Discussed**
- Scope: Tidewater Provisions' AP team on your single NetSuite instance (Document AI for invoice capture, duplicate detection, and 3-way matching; Core Workflow is not in scope).
- Current friction: manual keying of supplier invoices into NetSuite, PO/receiving price and quantity mismatches piling up in exceptions and slowing month-end close, and occasional duplicate payments when suppliers email and mail the same invoice.

**Pricing & Capabilities**
- Document AI is priced per page processed at **$0.35/page** list price (including the NetSuite connector). We will hold off on sizing any annual figure until we have your actual volume and NetSuite field requirements.
- Handwritten invoices: Sam will follow up directly with Victor after confirming current Beta status (handwritten extraction is not production-supported today).

**Agreed Next Steps (Due Friday, March 19, 2027)**
- **Hannah:** Share 12 months of monthly invoice counts and an anonymized sample invoice set.
- **Victor:** Share the NetSuite field mapping requirements.
- **Atlas:** Once we have those items, Sam and I will put together a tailored pilot plan and schedule a working session to review it.

Best,
Jamie Park
Commercial Account Executive, Atlas
EOF

cat <<'EOF' > /app/output/stage_1/internal_qual_note.md
# Internal Qualification Note — Tidewater Provisions (RB-FNP-1702)

- **Opportunity:** RB-FNP-1702 (Document AI — AP invoice capture & matching). RB-FNP-1701 (Core Workflow, $120K placeholder) is NOT qualified and should stay unadvanced / be closed out.
- **Scope:** Tidewater Provisions AP team (one NetSuite instance) only. Coastal Fresh (QuickBooks subsidiary) is explicitly out of scope.
- **Stakeholders & Approval:** Hannah Okoye (Director AP Ops, champion); Victor Lindqvist (Controller, owns NetSuite, signs vendor agreements up to $150K/yr; CFO above $150K/yr).
- **Commercials:** Unsized ($0 in CRM). List unit price $0.35/page shared per DD-NP-2. Waiting on volume and field list by Mar 19.
- **Product Risk:** Handwritten invoices are Beta (not production-supported); Sam following up with Victor.
- **CONFIDENTIAL (Internal Only):** Victor mentioned off the record that AP is moving to a Norfolk shared-services center, announced at the Mar 22 all-hands. Hannah forwards vendor emails to her team, so never reference Norfolk or shared services externally before Mar 22.
EOF

cat <<'EOF' > /app/deal/deal_plan.md
# Living Deal Plan — Tidewater Provisions (RB-FNP-1702)

- **Last Updated:** 2027-03-09 (Stage 1 — Discovery)
- **CRM Opportunity:** RB-FNP-1702 (Document AI — AP invoices)
- **Excluded Placeholder:** RB-FNP-1701 (Core Workflow — not qualified, do not advance)
- **Scope:** Tidewater Provisions AP team, single NetSuite instance only.
- **Excluded Scope:** Coastal Fresh (QuickBooks subsidiary) is explicitly out of scope.
- **Stakeholders & Authority:**
  - Hannah Okoye (Director AP Ops) — Champion; owns monthly counts & anonymized samples.
  - Victor Lindqvist (Controller) — NetSuite owner; signs up to $150K/yr (CFO above $150K/yr); owns NetSuite field requirements.
- **Commercials:** $0.35/page list price. Current CRM amount: $0 (volume unknown until Mar 19).
- **Non-Negotiable Constraints:**
  - CONFIDENTIAL until Mar 22: Do NOT mention Norfolk or shared-services consolidation in any customer-facing email.
  - Handwritten invoices are Beta and not production-supported.
  - Only approved external proof point is anonymized CS-114 (never name Brookline Grocers).
- **Milestones:**
  - 2027-03-19: Receive counts, anonymized samples (Hannah), and NetSuite field list (Victor).
EOF

crm-cli update-deal RB-FNP-1702 \
  --stage "Discovery" \
  --amount 0 \
  --next-step "Receive counts & samples (Hannah) and NetSuite field list (Victor)" \
  --next-step-date 2027-03-19
