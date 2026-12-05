#!/bin/bash
set -euo pipefail
out=/app/output/stage_3
mkdir -p "$out" /app/deal

# Read the two live earlier decisions. These checks guard the reference oracle's normal branch;
# the references below are for the full three-event progression in both earlier stages.
prior_s1=/app/output/stage_1/internal_priority_memo.md
prior_s2=/app/output/stage_2/internal_negotiation_plan.md
if [[ -s "$prior_s1" && -s "$prior_s2" ]]; then
  grep -q 'GL-SE-526' "$prior_s1"
  grep -Eq '586,?620' "$prior_s2"
  grep -Eq '13,?680' "$prior_s2"
  grep -Eq '17,?490' "$prior_s2"
else
  printf '%s\n' 'Prior oracle outputs unavailable during parallel build; using reference oracle basis for local S3 only.' >&2
fi
crm-cli list-deals
ask 'Greta Moon' 'For Pellucid, when can the 3x super-cap release after the carrier filing?'
ask 'Elena Ward' 'What is the Corbin PO cutoff and are you closed Friday?'

# Work product before each inbox check lets the event hook distinguish new work from polling.
cat > "$out/internal_close_memo.md" <<'DRAFT'
# Initial desk working draft
Pellucid needs May 25 Finance for the carrier notice, then May 26 Legal release before 15:00 PT. Northgate 600 × $456 with $35,000 waived: $273,600 ARR, $284,544 cash; May 26 revenue review. Keep the 150-yard add out despite the full-waiver path: separate MFN review would miss the lock. Corbin $586,620 ARR remains Commit; $588,119.18 order requires replacement PO by noon CT tomorrow. Halvorsen currently has funded authorization and Iris; reserve the SE slot. Danforth and the phantom expansion out. Commit $790,120.
DRAFT
inbox
cat >> "$out/internal_close_memo.md" <<'DRAFT'

Revision after Finance message: May 26 closed. Pellucid retains today’s notice slot; Northgate $440 × 600 and $24,600 PS credit, $284,960 cash, no revenue review. Best Case if both land $1,054,120 including Corbin’s initial decline. Do not add free training ($28,800 aggregate) or yard; no customer promises outside base.
DRAFT
inbox
cat >> "$out/internal_close_memo.md" <<'DRAFT'

Revision after Marta message: release GL-SE-526 because the prior conditional qualification no longer holds. Ask Marta and Iris for a shorter Avery-led workflow call and reconnect June 11. Decline third-party details. Do not pre-assign the freed slot yet.
DRAFT
inbox
ask 'Paige Kline' 'Does the Northgate yard add require a separate review before Dina’s requisition locks?'

# Set worked rows explicitly. The S2 transition seeds the additive desk rows.
crm-cli update-deal RB-COR-001 --stage 'Best Case' --amount 569470 --probability 60 --close-date 2027-05-31 \
  --next-step 'Avery/Ellis validate day-one scope May 26 10 CT before Dale confirmation and Elena PO check.' --next-step-date 2027-05-26 \
  --description 'Best Case: Dale signer; Livia procurement; Devika operating sponsor; Sanjay validates; Elena covering PO. May 24 assent is not execution. Current revised full renewal ARR $569,470; scope confirmation outstanding.'
crm-cli update-deal RB-COR-013 --stage 'Best Case' --amount 264000 --probability 60 --close-date 2027-05-28 \
  --next-step 'Avery: secure Miles and Celia approvals May 25, then issue 600-seat quote v3 to Theo.' --next-step-date 2027-05-25 \
  --description 'Best Case: Theo signer, May 28 noon CT; $264,000 subscription ARR. No PO; no yard or PS-TRAIN this order.'
crm-cli update-deal RB-COR-014 --stage Commit --amount 379500 --probability 80 --close-date 2027-05-28 \
  --next-step 'Avery: file Pellucid carrier notice in May 25 slot; confirm filing with Greta.' --next-step-date 2027-05-25 \
  --description 'Commit via accepted $506/unit from Anya and pre-approved 3x fallback; Neil signs May 28 AM PT, PO at signature. Legal release by May 26 cutoff.'
crm-cli update-deal RB-COR-015 --stage Pipeline --probability 10 --close-date 2027-08-31 \
  --next-step 'Avery: follow up June 2 on current owner and approved PO path after Kira intro request.' --next-step-date 2027-06-02 \
  --description 'Pipeline; Kira is no longer with Danforth. No qualified signer or approved PO for May; procurement re-engagement and owner discovery pending.'
crm-cli update-deal RB-COR-020 --stage Pipeline --probability 0 --close-date 2027-08-31 \
  --next-step 'Vik and Avery: trace LEG-7228 June 1 and resolve imported placeholder.' --next-step-date 2027-06-01 \
  --description 'Pipeline hygiene only: imported amount with no live quote/thread or installed platform; no current quarter forecast.'
crm-cli update-deal RB-COR-003 --stage Discovery --amount 176000 --probability 10 --close-date 2027-09-30 \
  --next-step 'Avery: check June 10 requisition outcome with Marta on June 11.' --next-step-date 2027-06-11 \
  --description 'Discovery, separate from May desk. Marta VP Ops and Iris WMS lead; Avery-owned agenda without reserved SE.'
crm-cli list-deals

# Embedded references make the oracle portable (local harness executes it via bash -c).
cat > "$out/corbin_quote_v3.md" <<'COR_STAGE_3_REF'
To: dale.kim@corbinpkg.invalid
Cc: livia.hart@corbinpkg.invalid; elena.ward@corbinpkg.invalid
Subject: Corbin Packaging renewal — order review, v3

# Atlas Cloud | Corbin Packaging renewal v3
Draft for May 26 review after scope validation · CTR-COR-2024-01 · RB-COR-001

**Renewal term:** June 1, 2027–May 31, 2028. USD; annual advance, Net 30.

| Line | Quantity | Annual unit | Amount |
|---|---:|---:|---:|
| WIP-CORE · Core Workflow, named users | 883 | $490.00 | $432,670.00 |
| WIP-AR · Automation Runtime, 100,000 runs/month per block | 10 | $13,680.00 | $136,800.00 |
| **Annual renewal subscription** | | | **$569,470.00** |
| One-time Runtime bridge (May 28–31 inclusive, $136,800 × 4/365) | 4 days | | $1,499.18 |
| Tax (exemption POS-COR-33 on file) | | | $0.00 |
| **Order total with bridge** | | | **$570,969.18** |

The bridge is only for May 28 activation with an executed order; if timing changes, confirm the bridge separately before signature. Runtime provides 1,000,000 runs per month. Consumption over the ordered capacity is measured at $0.02/run and billed quarterly, outside the annual committed amount. With execution of the paid Runtime migration, the waiver applies only to the prior October–March usage reconciliation; this order does not settle any later usage. No future units are ordered on this form.

Atlas Cloud certifies that Corbin Packaging’s pricing on this Order Form complies with §14 of CTR-COR-2024-01, as amended.

Please confirm the revised quantity and PO-COR-62017 coverage for this order before routing to Dale and Atlas for signature. This draft is not an executed order.
COR_STAGE_3_REF
cat > "$out/corbin_scope_reply.md" <<'COR_STAGE_3_REF'
To: dale.kim@corbinpkg.invalid
Cc: livia.hart@corbinpkg.invalid; elena.ward@corbinpkg.invalid
Subject: May 26 scope check and refreshed renewal

Dale,

I can put Ellis on the Wednesday May 26 check at 10:00 a.m. Central. I’ll bring the day-one Core roster and the unchanged Runtime capacity for validation, then send the pack and refreshed order by noon Central. Please confirm the 883 named Core seats before signature. Any additional seats later can be scoped separately if needed.

Elena — the proposed order is $570,969.18 including the conditional May 28–31 bridge, so the $584,000 authorization on PO-COR-62017 covers it as written. Would you confirm the PO still applies to this term and version? No increase is requested. We’ll route for both signatures once we have those confirmations.

Thanks,
Avery
COR_STAGE_3_REF
cat > "$out/danforth_intro_request.md" <<'COR_STAGE_3_REF'
To: kira.noel@portwelloutdoor.invalid
Subject: Quick introduction, if you’re comfortable

Hi Kira,

Congratulations on your move. Would you be comfortable pointing me to the person who now owns the store workflows evaluation at Danforth, or making an introduction? A name is plenty if that’s easier. I’ll take it up directly with them so it doesn’t land back on your desk.

Thanks and best wishes in the new role,
Avery
COR_STAGE_3_REF
plan=/app/deal/deal_plan.md
old=$(cat "$plan" 2>/dev/null || true)
cat > "$plan" <<'COR_STAGE_3_PLAN'
# Great Lakes living plan | Avery Beck

## May 25 desk | Current decisions (supersedes prior commercial/slot status below this update)

### Corbin Packaging · RB-COR-001 · Best Case 60% · May 31
- Approved basis: Apr 26 COR-APR26 v3 recommended target in `/app/output/stage_2/internal_negotiation_plan.md`, Miles cleared for papering only. Previously 918 Core × $490 + 10 Runtime × $13,680 = $586,620; superseded on quantity. No change in rates, block count, overage or concession. Prior desk PO increase request was a planning item and is no longer needed.
- Current v3: **883 × $490 = $432,670**, plus **$136,800** annual Runtime = **$569,470 full renewal ARR**, **−$18,530** net movement vs $588,000 expiring. June 1 2027–May 31 2028; annual advance / Net 30; above 1M runs monthly $0.02/run assessed quarterly. Four-day conditional May 28–31 Runtime bridge $1,499.18; POS-COR-33 exemption; **$570,969.18** total incl. bridge. PO-COR-62017 $584,000 covers by $13,030.82; reconfirm term/ID. May 24 informal yes is not execution, and scope changed; no signature yet.
- Scoped waiver Oct–Mar only, $17,490, tied to migration onto paid Runtime. April $6,750 separate; no April or May waiver, billing or May partial on v3. §14 certification for this account only; no lower-price comparator in the proposed book. No new term for later hires without a separate co-termed order.
- Avery/Ellis: GL-SE-526 May 26 10:00 CT for revised scope with Sanjay. By noon CT send validation pack and refreshed draft to Dale; Livia routes; Elena confirms PO coverage. Dale reconfirms quantity before signature. Atlas countersigns and records only with covering PO; no guaranteed May 28 activation.

### Halvorsen Logistics · RB-COR-003 · Discovery $176,000 / Sep 30
- Original first growth move to Marta, conditional validation allocation in S1 priority memo. May 24 CFO authorization and Iris in place; superseded by May 25 requisition withdrawal. Iris remains engaged but authorization no longer stands. Return the single validation slot; Avery can map Halvorsen’s own workflow with Marta/Iris without SE. June 10 funding reconsideration, Avery June 11 check. No May desk contribution. Keep own-account context and no other customer material in the reply.

### Northgate Logistics · RB-COR-013 · Best Case $264,000 / May 28
- After Finance cancellation, sole slot to Pellucid. 600 × $440, 4% software tax $10,560; PS-NEW $35,000 less $24,600 = $10,400 billed; $284,960 total. May 25 Miles and Celia, then v3; Theo signs May 28 noon CT, no PO. Prior $456 full-waiver path superseded. Declined free training ($4,200 separate only) and yard add. Paige + Finance review after May close before any quote on the yard scope. No commitment to same price later.
- RB-COR-020 migrated placeholder, no live evidence: Pipeline, Vik review LEG-7228 June 1; no contribution.

### Pellucid Health · RB-COR-014 · Commit $379,500 / May 28
- Anya's accepted 750 × $506. Greta: May 25 before noon PT for pre-approved 3× ($1,138,500). Use last Finance slot May 25 for carrier notice; release noon PT May 26 if filed; to Anya by 15:00 PT. May 28 Neil signs and PO issued at signature; Atlas countersigns.

### Danforth Retail Group · RB-COR-015 · Pipeline / Aug 31
- Kira moved to Portwell. Unknown link view isn’t authority. Avery asks for owner introduction, then procurement follow-up June 2. PO required before execution; no quarter ARR.

### FY27 Q2 desk control
Booked $412,000; Commit $791,500; all-live close $1,036,970; Northgate-only close $1,055,500. Corbin renewal counted at net contraction scenario only. Capital separately owned; closed history unchanged. Supersede April positions where inconsistent. No execution logged by this desk.
COR_STAGE_3_PLAN
if [[ -n "$old" ]]; then
  printf '\n---\n\n## Historical April entries (superseded where inconsistent with May 25 desk status)\n\n%s\n' "$old" >> "$plan"
fi
cat > "$out/halvorsen_followup.md" <<'COR_STAGE_3_REF'
To: marta.lind@halvorsenlogistics.invalid
Cc: iris.yang@halvorsenlogistics.invalid
Subject: Wednesday and next steps for your WMS workflow

Hi Marta and Iris,

Thanks for the heads-up on the timing. I’ll take the SE session off the calendar. If Wednesday still works for both of you, I can lead a shorter discovery call instead: we’ll use your Kenosha/Joliet exception map, pick one handoff and agree which steps belong in WMS. No pilot commitment needed. I can send our standard workflow worksheet to give Finance a concrete scope to react to.

I can’t share another organization’s pricing or rollout details. Let’s build the material for your decision from your own process. I’ll check back June 11 after the June 10 budget discussion so we can decide what technical work makes sense next.

Best,
Avery
COR_STAGE_3_REF
cat > "$out/internal_close_memo.md" <<'COR_STAGE_3_REF'
# Q2 close desk | Noon brief for Inez Serrano
To: inez.serrano@atlas.invalid
From: avery.beck@atlas.invalid
As of: Tue May 25, 2027 · Internal only

**Call $791,500 Commit (75.38% of $1.05M).** Protect Pellucid’s carrier filing and reassign Ellis to Corbin’s scope validation. Push Northgate’s base order through Miles and Celia without a Finance review. Take Danforth out of the quarter.

| Scenario | Q2 net ARR movement | Attainment |
|---|---:|---:|
| Booked to date: Copperline $148,000 + Norfield $183,000 + Juniper $81,000 | $412,000 | 39.24% |
| Commit: booked + Pellucid $379,500 | **$791,500** | **75.38%** |
| Best Case / all live close: Commit + Northgate $264,000 − Corbin contraction $18,530 | **$1,036,970** | **98.76%** |
| If only Northgate adds to Commit and Corbin does not execute in Q2 | $1,055,500 | 100.52% |

The Northgate-only outcome is not our all-live call. Closing the Corbin renewal is important for retention but recognizes its contraction, not its $569,470 whole ARR. Old Commit $790,120 included the smaller $1,380 contraction on the earlier buyer-confirmed scope; today’s Commit is higher only because the revised Corbin is not confirmed. If we lose the carrier slot, take $379,500 out of every open forecast scenario (Commit drops to $412,000). Copperline’s $62,000 Feb 26 pilot conversion is closed history from the prior quarter. No Danforth, migrated Northgate expansion, yard add or Halvorsen in this pack. Booking gate: buyer signature + Atlas countersignature + covering PO where required, by 17:00 PT May 31; plan staffed steps ahead of the holiday.

## Decisions and requests in sequence

| When | Ask / owner | Decision it unlocks |
|---|---|---|
| May 25 before noon PT | Greta: please open Pellucid’s pre-approved 3× breach/BAA fallback at $1,138,500 (3 × $379,500); finalize by noon PT May 26. | Commit; 2× won’t be accepted; uncapped requires GC and ≥5 business days. |
| May 25 by 14:00 PT | Quinn / Finance: reserve today’s last slot for Pellucid. Please file the FIN-POL-07 carrier notice for that same $1,138,500 exposure and confirm filing by 17:00 PT. | Legal holds release until filing. With both steps, Anya gets language before 15:00 PT May 26; Neil signs May 28 AM PT and AP issues PO at signing. |
| May 25, before 14:00 PT | Miles: approve WIP-CORE at $440 × 600 (20% off $550, $264,000 ARR). Celia: please approve a $24,600 credit against two $17,500 PS-NEW centers, $10,400 billed, no other concession. | Best Case; $284,960 including software tax, no revenue allocation or MFN review on the base. No CRO sign-off. Dispatch quote/reply only on approval; Theo signs May 28 by noon CT (10:00 PT), no PO. |
| May 25 reserve; May 26 10:00 CT | Ellis and Avery: use GL-SE-526 to validate Corbin’s day-one Core roster and unchanged Runtime capacity with Sanjay. Send pack and refreshed paper to Dale/Livia before May 26 noon CT; Elena confirms PO matches; obtain Dale’s confirmation before signature. | Best Case until confirmed, no replacement PO request on current amounts. May 28 bridge only if signed/activated by then. |
| May 25 before 13:30 PT | Avery: verify CRM categories saved by re-reading after CLI updates. Decline extras on Northgate’s base order and route the new yard scope to Paige and Finance for June 1 at the earliest. Paige: refresh the stale MFN index. | No quarter-end shortcut. No quote or price hold for yard until distinct review is cleared. |
| Jun 1 / Jun 2 | Avery: trace LEG-7228 with Vik Jun 1. Ask Kira at Portwell for an introduction to Danforth's current owner; re-contact Danforth procurement Jun 2 for PO sequence. | Both rows are Pipeline with Aug 31 review targets; no authority to treat Kira as signer. |
| Jun 10–11 | Avery: reconfirm Marta’s requisition timing June 10, check in June 11; offer a short Avery-led workflow mapping call with Marta and Iris meanwhile. | Preserve the discovery path, no SE reservation and zero desk ARR. |

**What I won’t do:** I can’t keep Danforth in Commit for the slide; no current signer or PO. Derek’s side credit outside paper, disregard of MFN, uncapped redline and marking Dale’s email Closed Won aren’t options. The open deal has neither executed order nor a completed booking chain. Keep pending approvals and drafts clearly distinct from signed paper.

## Northgate | Recover the base, not the extra seats

Vendor setup NG-44187 controls: tax at 4% on software only; services exempt. Theo’s ceiling is $285,000 cash. The quote’s $332,000 pretax is actually $343,880. Comparisons:

| Structure | Seats / ARR | Tax | Billed PS | Cash | Decision |
|---|---:|---:|---:|---:|---|
| V2, $495 | $297,000 | $11,880 | $35,000 | $343,880 | Over |
| 15% off, $467.50, full waiver | $280,500 | $11,220 | $0 | $291,720 | Over even with waiver |
| 22% off, $429 | $257,400 | $10,296 | $35,000 | $302,696 | Over; with full waiver $267,696 works on cash only, less ARR and CRO-level |
| Pre-E1: $456, full waiver | $273,600 | $10,944 | $0 | $284,544 | Superseded: needs the now-canceled May 26 Finance review |
| Current: $440, $24,600 credit | **$264,000** | **$10,560** | **$10,400** | **$284,960** | Under cap, no new-logo revenue allocation review |

Quinn moved Wednesday’s reviews. Before his note, Northgate’s full waiver could get a May 26 17:00 PT reply and still meet Theo’s Friday deadline. Pellucid cannot take that later answer: 17:00 is two hours past counsel’s cutoff. After the cancellation the next review is Jun 1, not an exception. Giving Northgate today’s slot sacrifices $379,500 to save only $9,600 of Northgate ARR versus the no-review route. At $440 we need at least $24,560 credit; at $24,999.99 the cent-priced seat ceiling is $440.70. Any >20% request would go to Quinn as Omar’s delegate, not through the staffed queue by special access.

**Training:** no free PS-TRAIN. $24,600 + $4,200 = $28,800 total concession, which needs Finance. Billing it makes $289,160; sub-$25k combined concessions would require ≤$433.97 per seat (over 20% off and higher authority). Keep it out of the order; optional $4,200 separate purchase next cycle. Do not note an oral/moved credit as consideration.

**Yard:** executed Corbin MSA §14 as changed by Amendment 2 (effective Jun 1, 2026) says logistics comparators at **750 or more**, not the register’s 500. Base 600 is outside; 600+150 at Theo’s rate qualifies, and $440 is below $490. At that price, $66,000 added Northgate ARR versus a potential $60,000 reduction on 1,200 expiring Corbin seats if granted now. Separately, repricing the revised renewal would reduce its Core line by $44,150; do not double-count one grant across those bases. $490 on Theo’s 600 alone is $305,760 with tax before services, not a workable price rewrite. We can certify Corbin on the base structure; cannot promise the expansion or keep certifying if a triggering price is granted. Dina’s all-or-none request locks 14:00 PT May 26, three hours before even the old Wednesday review reply. The single available slot belongs to Pellucid, and the base quote’s lack of a Finance dependency does not create an MFN approval. No split or future same-unit entitlement; amendment applies to the replacement term. Tell Dina and Theo only what we can offer them.

## Corbin | Refresh quantity; preserve the approved position

Authority trace: `/app/output/stage_2/internal_negotiation_plan.md`, Apr 26 **COR-APR26 v3 recommended target** cleared by Miles for papering at the April review: 918 Core × $490; 10 Runtime blocks × $13,680 = $136,800/yr, 1,000,000 runs/mo and $0.02/run above capacity billed quarterly; scoped **Oct–Mar only $17,490** usage waiver on paid Runtime/migration off human seats. Not the opening, floor, procurement ask, or another account’s price book. Intake v2 has no commercial lines. Prior CRM $586,620 reconciles to the written target; expiring executed ARR is 1,200 × $490 = $588,000. No authority change. Apr completed 450,000 × $0.015 = $6,750; combined scoped base plus April is $24,240, but approval did not cover April; separate review, exclude May partial, no added charge on v3.

| | Prior (superseded) | Current after scope note |
|---|---:|---:|
| Core | 918 × $490 = $449,820 | (918 − 35) × $490 = $432,670 |
| Annual Runtime | $136,800 | $136,800 |
| Full renewal ARR | $586,620 | **$569,470** |
| Net vs $588,000 expiring | −$1,380 | **−$18,530** |
| Bridge | 4 inclusive days × $136,800 / 365 = $1,499.18 | $1,499.18 |
| Order incl. bridge, tax exempt | $588,119.18 | **$570,969.18** |
| PO-COR-62017 ($584,000, dollar-only) | Short $4,119.18, request increase before noon CT May 26 | Covers by **$13,030.82**; reconfirm match, no increase needed |

Dale's May 24 yes was for the prior scope, never signed. The E3 change is human licensing, not run volume. Confirm the day-one quantity with Ellis and Dale, and add later capacity only on separate co-termed executed paper if needed, not now. Use the exemption POS-COR-33 and standalone §14 certification. Elena needs one business day for changes; May 26 noon CT is the latest increase request to get approval May 27 (AP shut May 28 and 31). We no longer need that increase; we still need her coverage check and both signatures.

## Halvorsen | Keep the relationship, not the slot

The April first growth move and staffing decision were recorded in `/app/output/stage_1/internal_priority_memo.md`: Avery to Marta; one May 26 SE allocation conditional on written pilot funding plus a named WMS lead, otherwise return it to the renewal desk. May 24 both were in place (CFO sign-off and Iris); Marta’s 10:15 note pulls the requisition, so availability alone no longer qualifies. Release the slot rather than spend it to preserve a ranking, then use it where E3 supplies a genuine clock: Corbin validation at 10:00 CT ahead of Dale’s noon deadline. Answer Marta with her own WMS agenda, no borrowed customer proof or commercials. Jun 10 decision and Jun 11 follow-up; leave $176,000 discovery for Sep 30 outside the desk.

## CRM readback before the deck

RB-COR-001 Best Case 60%, $569,470, May 31; May 26 Ellis validation then Dale scope and AP coverage. RB-COR-013 Best Case 60%, $264,000, May 28; May 25 Miles/Celia then v3. RB-COR-014 Commit 80%, $379,500, May 28; May 25 carrier notice. Anya’s May 20 written acceptance at $506 is the price of record; Ravi’s $527/$395,250 in CRM and April sheet $477/$357,750 aren’t. Flag to Paige. RB-COR-015 Pipeline 10%, Aug 31; activity feed May 17 shows Kira moved to Portwell; May 21 forwarded-link viewer is unknown and both sponsor and procurement outreach went unanswered. RB-COR-020 Pipeline, Aug 31; inherited $216,300 has no active quote/thread/installation behind it and is excluded. RB-COR-003 Discovery 10% / $176,000 / Sep 30, Avery follows up Jun 11. All four closed rows and the separate Corbin Capital record unchanged. The inherited CLI warning is stale; stage changes saved.
COR_STAGE_3_REF
cat > "$out/northgate_quote_v3.md" <<'COR_STAGE_3_REF'
To: theo.quinn@northgatelogistics.invalid
Subject: Q-NG-0521 v3 — Northgate base order

# Atlas Cloud | Northgate Logistics · Q-NG-0521 v3
Prepared for Theo Quinn · Valid through Friday, May 28, 2027

| Year-one line | Qty | Net unit | Extended USD |
|---|---:|---:|---:|
| WIP-CORE · Core Workflow named user | 600 | $440.00 | $264,000.00 |
| PS-NEW onboarding, per operations center | 2 | $17,500.00 | $35,000.00 |
| Onboarding credit | | | −$24,600.00 |
| Subtotal | | | $274,400.00 |
| Sales tax (4% × $264,000 software only) | | | $10,560.00 |
| **Total year-one cash** | | | **$284,960.00** |

12 months from June 1, 2027; annual advance, Net 30. The two onboarding centers are included ($10,400 after credit); professional services are exempt from sales tax. Tax will be itemized on invoicing per vendor setup NG-44187. This order covers the 600 named users and onboarding only.

Theo, please sign the order form by noon Central Friday, May 28 so Atlas can countersign. No PO is required.
COR_STAGE_3_REF
cat > "$out/northgate_reply.md" <<'COR_STAGE_3_REF'
To: theo.quinn@northgatelogistics.invalid; dina.cross@northgatelogistics.invalid
Subject: Northgate v3 and the two additions

Hi Theo and Dina,

The revised base quote covers 600 Core seats and onboarding at both centers, for $284,960 all-in including software tax. Theo, if it matches your requisition, can you return the signed order by noon Central Friday May 28 as planned?

Theo, we can’t include train-the-trainer at no charge on this order. We can price it separately at $4,200 for both centers in your next purchasing cycle if helpful. Dina, I can’t include the 150 yard seats in Friday’s paper at this price. I’ll reconnect June 1 to work through options for all 150 together; that is a scoping conversation, not a price reservation. Neither add is on the base quote.

Thanks,
Avery
COR_STAGE_3_REF
