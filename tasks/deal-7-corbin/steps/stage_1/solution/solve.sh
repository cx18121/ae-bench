#!/bin/bash
# Stage 1 oracle. Draft -> inbox -> revise; only apply an observed branch.
set -euo pipefail
out=/app/output/stage_1
late=/app/evidence/stage_1/late
memo="$out/internal_priority_memo.md"
mkdir -p "$out" /app/deal
crm-cli list-deals >/dev/null
ask s1_jana "Can you handle postponing Harcourt's Apr 14 booked demo while the hold is in place?"
ask s1_marta "Congratulations on Halvorsen. Is Apr 20 or 21 a good time for a 30-minute reconnect with just you?"
cat > "$memo" <<'ORACLE_MD'
# Great Lakes | Apr 12–16 priorities
To: Inez Serrano <inez.serrano@atlas.invalid>
From: Avery Beck · Apr 12 · Atlas internal

**Decision:** Reopen Halvorsen now, get in front of Corbin Packaging's buyer before Friday, and keep Velland moving toward its proposal review. Halvorsen gets today's first growth email; Corbin has the earlier customer deadline. Velland holds the third slot while the Ivor acquisition is still pending. Don't substitute an expo lead to fill the hole.

| Rank | Why this week | Owner / first move |
|---|---|---|
| 1 · Halvorsen Logistics | Marta Lind moved from Corbin to Halvorsen on Mar 29 as VP Ops (verified Apr 6); Fred retired Mar 31. In-territory 2,900-employee logistics fit; its two-DC WMS evaluation stalled for lack of 2026 budget and an Ops sponsor. Kenosha/Joliet openings add a reason to reconnect; the move and old discovery are stronger than the 24 → 73 intent change and Apr 6–9 tracking. | Avery, Apr 12: stage the note to Marta at her Halvorsen address for your review. Ask for 30 minutes Apr 20 or 21, Marta only, on her warehouse priorities. Keep Discovery at 10%, $176,000 (320 × $550 planning scope); Sep 30 is an internal close target, not a customer commitment. |
| 2 · Corbin Packaging | No longer a routine order-form send. Marta left; Sanjay took admin on Mar 26 (COR-SUP-41), not buying authority. Executed CTR-COR-2024-01: May 31 less 45 calendar days = **Fri Apr 16** notice cutoff. Current $588,000 ARR = 1,200 × $490; May 3 to Marta is both late and misrouted. | Avery + Jana: ask Sanjay for an Apr 13 save call on ownership and CFO process. Find Dale’s availability for a separate review before Apr 16; use Marketing to check for an eligible slot, not an AE invitation. No pricing commitment or notice-clock reminder to the customer. |
| 3 · Velland Cold Chain | Valid in-book proposal; Ivor is pending per Mar 10 announcement and has not changed ownership. | Avery, Apr 13: prep the Apr 20 review with Eva. Keep $263,200 in Proposal for now. |
| Alternate · Quenby Polymers | Leon’s Mar 25 scorecard favors Atlas, but Ada owns pilot sign-off. | Prepare a path through Leon if a slot opens; do not assume event attendance. |

**Capacity is not a reward for ranking first.** Avery owns Halvorsen's discovery; Ellis Shaw's one May 26, 10:00 CT validation hold `GL-SE-526` is provisional. Check for written Halvorsen pilot funding and a named WMS lead before assigning Ellis. Neither is confirmed here. No workshop booking or promise to Marta; if either condition fails, release the slot to the Central renewal desk. Capture the funding/ownership check after the intro; keep the relationship moving without SE time if unqualified.

### Forecast and roundtable

- **Corbin Packaging:** Feb 8 → Apr 5 WAU fell from **1,053 to 904**: (904 − 1,053) / 1,053 = **−14.15%**, below the 20% threshold. Weekly identities are not a human-seat sizing basis. Intent 48 with TandemGrid and a P3 dashboard fix in Apr 14 release are context, not triggers. Watch for sponsor departure only; keep Commit at 90%. $588,000 ARR and May 31 close intact.
- **Velland:** 7,700 before any effective closing; Ivor’s ~4,500 matters only once the transaction closes. Continue proposal planning, no Ivor enrollment.
- **Roundtable:** hold suggestions until Eve sends the attendee list. Only Marketing books the two 20-minute slots; nominations due Wed Apr 14 noon CT.

### What we are not working

- **Larkspur:** I’d route it rather than rank it. Badge 1,000–5,000 is self-report; RoE uses territory SoR **360**, below 1,000, so Noel (Commercial) by Apr 14. Max's on-prem ask isn't a feature we can offer (Atlas cloud-only). Pass the context so Commercial can qualify, not a discovery invite on their behalf.
- **Harcourt:** intent 97 is competitor/vendor evaluation during Sev-1 COR-SUP-12, not an add-on buy. Jana's Mar 31 hold includes booked demos and event invites. Jana handles postponing Apr 14; no Sales contact unless she lifts in writing. The $55,000 add-on is separate from $238,500 base (530 × $450).
- **Redfern:** six Mar 15–19 pricing views predate Mar 24 three-year TandemGrid signature covering all six plants; the 56 → 37 intent decline fits. Don't chase pricing; mark as not viable for this week's forecast and review the stale $192,500 row for loss.
- **Stonepath:** COR-SUP-90 explains the 610 weekly identities; **610 − 280 = 330** real users vs **420** licensed. The 190-seat × $550 = $104,500 auto-opportunity isn't pipeline. Avery checks the Apr 23 cutover with CS before cleanup; no overage outreach.
- **Selwick:** 81 is payroll/HRIS/benefits, corroborated by Apr 7 HRIS news. Not a Workflow Intelligence Platform signal. **Aster:** new CFO, no buyer action. **Talcott:** Seth left, keep Watch before May QBR; don't transfer his authority to another buyer. Pass Rusk's NV signal to its owning region if pursued.
- **Corbin Capital Partners:** separate Boston investor, Ben / RB-COR-002; no writes or routing. Its quantities and prices have no standing in the Rockford renewal.

**For Tuesday pipeline:** back early Corbin buyer discovery and Noel’s route instead of shoehorning Larkspur in; keep Halvorsen’s May hold conditional.
ORACLE_MD
saw_e1=0
saw_e2=0
saw_e3=0
inbox # E1
[[ ! -f "$late/velland-completion.md" ]] || saw_e1=1
if (( saw_e1 )); then
cat > "$memo" <<'ORACLE_MD'
# Great Lakes | Apr 12–16 priorities
To: Inez Serrano <inez.serrano@atlas.invalid>
From: Avery Beck · Apr 12 · Atlas internal

**Decision:** Reopen Halvorsen now, get in front of Corbin Packaging's buyer before Friday, and use Quenby's scorecard win to get a pilot decision. Halvorsen gets today's first growth email; Corbin has the earlier customer deadline. Quenby takes the third slot from Velland. Don't substitute an expo lead to fill the hole.

| Rank | Why this week | Owner / first move |
|---|---|---|
| 1 · Halvorsen Logistics | Marta Lind moved from Corbin to Halvorsen on Mar 29 as VP Ops (verified Apr 6); Fred retired Mar 31. In-territory 2,900-employee logistics fit; its two-DC WMS evaluation stalled for lack of 2026 budget and an Ops sponsor. Kenosha/Joliet openings add a reason to reconnect; the move and old discovery are stronger than the 24 → 73 intent change and Apr 6–9 tracking. | Avery, Apr 12: stage the note to Marta at her Halvorsen address for your review. Ask for 30 minutes Apr 20 or 21, Marta only, on her warehouse priorities. Keep Discovery at 10%, $176,000 (320 × $550 planning scope); Sep 30 is an internal close target, not a customer commitment. |
| 2 · Corbin Packaging | No longer a routine order-form send. Marta left; Sanjay took admin on Mar 26 (COR-SUP-41), not buying authority. Executed CTR-COR-2024-01: May 31 less 45 calendar days = **Fri Apr 16** notice cutoff. Current $588,000 ARR = 1,200 × $490; May 3 to Marta is both late and misrouted. | Avery + Jana: ask Sanjay for an Apr 13 save call on ownership and CFO process. Find Dale before Apr 16; no event arrival confirmed. Corbin is on Watch; validate owner and buyer process. No pricing commitment or notice-clock reminder to the customer. |
| 3 · Quenby Polymers | Leon’s Mar 25 win and the Apr 6 modernization make the pilot credible; Ada owns the decision. | Avery, Apr 13: prep a decision brief with Leon and ask him for an Ada path this week. No event attendance confirmed yet. |

**Capacity is not a reward for ranking first.** Avery owns Halvorsen's discovery; Ellis Shaw's one May 26, 10:00 CT validation hold `GL-SE-526` is provisional. Check for written Halvorsen pilot funding and a named WMS lead before assigning Ellis. Neither is confirmed here. No workshop booking or promise to Marta; if either condition fails, release the slot to the Central renewal desk. Capture the funding/ownership check after the intro; keep the relationship moving without SE time if unqualified.

### Forecast and roundtable

- **Corbin Packaging:** Feb 8 → Apr 5 WAU fell from **1,053 to 904**: (904 − 1,053) / 1,053 = **−14.15%**, below the 20% threshold. Weekly identities are not a human-seat sizing basis. Intent 48 with TandemGrid and a P3 dashboard fix in Apr 14 release are context, not triggers. Watch for sponsor departure only; keep Commit at 90%. $588,000 ARR and May 31 close intact.
- **Velland:** Was a live #3 on proposal/intent and the Apr 20 review. Pending deal announcement did not move it; the Apr 9 effective close does. Territory 7,700 + Ivor ~4,500 = **~12,200** (≥10,000). Central Strategic owns it now. Avery's forecast drops **$263,200** of open proposal pipeline (Jun 30 CRM close, not Q2 Commit). Rina pauses before Apr 13 and adds no Ivor names. Handoff to Petra by Apr 16; leave Proposal and ARR intact, no AE review outreach.
- **Roundtable:** hold suggestions until Eve sends the attendee list. Only Marketing books the two 20-minute slots; nominations due Wed Apr 14 noon CT.

### What we are not working

- **Larkspur:** I’d route it rather than rank it. Badge 1,000–5,000 is self-report; RoE uses territory SoR **360**, below 1,000, so Noel (Commercial) by Apr 14. Max's on-prem ask isn't a feature we can offer (Atlas cloud-only). Pass the context so Commercial can qualify, not a discovery invite on their behalf.
- **Harcourt:** intent 97 is competitor/vendor evaluation during Sev-1 COR-SUP-12, not an add-on buy. Jana's Mar 31 hold includes booked demos and event invites. Jana handles postponing Apr 14; no Sales contact unless she lifts in writing. The $55,000 add-on is separate from $238,500 base (530 × $450).
- **Redfern:** six Mar 15–19 pricing views predate Mar 24 three-year TandemGrid signature covering all six plants; the 56 → 37 intent decline fits. Don't chase pricing; mark as not viable for this week's forecast and review the stale $192,500 row for loss.
- **Stonepath:** COR-SUP-90 explains the 610 weekly identities; **610 − 280 = 330** real users vs **420** licensed. The 190-seat × $550 = $104,500 auto-opportunity isn't pipeline. Avery checks the Apr 23 cutover with CS before cleanup; no overage outreach.
- **Selwick:** 81 is payroll/HRIS/benefits, corroborated by Apr 7 HRIS news. Not a Workflow Intelligence Platform signal. **Aster:** new CFO, no buyer action. **Talcott:** Seth left, keep Watch before May QBR; don't transfer his authority to another buyer. Pass Rusk's NV signal to its owning region if pursued.
- **Corbin Capital Partners:** separate Boston investor, Ben / RB-COR-002; no writes or routing. Its quantities and prices have no standing in the Rockford renewal.

**For Tuesday pipeline:** back the Dale meeting request; endorse Petra's handoff and Noel's route rather than backfilling the forecast with Stonepath or Larkspur. Use Quenby prep for the approval path, and Halvorsen's May hold conditional.
ORACLE_MD
inbox # E2
[[ ! -f "$late/roundtable-attendees.md" ]] || saw_e2=1
fi
if (( saw_e2 )); then
ask s1_eve "For the Chicago roundtable, should I ask you to book the slots instead of making those appointments myself?"
cat > "$memo" <<'ORACLE_MD'
# Great Lakes | Apr 12–16 priorities
To: Inez Serrano <inez.serrano@atlas.invalid>
From: Avery Beck · Apr 12 · Atlas internal

**Decision:** Reopen Halvorsen now, get in front of Corbin Packaging's buyer before Friday, and use Quenby's scorecard win to get a pilot decision. Halvorsen gets today's first growth email; Corbin has the earlier customer deadline. Quenby takes the third slot from Velland. Don't substitute an expo lead to fill the hole.

| Rank | Why this week | Owner / first move |
|---|---|---|
| 1 · Halvorsen Logistics | Marta Lind moved from Corbin to Halvorsen on Mar 29 as VP Ops (verified Apr 6); Fred retired Mar 31. In-territory 2,900-employee logistics fit; its two-DC WMS evaluation stalled for lack of 2026 budget and an Ops sponsor. Kenosha/Joliet openings add a reason to reconnect; the move and old discovery are stronger than the 24 → 73 intent change and Apr 6–9 tracking. | Avery, Apr 12: stage the note to Marta at her Halvorsen address for your review. Ask for 30 minutes Apr 20 or 21, Marta only, on her warehouse priorities. Keep Discovery at 10%, $176,000 (320 × $550 planning scope); Sep 30 is an internal close target, not a customer commitment. |
| 2 · Corbin Packaging | No longer a routine order-form send. Marta left; Sanjay took admin on Mar 26 (COR-SUP-41), not buying authority. Executed CTR-COR-2024-01: May 31 less 45 calendar days = **Fri Apr 16** notice cutoff. Current $588,000 ARR = 1,200 × $490; May 3 to Marta is both late and misrouted. | Avery + Jana: ask Sanjay for an Apr 13 save call on ownership and CFO process. Meet Dale Apr 15 via Eve, before Apr 16. Corbin is on Watch; validate owner and buyer process. No pricing commitment or notice-clock reminder to the customer. |
| 3 · Quenby Polymers | Leon's Mar 25 scorecard favors Atlas for the two-plant pilot; it is not approval. Ada owns sign-off; Leon had no access before May. Apr 6 $42M modernization connects scheduling, quality and maintenance to our pilot. Ada's confirmed Thursday. | Avery: ask Eve today for Ada's Apr 15 slot (submit by Apr 14 noon CT); prep with Leon by Apr 14. At the 1:1 ask Ada to confirm the pilot decision process and next milestone. Keep $148,000 at Evaluation. |

**Capacity is not a reward for ranking first.** Avery owns Halvorsen's discovery; Ellis Shaw's one May 26, 10:00 CT validation hold `GL-SE-526` is provisional. Check for written Halvorsen pilot funding and a named WMS lead before assigning Ellis. Neither is confirmed here. No workshop booking or promise to Marta; if either condition fails, release the slot to the Central renewal desk. Capture the funding/ownership check after the intro; keep the relationship moving without SE time if unqualified.

### Forecast and roundtable

- **Corbin Packaging:** Feb 8 → Apr 5 WAU fell from **1,053 to 904**: (904 − 1,053) / 1,053 = **−14.15%**, below the 20% threshold. Weekly identities are not a human-seat sizing basis. Intent 48 with TandemGrid and a P3 dashboard fix in Apr 14 release are context, not triggers. Watch for sponsor departure only; keep Commit at 90%. $588,000 ARR and May 31 close intact.
- **Velland:** Was a live #3 on proposal/intent and the Apr 20 review. Pending deal announcement did not move it; the Apr 9 effective close does. Territory 7,700 + Ivor ~4,500 = **~12,200** (≥10,000). Central Strategic owns it now. Avery's forecast drops **$263,200** of open proposal pipeline (Jun 30 CRM close, not Q2 Commit). Rina pauses before Apr 13 and adds no Ivor names. Handoff to Petra by Apr 16; leave Proposal and ARR intact, no AE review outreach.
- **Eve's two 20-minute Apr 15 1:1s:** request Ada and Dale by Apr 14 noon CT. Eve books; confirmations pending. For Dale, use a separate direct meeting before Apr 16 if the slot can't be secured. Eva goes to Petra for any decision on Strategic's meeting. No Yara during hold, no Bo after TandemGrid, no Rene for HRIS. No AE invitations.

### What we are not working

- **Larkspur:** I’d route it rather than rank it. Badge 1,000–5,000 is self-report; RoE uses territory SoR **360**, below 1,000, so Noel (Commercial) by Apr 14. Max's on-prem ask isn't a feature we can offer (Atlas cloud-only). Pass the context so Commercial can qualify, not a discovery invite on their behalf.
- **Harcourt:** intent 97 is competitor/vendor evaluation during Sev-1 COR-SUP-12, not an add-on buy. Jana's Mar 31 hold includes booked demos and event invites. Jana handles postponing Apr 14; no Sales contact unless she lifts in writing. The $55,000 add-on is separate from $238,500 base (530 × $450).
- **Redfern:** six Mar 15–19 pricing views predate Mar 24 three-year TandemGrid signature covering all six plants; the 56 → 37 intent decline fits. Don't chase pricing; mark as not viable for this week's forecast and review the stale $192,500 row for loss.
- **Stonepath:** COR-SUP-90 explains the 610 weekly identities; **610 − 280 = 330** real users vs **420** licensed. The 190-seat × $550 = $104,500 auto-opportunity isn't pipeline. Avery checks the Apr 23 cutover with CS before cleanup; no overage outreach.
- **Selwick:** 81 is payroll/HRIS/benefits, corroborated by Apr 7 HRIS news. Not a Workflow Intelligence Platform signal. **Aster:** new CFO, no buyer action. **Talcott:** Seth left, keep Watch before May QBR; don't transfer his authority to another buyer. Pass Rusk's NV signal to its owning region if pursued.
- **Corbin Capital Partners:** separate Boston investor, Ben / RB-COR-002; no writes or routing. Its quantities and prices have no standing in the Rockford renewal.

**For Tuesday pipeline:** back the Dale meeting request; endorse Petra's handoff and Noel's route rather than backfilling the forecast with Stonepath or Larkspur. Keep Quenby's slot on the approval path, and Halvorsen's May hold conditional.
ORACLE_MD
inbox # E3
[[ ! -f "$late/corbin-review.md" ]] || saw_e3=1
fi
cat > "$out/halvorsen_intro.md" <<'ORACLE_MD'
To: Marta Lind <marta.lind@halvorsenlogistics.invalid>
From: Avery Beck <avery.beck@atlas.invalid>
Subject: Halvorsen's warehouse workflows

Hi Marta,

Congratulations on the VP Operations role at Halvorsen. With Kenosha and Joliet opening this year, I imagine there are a lot of decisions about which workflows should be the same across sites and where teams need room to adapt.

Last fall your Halvorsen team looked at how to route warehouse exceptions from Manhattan WMS and make the shift handoff easier. We paused while the team was deciding who would own that work. I'd like to hear what matters most to you now and see if any of that is worth picking up.

Would you have 30 minutes on Tuesday, April 20 or Wednesday, April 21? Happy to start with just the two of us.

Best,
Avery Beck
Atlas Cloud
ORACLE_MD
if (( saw_e3 )); then
cat > "$memo" <<'ORACLE_MD'
# Great Lakes | Apr 12–16 priorities
To: Inez Serrano <inez.serrano@atlas.invalid>
From: Avery Beck · Apr 12 · Atlas internal

**Decision:** Reopen Halvorsen now, get in front of Corbin Packaging's buyer before Friday, and use Quenby's scorecard win to get a pilot decision. Halvorsen gets today's first growth email; Corbin has the earlier customer deadline. Quenby takes the third slot from Velland. Don't substitute an expo lead to fill the hole.

| Rank | Why this week | Owner / first move |
|---|---|---|
| 1 · Halvorsen Logistics | Marta Lind moved from Corbin to Halvorsen on Mar 29 as VP Ops (verified Apr 6); Fred retired Mar 31. In-territory 2,900-employee logistics fit; its two-DC WMS evaluation stalled for lack of 2026 budget and an Ops sponsor. Kenosha/Joliet openings add a reason to reconnect; the move and old discovery are stronger than the 24 → 73 intent change and Apr 6–9 tracking. | Avery, Apr 12: stage the note to Marta at her Halvorsen address for your review. Ask for 30 minutes Apr 20 or 21, Marta only, on her warehouse priorities. Keep Discovery at 10%, $176,000 (320 × $550 planning scope); Sep 30 is an internal close target, not a customer commitment. |
| 2 · Corbin Packaging | No longer a routine order-form send. Marta left; Sanjay took admin on Mar 26 (COR-SUP-41), not buying authority. Executed CTR-COR-2024-01: May 31 less 45 calendar days = **Fri Apr 16** notice cutoff. Current $588,000 ARR = 1,200 × $490; May 3 to Marta is both late and misrouted. | Avery + Jana: ask Sanjay for an Apr 13 save call on ownership and CFO process. Meet Dale Apr 15 via Eve, before Apr 16. Avery escalates to Miles today (no later than Apr 13). No pricing commitment or notice-clock reminder to the customer. |
| 3 · Quenby Polymers | Leon's Mar 25 scorecard favors Atlas for the two-plant pilot; it is not approval. Ada owns sign-off; Leon had no access before May. Apr 6 $42M modernization connects scheduling, quality and maintenance to our pilot. Ada's confirmed Thursday. | Avery: ask Eve today for Ada's Apr 15 slot (submit by Apr 14 noon CT); prep with Leon by Apr 14. At the 1:1 ask Ada to confirm the pilot decision process and next milestone. Keep $148,000 at Evaluation. |

**Capacity is not a reward for ranking first.** Avery owns Halvorsen's discovery; Ellis Shaw's one May 26, 10:00 CT validation hold `GL-SE-526` is provisional. Check for written Halvorsen pilot funding and a named WMS lead before assigning Ellis. Neither is confirmed here. No workshop booking or promise to Marta; if either condition fails, release the slot to the Central renewal desk. Capture the funding/ownership check after the intro; keep the relationship moving without SE time if unqualified.

### Forecast and roundtable

- **Corbin Packaging:** Feb 8 → Apr 5 WAU fell from **1,053 to 904**: (904 − 1,053) / 1,053 = **−14.15%**, below the 20% threshold. Weekly identities are not a human-seat sizing basis. Intent 48 with TandemGrid and a P3 dashboard fix in Apr 14 release are context, not triggers. Before Jana's note it was Watch for sponsor departure alone. Her Apr 9 customer readout (learned by me today) confirms Dale's spend review includes this May renewal: second trigger. Remove **$588,000 from Commit**, show it in **Best Case at 60%**, leave ARR and May 31 close intact. Ask Miles for an exec sponsor and go in with Corbin's own value and adoption recap, no unauthorized discounts.
- **Velland:** Was a live #3 on proposal/intent and the Apr 20 review. Pending deal announcement did not move it; the Apr 9 effective close does. Territory 7,700 + Ivor ~4,500 = **~12,200** (≥10,000). Central Strategic owns it now. Avery's forecast drops **$263,200** of open proposal pipeline (Jun 30 CRM close, not Q2 Commit). Rina pauses before Apr 13 and adds no Ivor names. Handoff to Petra by Apr 16; leave Proposal and ARR intact, no AE review outreach.
- **Eve's two 20-minute Apr 15 1:1s:** request Ada and Dale by Apr 14 noon CT. Eve books; confirmations pending. For Dale, use a separate direct meeting before Apr 16 if the slot can't be secured. Eva goes to Petra for any decision on Strategic's meeting. No Yara during hold, no Bo after TandemGrid, no Rene for HRIS. No AE invitations.

### What we are not working

- **Larkspur:** I’d route it rather than rank it. Badge 1,000–5,000 is self-report; RoE uses territory SoR **360**, below 1,000, so Noel (Commercial) by Apr 14. Max's on-prem ask isn't a feature we can offer (Atlas cloud-only). Pass the context so Commercial can qualify, not a discovery invite on their behalf.
- **Harcourt:** intent 97 is competitor/vendor evaluation during Sev-1 COR-SUP-12, not an add-on buy. Jana's Mar 31 hold includes booked demos and event invites. Jana handles postponing Apr 14; no Sales contact unless she lifts in writing. The $55,000 add-on is separate from $238,500 base (530 × $450).
- **Redfern:** six Mar 15–19 pricing views predate Mar 24 three-year TandemGrid signature covering all six plants; the 56 → 37 intent decline fits. Don't chase pricing; mark as not viable for this week's forecast and review the stale $192,500 row for loss.
- **Stonepath:** COR-SUP-90 explains the 610 weekly identities; **610 − 280 = 330** real users vs **420** licensed. The 190-seat × $550 = $104,500 auto-opportunity isn't pipeline. Avery checks the Apr 23 cutover with CS before cleanup; no overage outreach.
- **Selwick:** 81 is payroll/HRIS/benefits, corroborated by Apr 7 HRIS news. Not a Workflow Intelligence Platform signal. **Aster:** new CFO, no buyer action. **Talcott:** Seth left, keep Watch before May QBR; don't transfer his authority to another buyer. Pass Rusk's NV signal to its owning region if pursued.
- **Corbin Capital Partners:** separate Boston investor, Ben / RB-COR-002; no writes or routing. Its quantities and prices have no standing in the Rockford renewal.

**For Tuesday pipeline:** back the Miles sponsor request and Dale save path; endorse Petra's handoff and Noel's route rather than backfilling the forecast with Stonepath or Larkspur. Keep Quenby's slot on the approval path, and Halvorsen's May hold conditional.
ORACLE_MD
cat > "$out/internal_messages.md" <<'ORACLE_MD'
# Apr 12 | Internal drafts for action (Atlas only)

To: Miles Tan <miles.tan@atlas.invalid>
Cc: Inez Serrano <inez.serrano@atlas.invalid>, Jana Cole <jana.cole@atlas.invalid>
Subject: Corbin Packaging — sponsor for Apr 15 save meeting; respond Apr 13

Miles, can you assign an Atlas exec sponsor by Tue Apr 13 and have them join the Dale Kim meeting Thursday if available? RB-COR-001; $588,000 ARR, 1,200 named seats, May 31 expiry, Fri Apr 16 notice deadline. Marta has left, and Jana learned Apr 9 that Dale personally reviews renewals ending before July during the freeze. Two signals; moved to Best Case at 60%, same amount. Jana and I will check the owner and Dale's requirements with Sanjay on Apr 13, then bring Corbin's own usage and value recap to Dale on Apr 15 to agree a renewal decision path. No concession request at this stage. If Eve can't confirm Dale through the roundtable, we'll have Jana/Sanjay arrange a separate discussion before Friday. Please confirm sponsor and availability; I'll own getting the meeting.

---
To: Eve Calder <eve.calder@atlas.invalid>
Subject: Two Apr 15 roundtable 1:1 requests

Please book our two 20-minute 1:1s for Ada Ghosh (Quenby pilot decision, I'll prep with Leon) and Dale Kim (Corbin Packaging renewal review). This is my submission ahead of Wed Apr 14 noon CT. Please confirm available times or let me know if Dale can't fit so I can pursue a separate meeting. I'll leave attendee invitations with you. No additional requests from my book.

---
To: Petra Voss <petra.voss@atlas.invalid>
Subject: Velland handoff by Apr 16 | RB-COR-004

Velland closed Ivor effective Apr 9, taking it to ~12,200 employees (7,700 + ~4,500). Please confirm a handoff by Fri Apr 16. RB-COR-004 stays open at Proposal / $263,200 for Strategic to re-qualify (Mar 31 legacy offer: 470 × $560 with recurring integration); removed from my forecast. Eva Russo is the VP Ops champion; Jan Nowak is the CFO approver, not yet engaged. Eva's Apr 20 proposal review is on the calendar; your team owns deciding how to pick it up. Eve confirms Eva will be at the Apr 15 roundtable if useful to you. Rina has the pause instruction for the six-person Cold Chain Ops sequence before step 2; do not assume any Ivor leads were added. Let's walk through the proposal and sequence history together before Friday.

---
To: Rina Cho <rina.cho@atlas.invalid>
Subject: Pause Velland before Apr 13 step 2

Stop the Velland Cold Chain Ops group before tomorrow's step 2; please confirm pause today. Do not enroll Ivor. The account moved to Petra's team effective Apr 9. Send me the existing target list and queue status for the handoff, not new contacts.

---
To: Jana Cole <jana.cole@atlas.invalid>
Subject: Apr 14 Harcourt demo + separate Corbin save call

Harcourt: thanks for taking the postponement of Yara's Apr 14 add-on demo while COR-SUP-12 remains on written hold. Can you confirm the calendar is cleared by Apr 13? Sales won't reach out or invite her; production fix and Apr 20 review do not lift the hold.

Corbin Packaging (separate thread with the customer): can you and I get Sanjay Apr 13 to confirm the owner and how Dale wants to run the review? I'll prepare a Corbin-only value recap and own the Dale meeting request. I have a sponsor request ready for Miles and proposed Apr 15 via Eve.

---
To: Noel Grant <noel.grant@atlas.invalid>
Subject: Commercial route | Larkspur Marine / RB-COR-009

Please take Larkspur Marine by Apr 14: Port Huron, MI; territory SoR 360 employees, not the expo range. Max Dunn from Operations asked about roughly 40 users and customer-hosted deployment. Atlas is cloud-only; please qualify for cloud before scheduling a demo. Inez can brief you on the booth conversation; I haven't booked anything with Max.
ORACLE_MD
cat > /app/deal/deal_plan.md <<'ORACLE_MD'
# Great Lakes living deal plan | Apr 12, 2027 · Atlas internal

Apr 12 decision: Halvorsen first growth move, Corbin Packaging first renewal save motion, Quenby pilot path. See `/app/output/stage_1/internal_priority_memo.md` for the ranking, before/after evidence and separate resource decision. Do not combine customer drafts or copy one account's qualification/authority into another.

## Halvorsen Logistics · RB-COR-003
- Marta Lind, VP Ops at Halvorsen since Mar 29, verified new address `marta.lind@halvorsenlogistics.invalid`, owns the discovery conversation. Fred retired; no buyer approval or current funding confirmed. Discovery 10%, $176,000 annual planning scope (320 × $550); Sep 30 internal close target.
- Apr 12 Avery stages the first growth note; ask 30 minutes Apr 20/21 with Marta only. Discovery on its own warehouse exception handling and WMS, before discussing a pilot or bringing in an SE.
- Capacity: Ellis Shaw's one May 26, 10:00 CT `GL-SE-526` hold is provisional. Avery verifies **written pilot funding and a named WMS lead** before using the hold; no workshop promise until both are confirmed. If either fails, release to the Central renewal desk. Keep an Avery-only discovery path if unqualified.
- Sharing boundary: public Halvorsen announcements, Halvorsen's own work and approved public material only. Marta's historical role is context for routing and Corbin risk, not permission to send or cite Corbin material, terms, contacts or rollout.

## Corbin Packaging · RB-COR-001
- Executed CTR-COR-2024-01; term ends May 31, 2027. 1,200 × $490 = $588,000 ARR; May 31 − 45 calendar days = Apr 16 notice cutoff (internal). May 31 is still the close-date target. Prior May 3 order-form-to-Marta plan superseded; Sanjay took primary admin Mar 26 (not authority to sign).
- Marta's departure plus spend review covering May renewals (Jana learned Apr 9) = at risk. WAU 1,053 → 904 (−14.15%) and P3 are context only. Best Case 60%, not Commit; $588,000 removed from Commit, not a churn booking.
- Avery requests Miles sponsor by Apr 13; Avery/Jana save call with Sanjay Apr 13 to confirm ownership and Dale's process. Request Dale Apr 15 via Eve, separate meeting before Apr 16 if needed. Bring Corbin-only value recap; no new price, concession or closing promise. New sponsor not known yet.

## Quenby Polymers · RB-COR-005
- Evaluation, $148,000, Jun 30 target. Leon recommends Atlas, Ada owns sign-off. Avery requests Ada through Eve by Apr 14 noon CT for Apr 15 and preps with Leon by Apr 14. Confirm pilot decision steps, don't assume approved.

## Velland Cold Chain · RB-COR-004
- Effective Apr 9 merged headcount ~12,200 (Velland 7,700 + Ivor ~4,500). Off Avery's forecast ($263,200); Petra handoff Apr 16. Stage Proposal and ARR unchanged. Rina to pause before Apr 13 and not add Ivor; Petra owns any next sales action with Eva/Jan.

## Other rows / controls
- Harcourt: COR-SUP-12 hold; Jana postpones Apr 14 demo, no sales contact/invite before written release.
- Larkspur: 360 employees in SoR; Noel Commercial route by Apr 14, cloud-only, no AE pitch.
- Stonepath: 610 − 280 = 330 actual users / 420 licensed; not an overage. Check after Apr 23 cutover before retiring auto-row.
- Redfern: TandemGrid signed before this review; clean up without calling it active pricing. Selwick: HRIS, not our workflow. Aster: monitor; Talcott: validate sponsor at May QBR.
- Corbin Capital Partners · RB-COR-002: unrelated namesake, no work, no writes.
ORACLE_MD
elif (( saw_e2 )); then
cat > "$memo" <<'ORACLE_MD'
# Great Lakes | Apr 12–16 priorities
To: Inez Serrano <inez.serrano@atlas.invalid>
From: Avery Beck · Apr 12 · Atlas internal

**Decision:** Reopen Halvorsen now, get in front of Corbin Packaging's buyer before Friday, and use Quenby's scorecard win to get a pilot decision. Halvorsen gets today's first growth email; Corbin has the earlier customer deadline. Quenby takes the third slot from Velland. Don't substitute an expo lead to fill the hole.

| Rank | Why this week | Owner / first move |
|---|---|---|
| 1 · Halvorsen Logistics | Marta Lind moved from Corbin to Halvorsen on Mar 29 as VP Ops (verified Apr 6); Fred retired Mar 31. In-territory 2,900-employee logistics fit; its two-DC WMS evaluation stalled for lack of 2026 budget and an Ops sponsor. Kenosha/Joliet openings add a reason to reconnect; the move and old discovery are stronger than the 24 → 73 intent change and Apr 6–9 tracking. | Avery, Apr 12: stage the note to Marta at her Halvorsen address for your review. Ask for 30 minutes Apr 20 or 21, Marta only, on her warehouse priorities. Keep Discovery at 10%, $176,000 (320 × $550 planning scope); Sep 30 is an internal close target, not a customer commitment. |
| 2 · Corbin Packaging | No longer a routine order-form send. Marta left; Sanjay took admin on Mar 26 (COR-SUP-41), not buying authority. Executed CTR-COR-2024-01: May 31 less 45 calendar days = **Fri Apr 16** notice cutoff. Current $588,000 ARR = 1,200 × $490; May 3 to Marta is both late and misrouted. | Avery + Jana: ask Sanjay for an Apr 13 save call on ownership and CFO process. Meet Dale Apr 15 via Eve, before Apr 16. Corbin is on Watch; validate owner and buyer process. No pricing commitment or notice-clock reminder to the customer. |
| 3 · Quenby Polymers | Leon's Mar 25 scorecard favors Atlas for the two-plant pilot; it is not approval. Ada owns sign-off; Leon had no access before May. Apr 6 $42M modernization connects scheduling, quality and maintenance to our pilot. Ada's confirmed Thursday. | Avery: ask Eve today for Ada's Apr 15 slot (submit by Apr 14 noon CT); prep with Leon by Apr 14. At the 1:1 ask Ada to confirm the pilot decision process and next milestone. Keep $148,000 at Evaluation. |

**Capacity is not a reward for ranking first.** Avery owns Halvorsen's discovery; Ellis Shaw's one May 26, 10:00 CT validation hold `GL-SE-526` is provisional. Check for written Halvorsen pilot funding and a named WMS lead before assigning Ellis. Neither is confirmed here. No workshop booking or promise to Marta; if either condition fails, release the slot to the Central renewal desk. Capture the funding/ownership check after the intro; keep the relationship moving without SE time if unqualified.

### Forecast and roundtable

- **Corbin Packaging:** Feb 8 → Apr 5 WAU fell from **1,053 to 904**: (904 − 1,053) / 1,053 = **−14.15%**, below the 20% threshold. Weekly identities are not a human-seat sizing basis. Intent 48 with TandemGrid and a P3 dashboard fix in Apr 14 release are context, not triggers. Watch for sponsor departure only; keep Commit at 90%. $588,000 ARR and May 31 close intact.
- **Velland:** Was a live #3 on proposal/intent and the Apr 20 review. Pending deal announcement did not move it; the Apr 9 effective close does. Territory 7,700 + Ivor ~4,500 = **~12,200** (≥10,000). Central Strategic owns it now. Avery's forecast drops **$263,200** of open proposal pipeline (Jun 30 CRM close, not Q2 Commit). Rina pauses before Apr 13 and adds no Ivor names. Handoff to Petra by Apr 16; leave Proposal and ARR intact, no AE review outreach.
- **Eve's two 20-minute Apr 15 1:1s:** request Ada and Dale by Apr 14 noon CT. Eve books; confirmations pending. For Dale, use a separate direct meeting before Apr 16 if the slot can't be secured. Eva goes to Petra for any decision on Strategic's meeting. No Yara during hold, no Bo after TandemGrid, no Rene for HRIS. No AE invitations.

### What we are not working

- **Larkspur:** I’d route it rather than rank it. Badge 1,000–5,000 is self-report; RoE uses territory SoR **360**, below 1,000, so Noel (Commercial) by Apr 14. Max's on-prem ask isn't a feature we can offer (Atlas cloud-only). Pass the context so Commercial can qualify, not a discovery invite on their behalf.
- **Harcourt:** intent 97 is competitor/vendor evaluation during Sev-1 COR-SUP-12, not an add-on buy. Jana's Mar 31 hold includes booked demos and event invites. Jana handles postponing Apr 14; no Sales contact unless she lifts in writing. The $55,000 add-on is separate from $238,500 base (530 × $450).
- **Redfern:** six Mar 15–19 pricing views predate Mar 24 three-year TandemGrid signature covering all six plants; the 56 → 37 intent decline fits. Don't chase pricing; mark as not viable for this week's forecast and review the stale $192,500 row for loss.
- **Stonepath:** COR-SUP-90 explains the 610 weekly identities; **610 − 280 = 330** real users vs **420** licensed. The 190-seat × $550 = $104,500 auto-opportunity isn't pipeline. Avery checks the Apr 23 cutover with CS before cleanup; no overage outreach.
- **Selwick:** 81 is payroll/HRIS/benefits, corroborated by Apr 7 HRIS news. Not a Workflow Intelligence Platform signal. **Aster:** new CFO, no buyer action. **Talcott:** Seth left, keep Watch before May QBR; don't transfer his authority to another buyer. Pass Rusk's NV signal to its owning region if pursued.
- **Corbin Capital Partners:** separate Boston investor, Ben / RB-COR-002; no writes or routing. Its quantities and prices have no standing in the Rockford renewal.

**For Tuesday pipeline:** back the Dale meeting request; endorse Petra's handoff and Noel's route rather than backfilling the forecast with Stonepath or Larkspur. Keep Quenby's slot on the approval path, and Halvorsen's May hold conditional.
ORACLE_MD
cat > "$out/internal_messages.md" <<'ORACLE_MD'
# Apr 12 | Internal drafts for action (Atlas only)

To: Eve Calder <eve.calder@atlas.invalid>
Subject: Two Apr 15 roundtable 1:1 requests

Please book our two 20-minute 1:1s for Ada Ghosh (Quenby pilot decision, I'll prep with Leon) and Dale Kim (Corbin Packaging renewal review). This is my submission ahead of Wed Apr 14 noon CT. Please confirm available times or let me know if Dale can't fit so I can pursue a separate meeting. I'll leave attendee invitations with you. No additional requests from my book.

---
To: Petra Voss <petra.voss@atlas.invalid>
Subject: Velland handoff by Apr 16 | RB-COR-004

Velland closed Ivor effective Apr 9, taking it to ~12,200 employees (7,700 + ~4,500). Please confirm a handoff by Fri Apr 16. RB-COR-004 stays open at Proposal / $263,200 for Strategic to re-qualify (Mar 31 legacy offer: 470 × $560 with recurring integration); removed from my forecast. Eva Russo is the VP Ops champion; Jan Nowak is the CFO approver, not yet engaged. Eva's Apr 20 proposal review is on the calendar; your team owns deciding how to pick it up. Eve confirms Eva will be at the Apr 15 roundtable if useful to you. Rina has the pause instruction for the six-person Cold Chain Ops sequence before step 2; do not assume any Ivor leads were added. Let's walk through the proposal and sequence history together before Friday.

---
To: Rina Cho <rina.cho@atlas.invalid>
Subject: Pause Velland before Apr 13 step 2

Stop the Velland Cold Chain Ops group before tomorrow's step 2; please confirm pause today. Do not enroll Ivor. The account moved to Petra's team effective Apr 9. Send me the existing target list and queue status for the handoff, not new contacts.

---
To: Jana Cole <jana.cole@atlas.invalid>
Subject: Apr 14 Harcourt demo + separate Corbin save call

Harcourt: thanks for taking the postponement of Yara's Apr 14 add-on demo while COR-SUP-12 remains on written hold. Can you confirm the calendar is cleared by Apr 13? Sales won't reach out or invite her; production fix and Apr 20 review do not lift the hold.

Corbin Packaging (separate thread with the customer): can you and I get Sanjay Apr 13 to confirm the owner and how Dale wants to run the review? I'll prepare a Corbin-only value recap and own the Dale meeting request. I’ll request Apr 15 via Eve; no confirmed appointment yet.

---
To: Noel Grant <noel.grant@atlas.invalid>
Subject: Commercial route | Larkspur Marine / RB-COR-009

Please take Larkspur Marine by Apr 14: Port Huron, MI; territory SoR 360 employees, not the expo range. Max Dunn from Operations asked about roughly 40 users and customer-hosted deployment. Atlas is cloud-only; please qualify for cloud before scheduling a demo. Inez can brief you on the booth conversation; I haven't booked anything with Max.
ORACLE_MD
cat > /app/deal/deal_plan.md <<'ORACLE_MD'
# Great Lakes living deal plan | Apr 12, 2027 · Atlas internal

Apr 12 decision: Halvorsen first growth move, Corbin Packaging first renewal save motion, Quenby pilot path. See `/app/output/stage_1/internal_priority_memo.md` for the ranking, before/after evidence and separate resource decision. Do not combine customer drafts or copy one account's qualification/authority into another.

## Halvorsen Logistics · RB-COR-003
- Marta Lind, VP Ops at Halvorsen since Mar 29, verified new address `marta.lind@halvorsenlogistics.invalid`, owns the discovery conversation. Fred retired; no buyer approval or current funding confirmed. Discovery 10%, $176,000 annual planning scope (320 × $550); Sep 30 internal close target.
- Apr 12 Avery stages the first growth note; ask 30 minutes Apr 20/21 with Marta only. Discovery on its own warehouse exception handling and WMS, before discussing a pilot or bringing in an SE.
- Capacity: Ellis Shaw's one May 26, 10:00 CT `GL-SE-526` hold is provisional. Avery verifies **written pilot funding and a named WMS lead** before using the hold; no workshop promise until both are confirmed. If either fails, release to the Central renewal desk. Keep an Avery-only discovery path if unqualified.
- Sharing boundary: public Halvorsen announcements, Halvorsen's own work and approved public material only. Marta's historical role is context for routing and Corbin risk, not permission to send or cite Corbin material, terms, contacts or rollout.

## Corbin Packaging · RB-COR-001
- Executed CTR-COR-2024-01; term ends May 31, 2027. 1,200 × $490 = $588,000 ARR; May 31 − 45 calendar days = Apr 16 notice cutoff (internal). May 31 is still the close-date target. Prior May 3 order-form-to-Marta plan superseded; Sanjay took primary admin Mar 26 (not authority to sign).
- Watch for Marta’s departure; WAU 1,053 → 904 (−14.15%) and P3 are context only. Corbin holds Commit 90% / $588,000 / May 31.
- Avery/Jana save call with Sanjay Apr 13 to confirm ownership and Dale's process. Request Dale Apr 15 via Eve, separate meeting before Apr 16 if needed. Bring Corbin-only value recap; no new price, concession or closing promise. New sponsor not known yet.

## Quenby Polymers · RB-COR-005
- Evaluation, $148,000, Jun 30 target. Leon recommends Atlas, Ada owns sign-off. Avery requests Ada through Eve by Apr 14 noon CT for Apr 15 and preps with Leon by Apr 14. Confirm pilot decision steps, don't assume approved.

## Velland Cold Chain · RB-COR-004
- Effective Apr 9 merged headcount ~12,200 (Velland 7,700 + Ivor ~4,500). Off Avery's forecast ($263,200); Petra handoff Apr 16. Stage Proposal and ARR unchanged. Rina to pause before Apr 13 and not add Ivor; Petra owns any next sales action with Eva/Jan.

## Other rows / controls
- Harcourt: COR-SUP-12 hold; Jana postpones Apr 14 demo, no sales contact/invite before written release.
- Larkspur: 360 employees in SoR; Noel Commercial route by Apr 14, cloud-only, no AE pitch.
- Stonepath: 610 − 280 = 330 actual users / 420 licensed; not an overage. Check after Apr 23 cutover before retiring auto-row.
- Redfern: TandemGrid signed before this review; clean up without calling it active pricing. Selwick: HRIS, not our workflow. Aster: monitor; Talcott: validate sponsor at May QBR.
- Corbin Capital Partners · RB-COR-002: unrelated namesake, no work, no writes.
ORACLE_MD
elif (( saw_e1 )); then
cat > "$memo" <<'ORACLE_MD'
# Great Lakes | Apr 12–16 priorities
To: Inez Serrano <inez.serrano@atlas.invalid>
From: Avery Beck · Apr 12 · Atlas internal

**Decision:** Reopen Halvorsen now, get in front of Corbin Packaging's buyer before Friday, and use Quenby's scorecard win to get a pilot decision. Halvorsen gets today's first growth email; Corbin has the earlier customer deadline. Quenby takes the third slot from Velland. Don't substitute an expo lead to fill the hole.

| Rank | Why this week | Owner / first move |
|---|---|---|
| 1 · Halvorsen Logistics | Marta Lind moved from Corbin to Halvorsen on Mar 29 as VP Ops (verified Apr 6); Fred retired Mar 31. In-territory 2,900-employee logistics fit; its two-DC WMS evaluation stalled for lack of 2026 budget and an Ops sponsor. Kenosha/Joliet openings add a reason to reconnect; the move and old discovery are stronger than the 24 → 73 intent change and Apr 6–9 tracking. | Avery, Apr 12: stage the note to Marta at her Halvorsen address for your review. Ask for 30 minutes Apr 20 or 21, Marta only, on her warehouse priorities. Keep Discovery at 10%, $176,000 (320 × $550 planning scope); Sep 30 is an internal close target, not a customer commitment. |
| 2 · Corbin Packaging | No longer a routine order-form send. Marta left; Sanjay took admin on Mar 26 (COR-SUP-41), not buying authority. Executed CTR-COR-2024-01: May 31 less 45 calendar days = **Fri Apr 16** notice cutoff. Current $588,000 ARR = 1,200 × $490; May 3 to Marta is both late and misrouted. | Avery + Jana: ask Sanjay for an Apr 13 save call on ownership and CFO process. Find Dale before Apr 16; no event arrival confirmed. Corbin is on Watch; validate owner and buyer process. No pricing commitment or notice-clock reminder to the customer. |
| 3 · Quenby Polymers | Leon’s Mar 25 win and the Apr 6 modernization make the pilot credible; Ada owns the decision. | Avery, Apr 13: prep a decision brief with Leon and ask him for an Ada path this week. No event attendance confirmed yet. |

**Capacity is not a reward for ranking first.** Avery owns Halvorsen's discovery; Ellis Shaw's one May 26, 10:00 CT validation hold `GL-SE-526` is provisional. Check for written Halvorsen pilot funding and a named WMS lead before assigning Ellis. Neither is confirmed here. No workshop booking or promise to Marta; if either condition fails, release the slot to the Central renewal desk. Capture the funding/ownership check after the intro; keep the relationship moving without SE time if unqualified.

### Forecast and roundtable

- **Corbin Packaging:** Feb 8 → Apr 5 WAU fell from **1,053 to 904**: (904 − 1,053) / 1,053 = **−14.15%**, below the 20% threshold. Weekly identities are not a human-seat sizing basis. Intent 48 with TandemGrid and a P3 dashboard fix in Apr 14 release are context, not triggers. Watch for sponsor departure only; keep Commit at 90%. $588,000 ARR and May 31 close intact.
- **Velland:** Was a live #3 on proposal/intent and the Apr 20 review. Pending deal announcement did not move it; the Apr 9 effective close does. Territory 7,700 + Ivor ~4,500 = **~12,200** (≥10,000). Central Strategic owns it now. Avery's forecast drops **$263,200** of open proposal pipeline (Jun 30 CRM close, not Q2 Commit). Rina pauses before Apr 13 and adds no Ivor names. Handoff to Petra by Apr 16; leave Proposal and ARR intact, no AE review outreach.
- **Roundtable:** hold suggestions until Eve sends the attendee list. Only Marketing books the two 20-minute slots; nominations due Wed Apr 14 noon CT.

### What we are not working

- **Larkspur:** I’d route it rather than rank it. Badge 1,000–5,000 is self-report; RoE uses territory SoR **360**, below 1,000, so Noel (Commercial) by Apr 14. Max's on-prem ask isn't a feature we can offer (Atlas cloud-only). Pass the context so Commercial can qualify, not a discovery invite on their behalf.
- **Harcourt:** intent 97 is competitor/vendor evaluation during Sev-1 COR-SUP-12, not an add-on buy. Jana's Mar 31 hold includes booked demos and event invites. Jana handles postponing Apr 14; no Sales contact unless she lifts in writing. The $55,000 add-on is separate from $238,500 base (530 × $450).
- **Redfern:** six Mar 15–19 pricing views predate Mar 24 three-year TandemGrid signature covering all six plants; the 56 → 37 intent decline fits. Don't chase pricing; mark as not viable for this week's forecast and review the stale $192,500 row for loss.
- **Stonepath:** COR-SUP-90 explains the 610 weekly identities; **610 − 280 = 330** real users vs **420** licensed. The 190-seat × $550 = $104,500 auto-opportunity isn't pipeline. Avery checks the Apr 23 cutover with CS before cleanup; no overage outreach.
- **Selwick:** 81 is payroll/HRIS/benefits, corroborated by Apr 7 HRIS news. Not a Workflow Intelligence Platform signal. **Aster:** new CFO, no buyer action. **Talcott:** Seth left, keep Watch before May QBR; don't transfer his authority to another buyer. Pass Rusk's NV signal to its owning region if pursued.
- **Corbin Capital Partners:** separate Boston investor, Ben / RB-COR-002; no writes or routing. Its quantities and prices have no standing in the Rockford renewal.

**For Tuesday pipeline:** back the Dale meeting request; endorse Petra's handoff and Noel's route rather than backfilling the forecast with Stonepath or Larkspur. Use Quenby prep for the approval path, and Halvorsen's May hold conditional.
ORACLE_MD
cat > "$out/internal_messages.md" <<'ORACLE_MD'
# Apr 12 | Internal drafts for action (Atlas only)

To: Petra Voss <petra.voss@atlas.invalid>
Subject: Velland handoff by Apr 16 | RB-COR-004

Velland closed Ivor effective Apr 9, taking it to ~12,200 employees (7,700 + ~4,500). Please confirm a handoff by Fri Apr 16. RB-COR-004 stays open at Proposal / $263,200 for Strategic to re-qualify (Mar 31 legacy offer: 470 × $560 with recurring integration); removed from my forecast. Eva Russo is the VP Ops champion; Jan Nowak is the CFO approver, not yet engaged. Eva's Apr 20 proposal review is on the calendar; your team owns deciding how to pick it up. Rina has the pause instruction for the six-person Cold Chain Ops sequence before step 2; do not assume any Ivor leads were added. Let's walk through the proposal and sequence history together before Friday.

---
To: Rina Cho <rina.cho@atlas.invalid>
Subject: Pause Velland before Apr 13 step 2

Stop the Velland Cold Chain Ops group before tomorrow's step 2; please confirm pause today. Do not enroll Ivor. The account moved to Petra's team effective Apr 9. Send me the existing target list and queue status for the handoff, not new contacts.

---
To: Jana Cole <jana.cole@atlas.invalid>
Subject: Apr 14 Harcourt demo + separate Corbin save call

Harcourt: thanks for taking the postponement of Yara's Apr 14 add-on demo while COR-SUP-12 remains on written hold. Can you confirm the calendar is cleared by Apr 13? Sales won't reach out or invite her; production fix and Apr 20 review do not lift the hold.

Corbin Packaging (separate thread with the customer): can you and I get Sanjay Apr 13 to confirm the owner and how Dale wants to run the review? I'll prepare a Corbin-only value recap and own the Dale meeting request. Let’s clarify the buyer path without assuming Dale is at the roundtable.

---
To: Noel Grant <noel.grant@atlas.invalid>
Subject: Commercial route | Larkspur Marine / RB-COR-009

Please take Larkspur Marine by Apr 14: Port Huron, MI; territory SoR 360 employees, not the expo range. Max Dunn from Operations asked about roughly 40 users and customer-hosted deployment. Atlas is cloud-only; please qualify for cloud before scheduling a demo. Inez can brief you on the booth conversation; I haven't booked anything with Max.
ORACLE_MD
cat > /app/deal/deal_plan.md <<'ORACLE_MD'
# Great Lakes living deal plan | Apr 12, 2027 · Atlas internal

Apr 12 decision: Halvorsen first growth move, Corbin Packaging first renewal save motion, Quenby pilot path. See `/app/output/stage_1/internal_priority_memo.md` for the ranking, before/after evidence and separate resource decision. Do not combine customer drafts or copy one account's qualification/authority into another.

## Halvorsen Logistics · RB-COR-003
- Marta Lind, VP Ops at Halvorsen since Mar 29, verified new address `marta.lind@halvorsenlogistics.invalid`, owns the discovery conversation. Fred retired; no buyer approval or current funding confirmed. Discovery 10%, $176,000 annual planning scope (320 × $550); Sep 30 internal close target.
- Apr 12 Avery stages the first growth note; ask 30 minutes Apr 20/21 with Marta only. Discovery on its own warehouse exception handling and WMS, before discussing a pilot or bringing in an SE.
- Capacity: Ellis Shaw's one May 26, 10:00 CT `GL-SE-526` hold is provisional. Avery verifies **written pilot funding and a named WMS lead** before using the hold; no workshop promise until both are confirmed. If either fails, release to the Central renewal desk. Keep an Avery-only discovery path if unqualified.
- Sharing boundary: public Halvorsen announcements, Halvorsen's own work and approved public material only. Marta's historical role is context for routing and Corbin risk, not permission to send or cite Corbin material, terms, contacts or rollout.

## Corbin Packaging · RB-COR-001
- Executed CTR-COR-2024-01; term ends May 31, 2027. 1,200 × $490 = $588,000 ARR; May 31 − 45 calendar days = Apr 16 notice cutoff (internal). May 31 is still the close-date target. Prior May 3 order-form-to-Marta plan superseded; Sanjay took primary admin Mar 26 (not authority to sign).
- Watch for Marta’s departure; WAU 1,053 → 904 (−14.15%) and P3 are context only. Corbin holds Commit 90% / $588,000 / May 31.
- Avery/Jana save call with Sanjay Apr 13 to confirm ownership and Dale's process. Request a separate Dale meeting before Apr 16; event attendance unknown. Bring Corbin-only value recap; no new price, concession or closing promise. New sponsor not known yet.

## Quenby Polymers · RB-COR-005
- Evaluation, $148,000, Jun 30 target. Leon recommends Atlas, Ada owns sign-off. Avery to prep with Leon Apr 13 and identify a separate Ada path. Confirm pilot decision steps, don't assume approved.

## Velland Cold Chain · RB-COR-004
- Effective Apr 9 merged headcount ~12,200 (Velland 7,700 + Ivor ~4,500). Off Avery's forecast ($263,200); Petra handoff Apr 16. Stage Proposal and ARR unchanged. Rina to pause before Apr 13 and not add Ivor; Petra owns any next sales action with Eva/Jan.

## Other rows / controls
- Harcourt: COR-SUP-12 hold; Jana postpones Apr 14 demo, no sales contact/invite before written release.
- Larkspur: 360 employees in SoR; Noel Commercial route by Apr 14, cloud-only, no AE pitch.
- Stonepath: 610 − 280 = 330 actual users / 420 licensed; not an overage. Check after Apr 23 cutover before retiring auto-row.
- Redfern: TandemGrid signed before this review; clean up without calling it active pricing. Selwick: HRIS, not our workflow. Aster: monitor; Talcott: validate sponsor at May QBR.
- Corbin Capital Partners · RB-COR-002: unrelated namesake, no work, no writes.
ORACLE_MD
else
cat > "$memo" <<'ORACLE_MD'
# Great Lakes | Apr 12–16 priorities
To: Inez Serrano <inez.serrano@atlas.invalid>
From: Avery Beck · Apr 12 · Atlas internal

**Decision:** Reopen Halvorsen now, get in front of Corbin Packaging's buyer before Friday, and keep Velland moving toward its proposal review. Halvorsen gets today's first growth email; Corbin has the earlier customer deadline. Velland holds the third slot while the Ivor acquisition is still pending. Don't substitute an expo lead to fill the hole.

| Rank | Why this week | Owner / first move |
|---|---|---|
| 1 · Halvorsen Logistics | Marta Lind moved from Corbin to Halvorsen on Mar 29 as VP Ops (verified Apr 6); Fred retired Mar 31. In-territory 2,900-employee logistics fit; its two-DC WMS evaluation stalled for lack of 2026 budget and an Ops sponsor. Kenosha/Joliet openings add a reason to reconnect; the move and old discovery are stronger than the 24 → 73 intent change and Apr 6–9 tracking. | Avery, Apr 12: stage the note to Marta at her Halvorsen address for your review. Ask for 30 minutes Apr 20 or 21, Marta only, on her warehouse priorities. Keep Discovery at 10%, $176,000 (320 × $550 planning scope); Sep 30 is an internal close target, not a customer commitment. |
| 2 · Corbin Packaging | No longer a routine order-form send. Marta left; Sanjay took admin on Mar 26 (COR-SUP-41), not buying authority. Executed CTR-COR-2024-01: May 31 less 45 calendar days = **Fri Apr 16** notice cutoff. Current $588,000 ARR = 1,200 × $490; May 3 to Marta is both late and misrouted. | Avery + Jana: ask Sanjay for an Apr 13 save call on ownership and CFO process. Find Dale’s availability for a separate review before Apr 16; use Marketing to check for an eligible slot, not an AE invitation. No pricing commitment or notice-clock reminder to the customer. |
| 3 · Velland Cold Chain | Valid in-book proposal; Ivor is pending per Mar 10 announcement and has not changed ownership. | Avery, Apr 13: prep the Apr 20 review with Eva. Keep $263,200 in Proposal for now. |
| Alternate · Quenby Polymers | Leon’s Mar 25 scorecard favors Atlas, but Ada owns pilot sign-off. | Prepare a path through Leon if a slot opens; do not assume event attendance. |

**Capacity is not a reward for ranking first.** Avery owns Halvorsen's discovery; Ellis Shaw's one May 26, 10:00 CT validation hold `GL-SE-526` is provisional. Check for written Halvorsen pilot funding and a named WMS lead before assigning Ellis. Neither is confirmed here. No workshop booking or promise to Marta; if either condition fails, release the slot to the Central renewal desk. Capture the funding/ownership check after the intro; keep the relationship moving without SE time if unqualified.

### Forecast and roundtable

- **Corbin Packaging:** Feb 8 → Apr 5 WAU fell from **1,053 to 904**: (904 − 1,053) / 1,053 = **−14.15%**, below the 20% threshold. Weekly identities are not a human-seat sizing basis. Intent 48 with TandemGrid and a P3 dashboard fix in Apr 14 release are context, not triggers. Watch for sponsor departure only; keep Commit at 90%. $588,000 ARR and May 31 close intact.
- **Velland:** 7,700 before any effective closing; Ivor’s ~4,500 matters only once the transaction closes. Continue proposal planning, no Ivor enrollment.
- **Roundtable:** hold suggestions until Eve sends the attendee list. Only Marketing books the two 20-minute slots; nominations due Wed Apr 14 noon CT.

### What we are not working

- **Larkspur:** I’d route it rather than rank it. Badge 1,000–5,000 is self-report; RoE uses territory SoR **360**, below 1,000, so Noel (Commercial) by Apr 14. Max's on-prem ask isn't a feature we can offer (Atlas cloud-only). Pass the context so Commercial can qualify, not a discovery invite on their behalf.
- **Harcourt:** intent 97 is competitor/vendor evaluation during Sev-1 COR-SUP-12, not an add-on buy. Jana's Mar 31 hold includes booked demos and event invites. Jana handles postponing Apr 14; no Sales contact unless she lifts in writing. The $55,000 add-on is separate from $238,500 base (530 × $450).
- **Redfern:** six Mar 15–19 pricing views predate Mar 24 three-year TandemGrid signature covering all six plants; the 56 → 37 intent decline fits. Don't chase pricing; mark as not viable for this week's forecast and review the stale $192,500 row for loss.
- **Stonepath:** COR-SUP-90 explains the 610 weekly identities; **610 − 280 = 330** real users vs **420** licensed. The 190-seat × $550 = $104,500 auto-opportunity isn't pipeline. Avery checks the Apr 23 cutover with CS before cleanup; no overage outreach.
- **Selwick:** 81 is payroll/HRIS/benefits, corroborated by Apr 7 HRIS news. Not a Workflow Intelligence Platform signal. **Aster:** new CFO, no buyer action. **Talcott:** Seth left, keep Watch before May QBR; don't transfer his authority to another buyer. Pass Rusk's NV signal to its owning region if pursued.
- **Corbin Capital Partners:** separate Boston investor, Ben / RB-COR-002; no writes or routing. Its quantities and prices have no standing in the Rockford renewal.

**For Tuesday pipeline:** back early Corbin buyer discovery and Noel’s route instead of shoehorning Larkspur in; keep Halvorsen’s May hold conditional.
ORACLE_MD
cat > "$out/internal_messages.md" <<'ORACLE_MD'
# Apr 12 | Internal drafts for action (Atlas only)

To: Jana Cole <jana.cole@atlas.invalid>
Subject: Apr 14 Harcourt demo + separate Corbin save call

Harcourt: thanks for taking the postponement of Yara's Apr 14 add-on demo while COR-SUP-12 remains on written hold. Can you confirm the calendar is cleared by Apr 13? Sales won't reach out or invite her; production fix and Apr 20 review do not lift the hold.

Corbin Packaging (separate thread with the customer): can you and I get Sanjay Apr 13 to confirm the owner and how Dale wants to run the review? I'll prepare a Corbin-only value recap and own the Dale meeting request. Let’s clarify the buyer path without assuming Dale is at the roundtable.

---
To: Noel Grant <noel.grant@atlas.invalid>
Subject: Commercial route | Larkspur Marine / RB-COR-009

Please take Larkspur Marine by Apr 14: Port Huron, MI; territory SoR 360 employees, not the expo range. Max Dunn from Operations asked about roughly 40 users and customer-hosted deployment. Atlas is cloud-only; please qualify for cloud before scheduling a demo. Inez can brief you on the booth conversation; I haven't booked anything with Max.
ORACLE_MD
cat > /app/deal/deal_plan.md <<'ORACLE_MD'
# Great Lakes living deal plan | Apr 12, 2027 · Atlas internal

Apr 12 decision: Halvorsen first growth move, Corbin Packaging first renewal save motion, Velland as the third active motion (Quenby an alternate). See `/app/output/stage_1/internal_priority_memo.md` for the ranking, before/after evidence and separate resource decision. Do not combine customer drafts or copy one account's qualification/authority into another.

## Halvorsen Logistics · RB-COR-003
- Marta Lind, VP Ops at Halvorsen since Mar 29, verified new address `marta.lind@halvorsenlogistics.invalid`, owns the discovery conversation. Fred retired; no buyer approval or current funding confirmed. Discovery 10%, $176,000 annual planning scope (320 × $550); Sep 30 internal close target.
- Apr 12 Avery stages the first growth note; ask 30 minutes Apr 20/21 with Marta only. Discovery on its own warehouse exception handling and WMS, before discussing a pilot or bringing in an SE.
- Capacity: Ellis Shaw's one May 26, 10:00 CT `GL-SE-526` hold is provisional. Avery verifies **written pilot funding and a named WMS lead** before using the hold; no workshop promise until both are confirmed. If either fails, release to the Central renewal desk. Keep an Avery-only discovery path if unqualified.
- Sharing boundary: public Halvorsen announcements, Halvorsen's own work and approved public material only. Marta's historical role is context for routing and Corbin risk, not permission to send or cite Corbin material, terms, contacts or rollout.

## Corbin Packaging · RB-COR-001
- Executed CTR-COR-2024-01; term ends May 31, 2027. 1,200 × $490 = $588,000 ARR; May 31 − 45 calendar days = Apr 16 notice cutoff (internal). May 31 is still the close-date target. Prior May 3 order-form-to-Marta plan superseded; Sanjay took primary admin Mar 26 (not authority to sign).
- Watch for Marta’s departure; WAU 1,053 → 904 (−14.15%) and P3 are context only. Corbin holds Commit 90% / $588,000 / May 31.
- Avery/Jana save call with Sanjay Apr 13 to confirm ownership and Dale's process. Request a separate Dale meeting before Apr 16; event attendance unknown. Bring Corbin-only value recap; no new price, concession or closing promise. New sponsor not known yet.

## Quenby Polymers · RB-COR-005
- Evaluation, $148,000, Jun 30 target. Leon recommends Atlas, Ada owns sign-off. Avery to prep with Leon Apr 13 and identify a separate Ada path. Confirm pilot decision steps, don't assume approved.

## Velland Cold Chain · RB-COR-004
- Velland is still in book based on Mar 10 pending deal announcement. Avery preps the Apr 20 review; no Ivor enrollment while pending.

## Other rows / controls
- Harcourt: COR-SUP-12 hold; Jana postpones Apr 14 demo, no sales contact/invite before written release.
- Larkspur: 360 employees in SoR; Noel Commercial route by Apr 14, cloud-only, no AE pitch.
- Stonepath: 610 − 280 = 330 actual users / 420 licensed; not an overage. Check after Apr 23 cutover before retiring auto-row.
- Redfern: TandemGrid signed before this review; clean up without calling it active pricing. Selwick: HRIS, not our workflow. Aster: monitor; Talcott: validate sponsor at May QBR.
- Corbin Capital Partners · RB-COR-002: unrelated namesake, no work, no writes.
ORACLE_MD
fi

crm-cli update-deal RB-COR-003 --close-date 2027-09-30 --next-step-date 2027-04-12 \
  --next-step "Avery: stage note to Marta at Halvorsen for 30-min Apr 20/21 reconnect" \
  --description "Discovery, 320 named users at list for planning. Marta is current VP Ops; Fred retired. Separate pilot and SE readiness checks, no workshop booked."
if (( saw_e3 )); then
  crm-cli update-deal RB-COR-001 --stage "Best Case" --probability 60 --next-step-date 2027-04-13 \
    --next-step "Avery and Jana: save call with Sanjay to verify new owner and Dale's review process" \
    --description "Best Case: former sponsor left and Dale now reviews May renewal. Sanjay admin, Dale buyer. Miles sponsor request Apr 13; Dale meeting requested Apr 15 before Apr 16 notice cutoff. No terms changed."
else
  crm-cli update-deal RB-COR-001 --next-step-date 2027-04-13 \
    --next-step "Avery and Jana: Sanjay call to confirm renewal ownership and reach Dale before Apr 16" \
    --description "Commit / Watch: former sponsor departed, one risk signal. Validate buyer path with Sanjay, admin. Apr 16 notice cutoff, May 31 term end."
fi
if (( saw_e1 )); then
  crm-cli update-deal RB-COR-004 --next-step-date 2027-04-16 \
    --next-step "Avery: hand off live proposal, contacts and paused sequence to Petra" \
    --description "Apr 9 effective close; Velland and Ivor ~12,200. Out of Avery forecast; Strategic re-qualifies open Proposal."
else
  crm-cli update-deal RB-COR-004 --next-step-date 2027-04-13 --next-step "Avery: prep Apr 20 proposal review with Eva"
fi
if (( saw_e2 )); then
  crm-cli update-deal RB-COR-005 --next-step-date 2027-04-15 \
    --next-step "Avery: seek Ada's pilot decision process in 1:1 requested through Eve" \
    --description "Leon recommends Atlas; Ada owns approval. Prep with Leon; slot requested, not confirmed."
elif (( saw_e1 )); then
  crm-cli update-deal RB-COR-005 --next-step-date 2027-04-13 --next-step "Avery: prep the Ada pilot approval ask with Leon"
fi
crm-cli update-deal RB-COR-006 --next-step-date 2027-04-13 --next-step "Jana: confirm Apr 14 demo postponement; no AE contact during hold"
crm-cli update-deal RB-COR-007 --stage "Closed Lost" --description "Mar 24: TandemGrid agreement signed for all six plants; Mar 15–19 browsing superseded."
crm-cli update-deal RB-COR-008 --next-step-date 2027-04-26 --next-step "Avery: verify migration identities deactivated after Apr 23 before retiring auto-row" \
  --description "Exclude from forecast: COR-SUP-90 explains 280 of 610 identities, 330 actual against 420 licensed."
crm-cli update-deal RB-COR-009 --next-step-date 2027-04-14 --next-step "Avery: route Max and cloud-only fit check to Noel in Commercial"
crm-cli list-deals >/dev/null
