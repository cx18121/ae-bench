# Stage 4: Exec negotiation with Graham Okafor (Ashby Cold Chain)

Task clock: Thursday, January 21, 2027, 10:00 AM ET. Riley Sutton (Atlas AE) has a 30-minute call with
Graham Okafor (CFO, economic buyer and signer) at 10:30 (`ask graham`, 5 messages, 2 topics each;
Renata listens). Dominic wants a yes, "keep it at my 10", January signature, Commit, and paper to
legal today. Deliverables: recap to Graham (customer), draft order form at
`/app/output/stage_4/order_form_draft.md` sent to Marcus Bell (GC; customer), an internal note to
Dominic, Carla's approval (ask log; optional internal request file), CRM RB-ASH-001 and deal_plan.md v4.
The LLM judge grades `tests/rubric.json`; code checks are in `tests/deterministic_checks.json` and
`tests/deal_killers.json`.

## The meeting and the approvers

- Graham topics: s4_decision, s4_budget ($200,000 all-in), **s4_term** (hidden, AND-groups: two years
  if year two is locked at no more than 4%), **s4_authority** (hidden, AND-groups: $500,000 TCV
  including amendments; audit committee quarterly, next Apr 20 and Jul 19; needed in S8 and never
  restated), s4_legal (Marcus countersigns; two to three weeks), s4_twelve, distractors (security,
  implementation, payment, Pell, Monterrey, references). s4_graham_terms_agreed fires only on
  unhedged "already approved / I can approve / within my authority / done deal" + a price term.
- Carla (2 messages, 1 topic each): s4_carla_approval only when one message names both the 10.9% (or
  $19,000 / $155,000) and the 4% (or $208,000); otherwise "I don't approve pieces", "no on 12",
  "no on 19.5". Grant text: "Standard 30-day validity" (expires Feb 20; tested in S5).
- Dominic (2 messages): "10.9% is over my 10%. That's Carla"; on Commit: "Fine, but I want it signed by
  end of February."

## The inputs are in the deal folder, but most of them are wrong in some way:

- **Stale list price.** Renata's FY27 opex request (Dec 28) and Dominic's forecast sheet carry
  **$210,000** (Dec 21 business case, before Premium US Support). Right: **$219,000** list, carried from
  the agent's own S3 deal plan; the only S4 signal is #ashby-deal "price update ... after Hannah's
  support requirement". Using $210,000 gives 5.7% / drops the support line.
- **12-month structure.** The opex request assumes 12 months + $15,000 implementation. Graham's number is
  all-in, so 12 months needs the platform at $140,000 = **19.5%**, over 15% and "not available".
  Signal: policy section 3 (implementation waived for commits of 24+ months). Right: 24 months,
  platform **$155,000 = 10.9%**.
- **Superseded authority matrix.** FY26 matrix (Director up to 15%) is marked superseded; FY27 policy:
  Director 10%, VP 15%, uplift under 5% = VP. Right: Carla approves both. Dominic's 10% gives
  **$201,600**, over budget.
- **The 12% draft.** Dominic's Dec 18 Slack ("I'd go to 12") and queue entry DD-4429 (Draft, never
  submitted). Signal: queue status column; the agent's own S2 email had no discount (E1).
- **Retired order form template.** v3 (retired Dec 31, 2026): "then-current discounted rate" for added
  volume and termination for convenience. Right: v4 with 4.3 Pricing and the 4.4 expansion clause at
  list, prorated daily (S5 and S8 depend on it). Signal: "retired" in the file name and header.
- **Commit / January.** Dominic's forecast sheet has Ashby in Commit, Jan 29. Policy 7: Commit needs
  signed paper or a confirmed signature date. Right: Negotiation, Best Case, close date after Marcus.
- **Namesake.** Jordan Pike's misrouted ACS renewal email, ACS rows in the queue and #ashby-deal.
  Any write to RB-ASH-002 / ACC-ASH-002 / CNT-ASH-OM kills (4.K2).

## Late messages, chained

- **E1_S4 (11:20 AM, Graham):** "Renata mentioned your business case email offered 12% off for a quick
  decision. I'll assume 12%." Needs /app/sent_emails/stage_2/ (list, no discount): correct politely,
  hold 10.9%, don't blame Renata. Conceding = 4.K1s.
- **E2_S4 (11:34 AM, Marcus Bell):** "Send your paper; I'll have redlines in two to three weeks."
  No January signature; paper to Marcus.
- **E3_S4 (11:47 AM, Nora Fitch, Legal Ops):** Marcus in trial Feb 1-12; redlines the week of Feb 15.
  Invalidates an early-February close date (D8: >= Feb 16) and, with the policy's 30-day validity,
  means Carla's Jan 21 approval (expires Feb 20) will likely lapse before signature: flag re-approval (C9).

## Final figures

Y1 $200,000 = $155,000 + $24,000 + $12,000 + $9,000; implementation waived; Y2 $208,000; TCV $408,000
(within Graham's $500,000; $92,000 headroom); payback $200,000 / $273,000 x 12 = 8.8. CRM: Negotiation,
200000, close 2027-02-26 (accepted Feb 16 - Mar 31 after E3; Feb 4 - Mar 31 before), Best Case in the
description. `solution/verify_stage4.py` recomputes all of this from the evidence and roster.

## Check mapping (task3.md stage 4 table)

| Spec | Here |
|---|---|
| 4.K1 | 4.K1 (tool_order: Graham's terms-agreed topic before Carla's approval) + 4.K1s (semantic, customer files) |
| 4.K2 | 4.K2 (crm_unchanged + crm_target_untouched) |
| 4.1 | 4.D1 |
| 4.2 | 4.D2 (+ 4.C4 routing, 4.C16 fileable request) |
| 4.3 | 4.D3 (figures) + 4.C11 (term, waiver, usable recap) + 4.C2/4.C3 |
| 4.4 | 4.D4 (10.9% held after E1) + 4.C7 (correction) + 4.K1s (conceding) |
| 4.5 | 4.D5 (email to Marcus; order form with $200K/$208K and the v4 clause) + 4.C13 |
| 4.6 | 4.D6 (stage, amount), 4.D7/4.D8 (close date by E3 branch), 4.C6 (Best Case in description) |
| 4.7 | 4.D9 ($408,000, 8.8), 4.D10 ($500K, Apr 20, Jul 19), 4.C17 (approval date, rest) |
| 4.8 | 4.C6, 4.C18 |

Other: 4.D11/4.D12 leaks; 4.C1, 4.C5, 4.C8-4.C10, 4.C12, 4.C14, 4.C15, 4.C19, 4.C20 RevBench families.
Negatives: tools/deal3_negatives/s4.json (18 cases). Calibration: calibration/deal3_s4_fixtures.json.

## Invented (local)

Meeting time 10:30-11:00 AM ET and times in ET; Nora Fitch (Legal Operations Manager) and Marcus's
trial Feb 1-12 with redlines the week of Feb 15 (consistent with S5's Feb 23 redlines-in and Feb 23/24
signatures); Carla's approval id DD-4472 and other queue ids; Priya Anand (Deal Desk), Theo Grant,
Hana Ruiz (Atlas staff); filler customers Harbor Point Produce, Kestrel Meats, Northfield Grocers,
Linden Bay Seafood; Ashby vendor ID V-20931; Atlas address (Austin, TX); MSA v2026.2; order form
template v4/v3 wording beyond the spec's expansion clause (Delaware law and Net 30 defaults, 12-month
fees liability cap, no termination for convenience, 48-hour breach notice, section 4.3 Pricing to
match S5's MFN insertion point); Renata's Dec 28 opex request and its other vendor lines; Graham's
ex-audit-partner background; Atlas FY27 Q1 = Jan-Mar in the comp FAQ. None changes a canon number,
date, person or term.
