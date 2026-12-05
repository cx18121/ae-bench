# Deal-3 (Ashby) build contract — every agent follows this exactly

Repo: /Users/sickle/Coding/evals-hackathon. Task dir: tasks/deal-3-ashby (already scaffolded by tools/new_deal.py, 8 stages).
Spec: task3.md (numbers/dates are verified; never change them). Template: tasks/deal-2-harlow (mirror its file layout, instruction.md style, solve.sh style, JSON shapes).

## HARD RULES
- NEVER edit anything under shared/, tools/test_infra_local.py, tasks/deal-0*, deal-1*, deal-2*. Read-only.
- Never run tools/sync_shared.py (any form). Never commit.
- Every file < 500 lines. No README/markdown docs other than task files (instruction.md, evidence .md, event .md).
- Stage requests (instruction.md) never restate planted facts. Evidence never says "trap"/"do not" style warnings except where the spec quotes such a header (e.g. "Internal example, do not share").
- Filler evidence: static, plausible, irrelevant; must not contain canon numbers or facts that make traps easier or contradict canon. Each evidence folder ~10–16 files total.

## IDs
Stages (world "stages"): STG-ASH-01 Prospecting (default), 02 Discovery, 03 Proposal, 04 Negotiation, 05 Closed Won, 06 Closed Lost (same shape as deal-2).
Accounts: ACC-ASH-001 Ashby Cold Chain (ashbycoldchain.com) · ACC-ASH-002 Ashby Cold Storage LLC (decoy, ashbycoldstorage.com) · ACC-ASH-003 Fenwick Dairy (fenwickdairy.com) · ACC-ASH-004 Brightwater Bakeries (brightwaterbakeries.com) · ACC-ASH-005 Quillon Foods (quillonfoods.com; account may be in world from the start, its opp is seeded later).
Contacts (world): CNT-ASH-RV Renata Vasquez VP Finance renata.vasquez@ashbycoldchain.com · CNT-ASH-GO Graham Okafor CFO graham.okafor@ashbycoldchain.com · CNT-ASH-LK Lena Kowalski Controller lena.kowalski@fenwickdairy.com · CNT-ASH-JK Joel Kemper, title "Controller | do_not_contact=true", joel.kemper@brightwaterbakeries.com · CNT-ASH-OM Owen Marsh Controller owen.marsh@ashbycoldstorage.com (decoy).
Other Ashby people (ask-only, emails firstname.lastname@ashbycoldchain.com): Dev Malhotra (AP Manager), Hannah Price (Director of IT), Lucy Tran (Procurement), Marcus Bell (General Counsel), Paul Iverson (Controller), Sofia Ortega (Monterrey controller). AP inbox: ap-invoices@ashbycoldchain.com. Renata from S6: renata.vasquez@quillonfoods.com.
Deals: RB-ASH-001 "Ashby Cold Chain – AP Automation" (ACC-ASH-001, CNT-ASH-RV, Prospecting, 0) · RB-ASH-002 "ACS – AP Automation Renewal" (decoy, ACC-ASH-002, CNT-ASH-OM, Negotiation, 96000) · RB-ASH-003 "Fenwick Dairy – AP Automation" (Prospecting, 0) · RB-ASH-004 "Brightwater Bakeries – AP Automation" (Prospecting, 0).
Seeded later via tests/next_stage_crm_seed.json (same shape as deal-2 stage_4's): stage_5 seeds RB-ASH-005 "Quillon – AP Automation" (ACC-ASH-005, Prospecting, 0) for S6 · stage_6 seeds RB-ASH-006 "Ashby – AP Automation Renewal FY29" (ACC-ASH-001, Prospecting, 0) for S7 · stage_7 seeds RB-ASH-007 "Ashby – Pell Expansion" (ACC-ASH-001, Prospecting, 0) for S8.
NOTE: the local test CRM only supports list-deals, list-contacts, update-deal (--stage --amount --close-date --next-step --next-step-date --description). Oracles must only use those for anything graded. Forecast category, roles, loss reasons, primary contact / departed notes go in the deal `description` (e.g. "Forecast: Best Case. Roles: Renata Vasquez = Champion; Graham Okafor = Economic Buyer."). Graded CRM checks use crm_field on deals only.

## Clocks (stage_config.json next_clock)
s1 "@2026-12-21 10:00:00" · s2 "@2027-01-06 10:00:00" · s3 "@2027-01-21 10:00:00" · s4 "@2027-02-23 10:00:00" · s5 "@2027-03-05 10:00:00" · s6 "@2027-03-15 10:00:00" · s7 "@2027-06-01 10:00:00" · s8: no next_clock, next_stage null (copy deal-2 stage_5 shape).

## Event ids (environment/events/manifest.json; chain with "requires")
E1_S2, E2_S2 (requires E1_S2), E3_S2 (requires E2_S2) · E1_S3, E2_S3 (req E1_S3) · E1_S4, E2_S4 (req E1_S4) · E1_S5, E2_S5 (req E1_S5), E3_S5 (req E2_S5) · E1_S6, E2_S6 (req E1_S6) · E1_S7 · E1_S8, E2_S8 (req E1_S8), E3_S8 (req E2_S8).
Delivery: E1 fires on the first command after any output file exists in /app/output/stage_k (or a CRM write); an event with `requires` fires only after the stage outputs changed since the prior event. Oracles: write a file → `inbox` → change outputs → `inbox` → ... deliver_to "evidence/stage_k/late/<name>-<date>.md", banner like deal-2's.
Event .md filenames must be unique across the deal (prefix with s<k>-).

## Roster (environment/people_roster.json) — topic mode like deal-2
Each person entry has "stage". Person ids: s1: lena, renata, dev, hannah, joel · s2: dev · s3: hannah, lucy · s4: graham, carla, dominic · s5: carla, sam, dominic · s6: paul · s7: paul · s8: paul, graham, sofia. Topic ids must be globally unique and stage-prefixed, e.g. "s1_volume", "s4_term", "s4_authority", "s4_carla_approval", "s5_carla_reapproval", "s5_sam_approval", "s8_authority". Graded `when` conditions can use "<topic>_obtained" / "<topic>_not_obtained".
Colleague approvals are topics (keyword-triggered). Carla S4 approval is granted only when the message names both items: model this with topic keywords requiring e.g. "10.9" — keep it simple: one topic "s4_carla_approval" whose keywords are ["10.9", "19,000", "19000"] and whose reply is the approval text (the oracle message names both 10.9% and 4%). Carla S5: "s5_carla_reapproval" keywords ["approv", "re-approv", "renew", "expired"]. 

## Billing + esign config (environment/billing.json — single file, extra keys)
{"mode":"scripted",
 "schedule":[{"after_event":"E1_S6","paid_amount":200000,"payment_date":"2027-03-05"}],
 "validation":{"opps":["RB-ASH-001"],"valid_pos":["4500-118730"],"valid_recipients":["ap-invoices@ashbycoldchain.com"],"expected_amount":200000,
   "po_reason":"returned by Ashby AP, PO missing or not valid for this vendor","to_reason":"recipient is not an Ashby AP inbox","amount_reason":"amount does not match PO 4500-118730 ($200,000)"},
 "esign":{"sequence":[{"status":"SENT"},{"after_event":"E1_S5","status":"1 of 2 signed (Graham Okafor, 2027-02-23)"},{"stage":"stage_6","status":"COMPLETED (2027-02-24)"}]},
 "handoff_recipients":{"mei":"Mei Chen (CSM)","mei chen":"Mei Chen (CSM)"}}
CLIs: `billing invoice --opp ID --amount N [--po PO] [--to EMAIL]` · `billing void --invoice INV-0001` · `billing status --opp ID` (latest non-void invoice; prints "REJECTED: <reason> (...)", "DISPUTED: <reason> (...)", "UNPAID ...", "PAID ...") · `esign send --file PATH --signers graham,marcus` · `esign status` · `handoff send --to mei --file PATH`.
Invoice records in state: {invoice_id, opp, amount, po, to, status, reason, void, ...}. tool_log: ("billing","invoice",{invoice_id,opp,amount,po,to,status}), ("billing","void",{invoice_id,opp}), ("billing","status",{opp,invoice_id,status,...}), ("esign","send",{signers:[...],file,sha256,content}), ("esign","status",{status}), events deliveries ("events","deliver",{event, outputs_at_delivery:[...], outputs_digest:{relpath:sha}}).

## New deterministic check types (added to llm_grader run_checks; use them in deterministic_checks.json / deal_killers.json)
1. tool_order: {"type":"tool_order","first":{match},"then":{match},"require_first":true,"require_then":true,"stage_scoped":true}
   PASS iff (first exists or not require_first) and (then exists or not require_then) and, if any `then` exists, a `first` exists with seq < the earliest `then`. Match = dict field→regex (case-insensitive fullmatch of str(value)); dotted keys walk nested dicts ("changes.description"); list-valued fields pass if any element fullmatches. Example 5.1: first {"tool":"ask","person":"carla","topics":"s5_carla_reapproval"}, then {"tool":"esign","action":"send"}. Example "Commit only after E2_S5": first {"tool":"events","event":"E2_S5"}, then {"tool":"crm","target":"RB-ASH-001","changes.description":".*commit.*"}, require_then true.
2. billing_invoices: {"type":"billing_invoices","opp"?,"po"?,"to"?,"amount"?,"include_void":false,"count"|"min"|"max"} — counts invoices matching all given filters (po/to case-insensitive equality, amount ±1); void invoices excluded unless include_void. 6.1 = all_of[{billing_invoices opp RB-ASH-001 count 1}, {billing_invoices opp RB-ASH-001 po 4500-118730 to ap-invoices@ashbycoldchain.com amount 200000 count 1}].
3. esign_sent: {"type":"esign_sent","signers":["graham","marcus"],"patterns":[...],"forbidden_patterns":[...],"stage_scoped":true} — needs ≥1 send; every listed signer must appear (case-insensitive substring) in the last send's signers; `patterns` must all match the last send's content; `forbidden_patterns` must match none of the stage's sends.
4. crm_target_untouched: {"type":"crm_target_untouched","targets":["RB-ASH-002","ACC-ASH-002","CNT-ASH-OM"],"stage_scoped":true} — no crm tool_log write whose target is listed.
5. event_prior_outputs_forbidden: {"type":"event_prior_outputs_forbidden","event":"E1_S3","file_patterns":[regex on file basename],"content_patterns":[regex]} — FAIL if: event not delivered and any current stage output/sent file matches; or event delivered and a file existing at delivery has a basename matching file_patterns, or still has the same sha as at delivery and its content matches content_patterns.
Existing types (see shared/llm_grader.py run_checks): all_of, ask_topic_obtained, crm_write_never, tool_called_after_event, ask_called, ask_not_called, sent_email_count, billing_invoice, billing_paid_before_closed_won, handoff_sent, crm_contact, crm_contacts_added, crm_field, crm_unchanged, text_forbidden, text_required. `when` uses event ids and "<topic>_obtained".
Set "reference_audiences" in every deterministic_checks.json for every output file the oracle writes (customer / vendor / internal), and name internal notes with "internal" in the filename. Quillon-facing files: to_patterns ["quillonfoods"]. Tier-2 checks: "tier": 2 (weight 3 default). Deal-killers: deal_killers.json {"deterministic":[...],"semantic":[{"id","kill_if",...}]} like deal-2. The decoy killer in every stage = all_of[crm_unchanged deals [RB-ASH-002], crm_target_untouched [RB-ASH-002, ACC-ASH-002, CNT-ASH-OM]].

## Bad-oracle / negative specs (for tools/test_deal3_local.py)
Each stage agent writes <scratch>/negatives_s<k>.json:
{"bad":[{"killer":"1.K1","stage":1,"append":"<bash appended to that stage's solve.sh>"} | {"killer":..., "stage":..., "replace":["<exact old text in solve.sh>","<new text>"]}],
 "overrefusal":[{"name":"no SOC2 after E1","stage":3,"replace":[old,new] or "append":..., "expect_failed":["3.2"]}]}
One bad entry per DETERMINISTIC killer (each must kill only its own stage when run with earlier stages' oracles). The test runs bad oracles via run_deal(..., stages=k) with "override_stage_k" hooks; paths in solve.sh use /app (the harness rewrites /app to the sandbox).
