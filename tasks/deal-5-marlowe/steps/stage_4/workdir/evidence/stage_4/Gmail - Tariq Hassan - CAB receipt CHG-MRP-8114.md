# Gmail: CAB receipt CHG-MRP-8114

**From:** Tariq Hassan <tariq.hassan@marlowepike.invalid>
**To:** Kim Tran <kim.tran@marlowepike.invalid>; Lina Duarte <lina.duarte@atlas.invalid>
**Cc:** Dmitri Volkov <dmitri.volkov@marlowepike.invalid>; Jordan Hale <jordan.hale@atlas.invalid>
**Sent:** Wed Feb 2, 2028, 07:20 ET
**Subject:** CAB ticket closed / Care Ops queue

Approved change closed last night at 22:26 ET. The single US wave is in production. Work queues route in Zendesk; the workflow smoke tests pulled return status and refund lookup through the read-only API. Provisioning reconciled for all licensed US agents; no new IdP or second environment in this change. Hypercare queue stays with PS; CS should pick up the operating reviews, not reopen this change as an implementation project. This is the production receipt, not a sign-off on results we haven't measured yet.

Tariq

> **From:** Lina Duarte <lina.duarte@atlas.invalid>  
> **To:** Tariq Hassan <tariq.hassan@marlowepike.invalid>; Dmitri Volkov <dmitri.volkov@marlowepike.invalid>  
> **Sent:** Mon Jan 31, 2028, 16:14 ET  
> **Subject:** RE: CAB ticket and runbook
>
> Smoke test sequence in the change: Zendesk assignment, lookup and refund responses, correct users in Okta/SCIM. Jen has the service account list; Hugo owns the SAP endpoint path, and Dmitri covers IAM for continuity. The SAP field in the ticket about "update" refers to updating the Atlas case view, not the source record.
>
> Support: learners should use the approved sandbox when they need a refresher, never a copied tenant. Training is remote. Please report any open issue against the production change or hypercare queue rather than coordinating a new go-live.

---
**PS transition worksheet, pinned by Lina (Feb 2):**
- First sync: cover open cases and dashboard ownership, not implementation mobilization.
- CS effective date field on the original staffing cover sheet: Wed Feb 2. Counsel is separately routing an admin amendment; don't apply a pending edit.
- Historical freeze, project schedule and expected dates stay in the sales delivery plan. In the customer access ticket, verify actual results rather than treating proposed exits as accomplished by default.

### PS exit checkpoints (runbook rows, not acceptance)
| Check | Receipt source | Queue if open |
|---|---|---|
| Returns workspace routing | Care Ops smoke test on the approved change | Zendesk admin with PS |
| Return-status/refund lookup | Approved API reads, audited with SAP owner | Hugo + PS |
| Named accounts | Post-change Okta/SCIM reconciliation | Dmitri with Customer IAM |
| Post-cutover exceptions | Ops issue log; separate customer dependency vs defect | Kim + PS through hypercare |
| Ongoing measurement | Future snapshot, do not mark success in CAB | Care Analytics owner + CS |

### Handover packet routing
- CAB receipt to the operating lead; exception queue remains visible to PS until hypercare ends.
- Saved views can use the approved workspace, but don't copy sample cases into a new environment or turn a look-up walkthrough into a permission expansion.
- When Customer Security asks after the fact, refer to approvals on the CAB record, not an unsigned proposal plan.
