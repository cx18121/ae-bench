# Dispatch implementation file — three notes stitched from the deal channel

## Sep 20 — cutover discovery (internal)

Attended Jordan Ortega, Asha Bell, Taylor Reyes and Nikhil Batra. Dispatch exceptions currently
bounce from the terminal queues to a shared TMS screen. Jordan wants consistent triage by shift and
no duplicate callbacks to carriers. Asha wants standard read paths, no custom modifications during
cutover. Assumption in this note: Okta remains through go-live, verify against the identity project.
Early seller map calls Graham "sponsor" because he funds it; customer outcome owner not confirmed then.

## Oct 1 — configuration readout, non-production sample

Attended Dalia Lane, Jordan, Asha, Nikhil. Sample: 58 dispatchers, partial cohorts, not a licensed mix.
This separate dispatch instrumentation sample is not the freight-audit proof or the two invoice cohorts.

| Site | Active on exceptions in typical week | In sample | Readout |
|---|---:|---:|---|
| Joliet | 36 | 40 | Good shift lead uptake |
| Boise | 10 | 12 | Part-timers underrepresented |
| Dayton | 1 | 6 | Supervisors still doing triage in TMS |

Headline on the slide: **47/58 = 81.03%; should be fine on adoption**. Dashboard screenshot on the
same traffic: **11.3%** calculated from event rows; Dalia's operations view: **7.6%** using shipments.
Same traffic, no performance change between the views. A replayed tender with two alerts can
produce more than one row but it is one shipment. Configure the shipment object view before launch.
Dayton: Asha wants coaching for the dispatcher leads and enough context on the exception card to
work the item instead of hopping systems. Consider showing current reason, last tender and safe next
step; validate fields in the inbound feed, don't imply resolution codes will be pushed back.

## Oct 19 — SE working notes / test runbook margin

- Preload read-only schema, named identities, access test and a shipment-ID de-duplication QA check.
- Customer freeze is a gating dependency, not an excuse for an Atlas-caused miss. Log timestamp and owner.
- Sender used a provisional early-December freeze in a diagram. See Asha's written cutover date instead.
- PS bought remote admin blocks, not an onsite enablement day. Confirm delivery channel with Mira.
- Inbound events aren't confirmation of end-to-end acceptance; Asha must sign off the definition of live.
- Do not count Core-only analysts or login without an exception as EI adoption.

Notes owner: Nikhil Batra. Do not forward without removing internal annotations.
