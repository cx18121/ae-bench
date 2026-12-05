# Returns First | sample design scratch deck

*Slides export · July 27, 2027 · Columbus / Teams · Leah Kim*  
*Facilitator copy. No operating baseline signed off here. Discovery pre-read and briefing are linked in `Earlier work.md`.*

---

## Slide 1 — What we're doing today

1. Pick steps we can time in a safe sample.
2. Get Kim and Tariq comfortable with the scenario mix.
3. Separate measurement from production system access.
4. Agree who can pull the actual baseline for the packet.

Notes: we held discovery on July 22. Use Jordan's July work for the discussion framing. This session is about measurement design, not a second discovery or a vote on deployment.

---

## Slide 2 — Whiteboard, not a pull

| Metric | What got written down | How we got it |
|---|---|---|
| Typical returns month | ~17,000 | Peak queue staffing conversation |
| Returns handling | ~14 min | Kim's discovery figure; Analytics to reconcile |
| Non-returns handling | ~8.5 min | A queue mix check; not in this time study |
| Longest part of refund exceptions | Switching tools while the customer waits | Lead walkthrough |

Tessa took the volume follow-up: pull created US returns tickets for the last twelve **complete** periods. No export in this deck. Do not mix in other Customer Care queues to make the regression cleaner.

---

## Slide 3 — Time each step, not each screen

- Start the clock when an agent takes the case; stop at a ready disposition or routed exception.
- Measure status and refund lookup separately from Zendesk field updates.
- Keep a human in the loop for an exception, including cases where lookup doesn't resolve the reason for the request.
- Label cleanup appeared in the walkthrough. Log it separately: the portfolio team will decide where those minutes are owned.

Facilitator note: don't claim that returning an answer means the case was resolved on first contact. The PoV is timed on scripted cases, not a measurement of production FCR.

---

## Slide 4 — Test plan

| Input | Choice for this session |
|---|---|
| Example orders | Atlas fixtures only; synthetic IDs |
| Scenario mix | Routine return state + refund lookup + exceptions |
| Variation | Reroutes, missing attributes, duplicate queue entry |
| Observer | Leah and one lead per US site |
| Access | Isolated Atlas workspace; no customer connection or imported sample |

---

## Slide 5 — Deliverables, owners, handoffs

| Item | Owner | Action |
|---|---|---|
| Case set | Kim / Leah | Review scenario mix, then run in August |
| Coverage feedback | Tariq | Flag steps owned by another program at readout |
| Actual volumes | Tessa | Send closed-month export when July closes |
| Next approval gate | Rachel / Kim | Confirm who will sponsor and assemble IC packet |

Parked: pricing, project scheduling and tech access. Those are separate approvals. Samples are not authorization to touch Marlowe & Pike production.
