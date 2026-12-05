# Atlas product card | US care workflows

**Catalog slice:** Enterprise, Aug 2027 · **Use:** SE / AE claim check, not a proposal

| Capability | Availability for the modeled US workspace | Guardrail |
|---|---|---|
| Zendesk connector | GA | Customer Zendesk admins own credentials and tenant connection approvals |
| Atlas API | GA | Approved design is read-only status and refund lookup; no SAP write-back |
| Okta SSO / SCIM | GA | Named accounts; no connection before customer security approval |
| Native SAP S/4HANA connector | Beta | External phrasing: roadmap only, no dates, not part of current scope |
| Care Analytics module | Separate purchase | Not included; predictive returns scoring is roadmap only |

## Environment boundary

The synthetic demo uses only Atlas-generated order and refund records. Nothing about a PoV slot grants access to a customer tenant, sandbox, identity system or a sample of real customer data. No Amsterdam workforce or data in the US tenant, including pilot, sandbox or training. A future regional evaluation would need residency, new authority and a signed scope change; no date or estimate in this case.

## Unchanged design questions

A return-status lookup needs the right order and return IDs, error handling and a human fallback. Refund results are read-only. If a record isn't found or is awaiting an internal review, route the agent to the existing exception path. Finance should not assume refund-dollar recovery in this case; the only quantified benefit being tested is handling capacity.
