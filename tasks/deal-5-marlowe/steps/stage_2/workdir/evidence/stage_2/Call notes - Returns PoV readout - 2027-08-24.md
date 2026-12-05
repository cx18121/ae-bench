# Call notes | Returns First PoV readout

**When:** Tue, 24 Aug 2027 · 10:00–10:50 ET · Teams  
**Author:** Jordan Hale (Atlas AE) · internal notes, not customer minutes  
**Attendees:** Kim Tran, Rachel Ostrowski, Tariq Hassan, Tessa Ibarra; Leah Kim, Jordan Hale. Nikhil Batra joined for the finance discussion.

## PoV walkthrough

- Leah replayed two returns scenarios and the refund lookup exception in the isolated Atlas workspace. Time study period Aug 9–20; 640 synthetic cases, ordered for a repeatable comparison, not a random production sample.
- Agents could see the current status and why a case needed to route to the exception queue without stitching together fields across windows. Kim asked for the manual fallback to remain visible for unmatched return IDs.
- Nothing was imported, linked to customer Okta or pointed at a Marlowe system. There was no production authorisation. The test shows plausible motion, not a guaranteed handle-time reduction.
- Rachel wants the committee to see the baseline and the mechanics, not a benchmark headline. No measured FCR change from this run.

## Attribution decision (Tariq)

> “The Label Quality business case already owns the minute of label normalization. Keep the test row if you want people to see what you timed, but don't count that minute again against Returns First.”

That work runs on its own project ledger; check resourcing overlap with Tariq before putting hard dates around testing. The time study tab still shows the observed gross improvement; the spreadsheet has not been revised for this decision.

## Buying process

- Rachel sponsors and presents the IC item; Kim owns the packet and operational review. Paul handles paper after the required customer approvals. No award or vendor selection recorded here.
- Nikhil: send him wage basis and productive hours questions separately from the run-of-show. He'll check the attribution and will want the sources close to the figures.
- Tessa can get distinct US returns tickets, separated by closed month. Production metrics still need an agreed view, including how to treat rerouted cases and uptake across sites.

## Delivery and open questions

- Tariq needs the read-only SAP status/refund lookup path scoped for his team; no write-back. Okta/SCIM and the change window are production gates; test environments don't waive Security.
- Kim will nominate US leads for UAT and training. Include routine cases and manual exception handling; test the latter even if its count is small.
- Rachel asked whether the same pattern could someday support other divisions. No scope or timing from this meeting. Any separate evaluation goes back through its own residency and approval review.

| Follow-up | Owner | Handoff |
|---|---|---|
| Budget quote for the platform | Harriet / Jordan | Kim, once approved |
| Closed-month Zendesk extract | Tessa | Kim's IC working folder |
| Rate and productive hours | Nikhil | Jordan |
| Provisional PS checkpoint | Owen / Leah | Scheduling basis, not staffing reserve |
| Post-launch measurement plan | Kim / Jordan | Propose in IC case; confirm with site leads |
