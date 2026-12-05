# SE implementation scoping — KFS dispatch

**Doc:** KFS-SE-0817 · **Nikhil Batra** · Tue Aug 17, 15:00 CT · Internal notes from walkthrough

| Location | As of walkthrough | Work if in scope |
|---|---|---|
| Joliet | Live on Core, production tenant | Expansion enablement and queue validation |
| Boise | Live on Core, production tenant | Expansion enablement and new-user onboarding |
| Norfolk | On legacy stack | Would need new-site SSO and event migration; on hold for decision |
| Aarhus | No production dispatch rollout | Separate residency check, tenant provisioning if eligible |

Asha's team has the inbound TMS feed staged in `kinloch-prod`; connector mapping tested with a replay file. First inbound feed included. Production verification is not yet complete; no two-way write-back scope. If the peak subscription and services papers are signed by Mon Aug 30, Asha/Nikhil can do identity and TMS production validation Tue Aug 31 and target Sep 1 for Joliet/Boise. Later signature or failed validation means readiness is at risk. No new site fits this activation path.

Worklist: revoke old Core assignments; inspect three inter-terminal login mappings with Jordan; validate exception event and queue sample end to end with Asha; capture a rollback owner. Training is targeted at named floor users and shift leads. Do not distribute employee CSVs in proposals.
