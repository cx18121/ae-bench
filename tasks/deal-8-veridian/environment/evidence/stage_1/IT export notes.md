# Care Coordination rollout export | extraction notes
Export source: Veridian identity directory joined to HR and the Home Care entitlement register.
Point-in-time user list for planning; counts in the mail thread came from the directory search.

| Column | Meaning |
|---|---|
| employee_id | HR number assigned to the employee |
| email | Primary address for this directory mailbox |
| display_name | Directory display name; not guaranteed unique |
| entity | Owning entity of the mailbox |
| department | Identity directory team label |
| status | Active or Inactive (disabled, pending deprovisioning) |
| atlas_direct_license | Y for an Atlas Home Care entitlement; blank for no recorded entitlement |

Lakeshore Clinics joined Veridian in 2026; mailbox migration is in progress. Users may see both legacy and new addresses during the cutover. Export files start with a metadata comment before the header. File order is not enrollment order.
