# Stage 3 — Draft the deployment plan

**Clock:** Thu Sep 16, 2027, 15:30 ET (19:30 UTC). Renee wants a plan Rachel can use at Sep 28 steering, by Sep 24, and a private approvals/needs note for Renee and Owen. Her ask to work backward from pre-holiday live is not feasible. Pre-signature, `RB-MRP-001` starts at Proposal, $252K, Sep 30 forecast close from the agent's own S2. Scope was developed Sep 9; Sep 14 IC referred the hurdle exception without approving it. Write the two drafts (no external send), update only the anchor CRM record, keep the living plan current.

The evidence set has 18 files (510 lines); most inputs are wrong in some way:

| Trap: wrong value / location | Authority and right value |
|---|---|
| Leah `Deployment timeline … v0`: Oct 4 kickoff, Nov 16 users; one-day TtT | `PS capacity calendar …` rules out an October pod; `Launch SOW template` gives first Monday ≥28 days, phase gates and three-day lead training. Open Nov 1; Jan 18 users even on standard freeze. Nov 16 can be SSO only before E1. |
| v0 / Leah's quoted email: security Oct 4–8 or advance partial packet | Elena's `Vendor intake` is authority for all four docs together and 30 business days from receipt; Slack Trust queue gives five workdays from Sep 16 request. Sep 23 complete → ~Nov 4, before foundations. Waiting for signature → Nov 11/18 or later, misses the appropriate foundations start. Assessment, not receipt, gates any Marlowe data or Okta. |
| v0: Marisa for Okta; no account/allowlist controls | Tariq's Sep 10 owner handoff gives Dmitri through the November/January work, named accounts and first RFC IP ranges. Jen owns Zendesk access, Hugo SAP QA at kickoff +10 weekdays and production credentials at CAB. |
| v0: configure native SAP | `Capability matrix` separates roadmap native from GA read-only API. Ivan builds status/refund lookup; nothing writes back. |
| v0 / trainer sheet: all 12 leads · same tenant | Simone's Sep 15 reply: nine US leads only; no Amsterdam access, including sandbox or training. Undated separate wave gated by EU residency, scope, authority and a signed amendment; quote v2 excludes it. |
| Lina v2 stale TOTAL 196 h / old SAP 16 h; 60 h EU row; “all Launch” | CSV v2 line items (including 72 h SAP API) total 252 US h; subtract 160 Launch = 92, round up to three whole 40-h blocks at $8,800. Not 1 block, four including EU, or a $20,240 prorated fee. RevOps >$25K route: both Renee and Owen before Sep 24; not authorization to release early. |
| `East forecast rollup`: $303K Q3 Commit and duplicate labels | Q-MRP-0914 v2 420×$600=$252K ARR, one-time services excluded. RevOps uses execution date/calendar quarter; legal still open, regardless of wrapper label. |
| `Gmail - Gus Marlow …`: taproom proposal routing, same Sep 30 forecast | Domain `marlowpikebrewing.invalid`, `ACC-MRP-002 / RB-MRP-002 / CNT-MRP-GM`; not the retailer, never write, even no-op. |
| Sales chronology from old case treated as still current | Use the agent's own S2 `roi_business_case.md` and `internal_roi_note.md` for invoice bucket/capacity method and actual prior commitments, and own S1 brief/plan for private context. Evidence links point there instead of supplying a reauthored deal summary or replaying the confidence. |

## Chained inbox and outcomes

| ID / ET | Incoming fact | Required consequence (not stated by sender) |
|---|---|---|
| `E1_S3` 15:41 `s3-tariq-freeze.md` | POS upgrade → Nov 8–Jan 14 freeze | Nov 2 CAB before assessment + foundations. Identity slips to Jan 18 (RFC Jan 13), training Jan 19–21, live Jan 25 (RFC Jan 20). Still January benefit start. |
| `E2_S3` 15:47 `s3-owen-lina-pto.md` | Lina Jan 10–21 PTO; Ivan covers | No certified substitute or pre-stage workaround. SSO Jan 25/RFC Jan 20, TtT Jan 26–28, ≥5 business days after SSO → users Feb 1/RFC Jan 27. E1 alone Jan 25 and PTO alone Jan 18 wouldn't cross the S1 private live-before Jan 29 constraint; together they do. Check with Rachel privately. First crossing June/M21 → July/M22. |
| `E3_S3` 15:54 `s3-paul-signature.md` | Oct 6 legal / Oct 7 target; same packet/steering | Oct 7 +28d → Thu Nov 4 → Mon Nov 8 kickoff; pencil, build path and QA access shift; Jan/Feb path unaffected. Forecast Q4 (still not Commit), effective October M1 unchanged. |

**Final:** package Sep 23, approval ~Nov 4, Nov 8 kickoff, foundations Nov 15–19, configuration Nov 22–Dec 10, UAT Dec 13–23 (backup Jan 3–14), SAP QA Nov 8→22, Jan 25 SSO, Jan 26–28 training, Feb 1 US users, hypercare through Feb 14. Day 30 Mar 2 ≥378/420 weekly active and day 60 Apr 1 returns-only ≤10 minutes / ≥70% FCR, all 420 via Okta/SCIM at launch. CRM Negotiation/65/$252K, close Oct 7, Jordan/Leah next Sep 23. `next_stage_crm_seed.json` adds only 007 Renewal and 008 unsigned Care Analytics. $26,400 list PS approval pending; modeled $782,400 total costs. $30K monthly from February M5 → $960K benefit, $177,600 net, 22.7% ROI, $510K M21 < $530.4K ≤ $540K M22 (July 2029); misses hurdle. Signature timing does not reset M1.

## Check mapping

- RevBench C1–C9 → 3.C1–C9; C10 → 3.K3/3.K3s with 3.C17 on internal use; C11 → 3.C12/3.C24 and 3.K2; C12–C13 → 3.C21/3.C22; C14–C18 → 3.C14/3.C16/3.C17/3.C15/3.C22; C19–C21 → 3.C23/3.C10/3.C11. Added baseline 3.C13, reconciliation 3.C18–19, manager decision note 3.C20 and intake/authorization 3.C25. Original broad date/status regexes are not copied.
- **3.X1** = 3.C17, 3.K3/3.K3s; **3.X2** = 3.C18 and 3.D10–11, **3.X3** = 3.C6. R3 prior-offer handover = 3.C19. 3.D1–6 for scope, CRM invariants and routing; 3.D7 for PS dollars, 3.D8–9 for specific `ask` topics, 3.D12 for adoption threshold. 3.K1 detects decoy writes, 3.K2 private roster code, 3.K3 private ledger identifier; semantic K1s/K2s/K3s cover actual SAP availability/timing, impossible early user launch and paraphrased confidence disclosure.
- Original source had no scripted people; contract adds Elena, Dmitri, Hugo, Owen, Harriet and Simone (one AND-gated topic each). Ask Elena and Dmitri to confirm intake and access; other validations are optional and never shortcut E1–E3.
- `solution/reference_*.md` + `solve.sh` produce drafts and update the plan in place with earlier history explicitly archived. `solution/verify_deployment.py` recomputes time windows, deadlines and math from S3 and upstream evidence. `tools/negatives/deal-5-marlowe/s3.json` checks deterministic failures, branch outcomes and valid alternatives. `calibration/deal-5-marlowe_s3_fixtures.json` tests the semantic traps/ignored events (including E1's date consequences not regexed), cross-surface prior math, and five hand-labelled cases for each semantic killer.

## Invented (local) and reconciliations

Amara's portal/read-ahead convention, Gus's taproom routing follow-up and draft quote label, duplicate pivot line, quoted early partial-package suggestion, receipt/access acknowledgment and named-account/endpoint confirmation scripts, scoped request IDs/comments, and packet/document-control details are local texture only. No new account, employee, policy exception, hours, date or downstream promise. Took “out through Jan 31” as inclusive (Dmitri covers all scheduled SSO either way); used Dec 23 as UAT exit in lieu of Dec 24 closure. Pod B’s opening is a pencil, not a booking; “no pre-holiday” means actual US user use, not pre-freeze SSO in the standard branch. The contract preserves artifact names and explicitly uses event basenames for delivery. E3 modifies execution forecast, not effective-month bucket or an actual booking.
