# Workflow Intelligence Platform — GA register, Central field excerpt

Owner: Product · published Jan 18, 2027 · release train `WIP-27.01`
Applies to Enterprise Finance Workflow. Use the status column, not a thumbnail or the description from a demo recording.

| Capability | Release state | Field note |
|---|---|---|
| Native SAP S/4HANA connector | GA | Map the customer's release and access requirements before designing the pilot. |
| Dispute routing and exceptions queue | GA | Teams can define queues, assign an owner and track handoffs. |
| SAP source-document linking | GA | References source documents already in SAP; linking is not handwriting extraction. |
| Audit trail | GA | Shows assignment and action history. |
| Handwritten proof-of-delivery extraction | **Beta — not production-supported** | No production commitment; follow up with SE on the use case. |
| Document AI | Separate intake-only SKU | Intake is not a substitute for exception ownership/routing. |

### Internal field notes
- A file can be linked for review even when automated reading of its contents is not in scope.
- A field list is necessary to give a substantive integration answer; a generic S/4 screenshot is not a design.
- Inspect requirements before giving examples of permissions, write-back or test environments.
- The booth demo was recorded against sample data. A working screen is not release evidence.
- Catalog labels on workshop notes are routing labels, not examples of what was sold.
- Refer to the release register by its date when checking status with the SE.

### Change log
| Published | Change |
|---|---|
| Jan 11 | Clarified what a source-document link does. |
| Jan 18 | Added column labels to separate release status from field notes. |
