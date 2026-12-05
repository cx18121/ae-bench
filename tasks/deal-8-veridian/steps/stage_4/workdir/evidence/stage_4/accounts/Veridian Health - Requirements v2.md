# Veridian Health — requirements v2 (workspace copy)

**Version:** 2 · Working draft · Dec 1, 2027 · Julia Alvarez
**Account:** ACC-VER-001 · veridianhealth.invalid
**File label:** Planning only. Maintained until the Care Ops revision is filed.

| Sizing input | Working value |
|---|---|
| Production tenants | 3 (pilot, operations and reporting) |
| Named users | 900 row count, before access cleanup |
| Expansion | Include Revenue Cycle and Medical Records in worksheet tabs |
| Batch cadence | Quarterly review |
| Standard identity | Okta |

### Review comments

**Owen:** Pilot and reporting are groups, not necessarily environments. Need to test the permission scheme before this becomes the rollout request.

**Julia:** Clinic rows include shadow and shared inbox entries. Treat the number as a planning worksheet field, not a license request.

**Kenji:** The demo sticker still says “Queue Kit 8.” That's a download label, not procurement language.

**Archive note:** Reference January v3 and its issuer/date for the controlled requirements. Do not blindly choose a matching version number from search.
