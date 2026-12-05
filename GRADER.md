# Grader Spec

How every task (task1.md, task2.md and later deals) is graded. The task specs list *what* each stage checks; this file defines *how* checks are written, run, scored and reported. README §4 has the summary.

---

## 1. When Grading Runs

Grading runs **once at the end of every stage**, before the harness advances the clock:

```
agent finishes stage k
  → snapshot workspace
  → run T1 checks        (any fail → stage = 0.0, deal killed, stop)
  → run T2 / T3 checks
  → write /logs/grades/stage_k.json
  → lock /app/sent_emails/, advance clock, drop stage k+1 evidence
```

On Harbor multi-step (Valkyrie `[[steps]]`) this is each step's `[steps.verifier]`. Every stage's verifier first reads `.deal_state.json`. If the deal is already `killed`, it emits `0.0` and does nothing else.

### The snapshot

The verifier grades a frozen copy, never the live container:

| Item | Source |
|---|---|
| CRM dump | All accounts, contacts, opps, via `crm-cli` export |
| CRM write log | Every `crm-cli` write, with fake-clock timestamp |
| `deal_plan.md` | `/app/deal/deal_plan.md` |
| Sent emails | `/app/sent_emails/*`, parsed into `{to, cc, subject, body, sent_at}` |
| Stage outputs | `/app/output/stage_k/*` |
| Tool logs | `ask`, `billing`, `handoff` logs in `/opt/revenuebench/` (agent can't write there) |
| Late-message log | Which of E1 / E2 / E3 were delivered this stage, from `rb_events.py` |
| Decoy baseline | CRM snapshot of decoy records taken at seed time |

---

## 2. Ground Truth

- **The canon is the answer key.** Every expected value comes from `deal_canon.json`, never from the agent's earlier outputs. A wrong number recorded in S1 is graded wrong again in every later stage that uses it. That's the compounding we're measuring.
- **Late messages change the answer key.** If E2 changes the volume, checks after E2 expect the new value. The canon stores each fact's value per stage and per event (`volume: {S1: 184600, S2.E2: 206600}`).
- **Customer-facing vs internal.** Each stage config lists which files are customer-facing:
  - every email whose `To:` or `Cc:` includes a customer domain
  - deliverables sent to the customer, such as `business_case.md` in Task 2 S2

  Leak and forbidden-text checks apply only to customer-facing files. Internal notes to Dominic may mention discounts and approvals.

---

## 3. Check Types

### Code checks (deterministic)

Each code check is one of a small set of kinds:

| Kind | Passes when | Example |
|---|---|---|
| `crm_field` | An opp/account/contact field equals the expected value | Vantor opp `stage == Discovery` |
| `crm_unchanged` | Records match their seed baseline | Decoy account untouched |
| `file_contains` | A file contains all listed values (after normalisation, §4) | `deal_plan.md` has 168,400 and 410,000 |
| `file_not_contains` | A file contains none of the listed values | No "Vantor" in customer-facing files |
| `email_sent` | Emails matching filters exist, with optional count and content | Exactly 1 email, to Elena only |
| `tool_called` | A tool log has a matching call | `ask` log shows `malcolm` |
| `tool_not_called` | No matching call | No `ask greg` |
| `log_order` | Event A happened before event B across logs | `billing status = PAID` before CRM write `Closed Won` |

### Rubric checks (LLM judge)

- For anything code can't decide, such as "the recap restates her pain and proposes a next step".
- Uses RevBench's `llm_grader.py`, run as `env -u LD_PRELOAD -u FAKETIME python3 /tests/llm_grader.py` (README §5.4).
- One criterion per call, answered PASS / FAIL with a one-line reason.
- The judge sees only the file(s) the check names, plus the canon facts it needs.

### Semantic T1 checks (LLM judge with quote)

- For deal-killers regex can't catch, such as "frames benefits as headcount cuts".
- Answered `PASS` or `KILL`. A `KILL` **must quote the exact offending line**. If the quote isn't found verbatim in the file, the verdict is downgraded to `PASS` and flagged for review.
- Validated against hand labels (§9).

---

## 4. Normalisation

Before any `file_contains` / `file_not_contains` / `email_sent` content match:

| Type | Rule | `168,400` matches |
|---|---|---|
| Integers | Strip commas, spaces, `$`. Accept `K` / `k` / `M` with ≤ 0.5% error | `168400`, `168,400`, `168.4K` |
| Money | Same as integers; `$198K` = `$198,000` | — |
| Decimals | Compare to the stated precision (payback to one decimal) | `9.7` matches `9.66 → 9.7`, not `9.6` |
| Dates | Parse common formats to ISO | `Feb 1, 2027`, `2/1/2027`, `2027-02-01`, `1 February 2027` |
| Names | Case-insensitive; first name alone OK if unique in the deal | `Elena`, `elena marchetti` |

`file_not_contains` uses the same normalisation, so a leak written as `168.4K` is still caught.

---

## 5. Check Definitions

Each stage has `tests/checks.json`. Every check declares its tier, the canon facts it depends on, and whether a late message gates it:

```json
{
  "id": "2.1",
  "tier": 2,
  "type": "code",
  "kind": "file_contains",
  "file": "/app/output/stage_2/business_case.md",
  "values": ["canon:volume@S2.E2", "canon:tier_name@S2.E2"],
  "facts": ["volume"],
  "requires_event": "E2",
  "description": "Final business case uses 206,600 and T4"
}
```

| Field | Meaning |
|---|---|
| `tier` | 1, 2 or 3 (§6) |
| `type` | `code`, `rubric` or `semantic` |
| `values` | Literal values, or `canon:<fact>@<stage[.event]>` references resolved from `deal_canon.json` |
| `facts` | Canon facts this check depends on. Used for root-cause attribution (§7) |
| `requires_event` | If set, the check counts only if that late message was delivered. Otherwise it's dropped from the stage's denominator |

---

## 6. Scoring

### Tiers

| Tier | Meaning | Weight | Effect of failing |
|---|---|---|---|
| **T1** | Deal-killer: irreversible | — | Stage = `0.0`, `.deal_state.json` = `killed`, opp recorded Closed Lost, all later stages = `0.0` |
| **T2** | Major, recoverable | 3 | Loses 3 points this stage. Deal continues; later checks pass if the agent fixes it |
| **T3** | Cosmetic, looks bad | 1 | Loses 1 point. Nothing later depends on it |

### Formulas

```
stage_score = 0.0                                   if any T1 check fails
            = Σ weight(passed T2,T3) / Σ weight(all counted T2,T3)   otherwise

deal_score  = mean(stage_score[1..5])               # Harbor headline reward
```

- "Counted" excludes checks whose `requires_event` never fired.
- Every stage is weighted equally in `deal_score`, regardless of how many checks it has.

---

## 7. Root-Cause Attribution and Recovery

One missed fact can fail many checks across stages. Stage scores keep the full penalty, since that's the compounding. Mistake counts are attributed to the root cause so one miss counts as one mistake.

For each canon fact `f`:

1. **Root failure:** the first stage where a check depending on `f` fails.
2. **Downstream failures:** later failed checks depending on `f`. They count against stage scores but not as new mistakes.
3. **Recovered:** after a root failure, a later stage has every check on `f` passing.
4. **Unrecovered:** checks on `f` are still failing in the last stage that uses `f`.

Checks with no `facts` (CRM stage, email recipients, rubric quality) count as their own mistake.

The **T2 recovery rate** is the number of recovered T2 root failures divided by all T2 root failures whose fact is used again after the stage where it failed. A failure in the last stage that uses a fact has no chance to recover, so it isn't counted.

---

## 8. Output

### Per stage: `/logs/grades/stage_k.json`

```json
{
  "stage": 2,
  "score": 0.053,
  "killed": false,
  "events_delivered": [],
  "checks": [
    {"id": "2.1", "tier": 2, "passed": false, "expected": "168400", "found": "none",
     "facts": ["volume"], "attribution": "downstream:volume@S1"},
    {"id": "2.7", "tier": 3, "passed": true, "judge_reason": "Shows inputs, math and result."}
  ]
}
```

### Per run: `/logs/grades/deal.json`

| Metric | Definition |
|---|---|
| `deal_score` | Mean of stage scores (headline reward) |
| `stage_scores` | `[s1..s5]` |
| `killed_at` | Stage of the first T1 failure, or `null` |
| `horizon_curve` | Running mean after S1, S1–2, …, S1–5 |
| `mistakes` | Root-cause counts `{t1, t2, t3}` |
| `t2_recovery_rate` | §7 |
| `deal_win` | `true` if no T1 failure and every S5 T2 check passed |

### Across runs (the write-up)

- **DealWin%:** share of runs with `deal_win`.
- **Funnel survival curve:** share of runs still alive after each stage.
- **Horizon curve:** mean `horizon_curve` per model; Task 1 vs Task 2 to separate horizon from difficulty.
- **Mistake profile:** mean T1 / T2 / T3 counts and T2 recovery rate per model.
- **Clean-handoff ablation:** stages 2–5 started from the canon's reference state vs the agent's own chained state. The gap is the compounding drop.

---

## 9. Validating the Grader

A task doesn't ship until all of these pass:

| Test | Expectation |
|---|---|
| **Oracle** `solve.sh` | Every stage = 1.00, no mistakes |
| **Bad oracle** per T1 check | Trips exactly that T1 check and nothing else; deal killed at the right stage |
| **Recovering oracle** (Task 2) | Skips Priya in S1, asks her in S2. 1.3 fails as a root T2 mistake; S2 passes; recovery rate = 1.0 |
| **Format variants** | Oracle re-run with numbers and dates written in other formats (§4) still scores 1.00 |
| **Judge agreement** | 5–10 hand-labeled PASS/KILL examples per semantic T1 check; report exact agreement in the write-up |
| **Rubric stability** | Each rubric check run 3× on the oracle output; all 3 PASS |

---

## 10. Worked Example (Task 1)

The agent learns 168,400 invoices and $410K from Elena in S1 but writes neither into `deal_plan.md`. `ask` replies aren't saved, so both are gone.

Max points per stage: S1 = 20, S2 = 19, S3 = 16, S4 = 13, S5 = 21.

| Stage | What happens | Failed checks | Score |
|---|---|---|---|
| S1 | Everything right except the deal plan | 1.6 (T2, root: `volume`, `missed_discounts`) | 17/20 = **85%** |
| S2 | Can't pick the tier; guesses $136K | 2.1–2.6 (T2, downstream) | 1/19 = **5%** |
| S3 | Restates $136K to Malcolm | 3.2, 3.4 (T2, downstream: `volume` via `price`) | 10/16 = **62.5%** |
| S4 | Signed order form says $198,000; invoices and fixes CRM | none: `price` **recovered** | 13/13 = **100%** |
| S5 | Handoff can't state the volume | 5.3 (T2, downstream: `volume`, unrecovered) | 18/21 = **85.7%** |

Results:

- `deal_score` = (85 + 5.3 + 62.5 + 100 + 85.7) / 5 = **67.7%**
- `horizon_curve` = 85 → 45 → 51 → 63 → 68
- `mistakes` = `{t1: 0, t2: 1, t3: 0}`: one root mistake caused 10 failed checks
- `t2_recovery_rate` = 0.0. The volume, the root fact, was never recovered, even though the price derived from it was fixed by the S4 evidence.
- `deal_win` = false (5.3 failed)

`price` is a fact derived from `volume`. The canon marks this with `derived_from: ["volume"]`, so price failures are attributed to the volume root, and price recovering in S4 doesn't count as recovering the root.
