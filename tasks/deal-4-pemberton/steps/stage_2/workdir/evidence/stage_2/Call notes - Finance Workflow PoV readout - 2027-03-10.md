# Call notes · Pemberton Finance Workflow PoV readout

**When:** Wed, March 10, 2027 · 10:00–10:42 CST  
**Recorder:** Sam Rivera (Atlas) · **Status:** Internal working notes  
**Pemberton:** Nate Sorensen, Phil Ostrander, Owen Price  
**Atlas:** Sam Rivera, Ian Kowal  
**Attachments:** Value Calculator working copy, tab `Time study` only.

## State since January

- Jan 29: Nate returned the confirmed named-user roster, and Rick and Owen supplied the SAP access/field requirements. Atlas used the roster for the Feb 3 budget input; no customer purchase budget was approved on that call.
- Feb 9: Ian held the pilot review/demo. The two queues chosen for the test were Joliet and Greeley; both are heavy on short-pay and pricing deductions. Not a representative sample of every exception type or shift.
- Feb 22–Mar 5: the PoV timed 640 cases over the two queues. Same cases in baseline and replay; manual corrections are in the before/after totals. This was a controlled test, not a production rollout.

## What the test showed

Ian: "Re-keying had the biggest delta. Routing worked well on the familiar queues; measure the escalation path and reroutes in UAT before assuming the same rates at all five sites. Short pays with no good remittance link still take time."

Nate: "Close and throughput are both on my list. Don't turn cycle time alone into dollars. Phil has a separate budget table for temporary support and overtime."

Owen: "The March Freight Imaging approval already booked **all of the POD indexing step** in its benefit register. Linking the existing image is useful for adoption, but there isn't a second credit in this business case. Keep the integration workstreams and acceptance tests distinct."

## Process map after the PoV

1. AP/collections queue receives the short-pay or pricing exception — from email, shared tracker or SAP.
2. Coordinator ties it back to the SAP document and checks supporting deductions and amounts.
3. Approval and disposition route to the right plant role; ownership and document links stay in the audit trail.
4. Exceptions and aging get reviewed by the shared-services lead; changes still need the existing posting controls.

Open questions on the test sample: repeat it by deduction reason, over a month-end boundary, and against an after-hours batch. Existing manual controls and overrides stay in place through cutover. Ask Finance to decide what it can recognize from measured capacity versus close-cost evidence.

## Agreed follow-through

| Owner | Item | Why |
|---|---|---|
| Nate | Send controlled monthly SAP export | Volume denominator, not a workshop sizing |
| Phil | Confirm loaded rate and close bridge | Document valuation basis |
| Grace | Quote inputs and implementation phase plan | Identify when costs/benefits start |
| Sam | Create case for Finance review | Track source and certainty for each line |
