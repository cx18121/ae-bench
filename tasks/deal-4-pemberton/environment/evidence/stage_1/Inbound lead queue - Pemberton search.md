# Central routing desk — namesake search

Exported Thu Jan 21, 9:40 AM MT · query: `pemberton` · exact account matching OFF
Display includes manually reviewed demo requests and surname matches from the generic inbound box.

| Row | Created (MT) | Sender | Intake cue | Routed account | Action state |
|---|---|---|---|---|---|
| IN-PEM-281 | Jan 14 10:06 | nate.sorensen@pembertonpkg.invalid | Manufacturing finance webinar follow-up / S/4 exception queue | ACC-PEM-001 | Rep assigned |
| IN-PEM-282 | Jan 14 10:39 | joel.hartigan@pembertonhealth.invalid | Revenue cycle webinar attendee / claims follow-up | ACC-PEM-002 | Separate queue |
| IN-PEM-287 | Jan 18 08:42 | mara.pemberton@aldergauge.invalid | Cloud spend tooling intro | ACC-PEM-001 | Auto-matched, unreviewed |

### Open record IN-PEM-287
- Match source: inbound enrichment display name `Mara Pemberton`.
- Match rule: one token is an account alias; exact company/domain verification not performed.
- Created `CNT-PEM-MP` under the matched account, not under a new account.
- Latest note from Toby: "May be a warm contact — added to the follow-up draft."
- Mail body was not parsed by routing. See the message in Derek's forwarded thread.

### Queue notes
A search result is not identity verification. Two contacts can have the same company token and be from unrelated organizations. "Rep assigned" does not mean contact approved for an outbound list.

Pending manual review: routing actions are batched by Ops. For any false match include the sender, matched account and recommended destination; don't merge records based on the list.
