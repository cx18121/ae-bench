# First shift debrief · Atlas / Kinloch dispatch

**Log:** peak-stub `kinloch-prod` · Sep 2, 2027 11:30 CT · follow-up, not a review of the forward order
**Present:** Jordan Ortega (Network Ops); Asha Bell (IT/TMS); Owen Strand (CSM); Nikhil Batra (SE)
**Recorder:** Owen; technical fields edited for distribution in project working group

### Walk-through, in run order

1. Display a staged inbound TMS event, match to terminal, confirm the relevant dispatcher can reach the correct queue. No returning edits to TMS from this view.
2. Compare the queue's site assignment to the operator board. Jordan asked not to treat two site labels as two licensed people; this screen groups loads, not named user assignments.
3. Hand off an exception after shift change. The old owner remains in the record while a new owner accepts it. This is the audit trace to demonstrate in a live controls question.
4. Reopen a closed item. The new event should not erase the original resolution timestamp. Jordan wants reopened cases kept visible in the investment readout.
5. Export the exceptions list in the terminal's existing reporting folder. Use redacted load identifiers in the working group. Finance can join the exported fields to billing totals separately.

### Ops readout (not financial proof)

**Jordan:** Boise is comfortable with routing. On Joliet we want to look at ownership changes on the night shift rather than lumping them all into one handling-time line.

**Owen:** The first-pass report doesn't distinguish an open case from a reopen once both are back on the board; the export history does. Let's use that for the controls discussion, not the dashboard headline.

**Asha:** Nothing here shows cause of resolution. “Event arrived” isn't “payment posted” and a dispatcher can still use the old tools while we validate. Validate each cutoff with Accounting before presenting a recapture.

### Follow-up parking lot

| Owner | Observation | What would close it |
|---|---|---|
| Jordan | Handoff can look like a duplicate line | Show terminal, owner change and source event ID |
| Owen | Report time vs dispatch event time differ | Pick one cutoff and label both timestamps in any notes |
| Nikhil | One test event was deliberately replayed | Leave the first attempt and retry visible in trace; don't count two shipments |
| Asha | One shift worked in parallel queue | Confirm exception replay and archive treatment before switching off tools |

Sep 17 hold remains a stub postlaunch review. Don't request new site launch or integration rights based on this note. Nobody authorized a forward-term rollout here.

### Troubleshooting detail for the audit demo

- Playback has a UTC timestamp; show the cutoff in site time before comparing a status to the billing day.
- If a queued replay comes in ahead of the original, keep the source sequence with both records.
- When an owner change and a resolution appear together, show which action actually changed the case and which rule reassigned it.
- The archived view is read-only. A controller can verify the trail without sharing live production access.

Open question: how much parallel work remains after the first billing cycle? Don't use the first shift as a run-rate answer.
