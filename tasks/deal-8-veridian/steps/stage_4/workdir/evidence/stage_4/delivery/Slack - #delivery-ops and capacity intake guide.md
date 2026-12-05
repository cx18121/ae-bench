# #delivery-ops · Jan queue digest and pinned intake guide

**Ines Duarte · Jan 3 10:05 CST**
New year sanity check: filter by last complete export before you're counting. Never add multiple snapshots of a batch. Same notes as December: Ready still includes reserved stock; Delivered can't be allocated again.

**Kenji Amsel · Jan 4 08:48 CST**
Took the training sign-ins out of the dummy tenant. That's not a change in production seat scope. Okta test mappings are still in the worksheet.

**Ines Duarte · Jan 5 12:21 CST**
Capacity requests this week: include account, use case/workflow, requested count if known and earliest/latest useful dates. Stop with “TBD” on count rather than guessing. We'll confirm after reserve reconciliation, usually one business day once the scope is clear.

**Ines Duarte · Jan 7 17:09 CST**
CW-16/17 still in development; the Jan 7 export moved both by a week from Dec 29. Dates on those rows are targets, not pipeline promises.

**Kenji Amsel · Jan 10 09:31 CST**
My screenshot is from the sample kit. That isn't the same as the customer's group list, and it's not a confirmation of staging availability.

**Ines Duarte · Jan 10 11:23 CST**
If you get a count from Procurement, please send it with the workflow split. A quote isn't a reservation.

---

## Pinned: Capacity request and lifecycle

1. Identify the product track and workflows from the current account file.
2. Model optional and base independently. Base setup is booked against its separate rollout workstream.
3. Ready = cleared checks, may be allocated. QA = targeting clearance; get a schedule owner. In development = planning dates; dates may move. Delivered = historical only.
4. Match executed reserves. If no mix specified, work with bounds. A provisional “first on top” assumption is not capacity.
5. Ask for feasible optional cadence after sizing; a known potential count is not a commitment. An allocation request isn't accepted until Ops responds in writing.
6. Only send customers a generic confirmation plan before capacity is cleared. Don't quote another account's hold, date, domain mix, or any aggregation from the capacity queue.

### Archive excerpts

- Dec queue digest: watch stale export links copied into calendar events after nightly job ran.
- Prior enablement: early reporting-pilot tracker isn't a subscription-capacity view; check track before selecting a pool.
- Workspace onboarding: initial groups, feed and staging owner needed before an activation date is firm. Keep user lists inside the approved secure intake.
