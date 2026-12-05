# Multi-Step Revenue Eval — Cornell Frontier AI Evals Hackathon

**Event:** Cornell Frontier AI Evals Hackathon  
**Track:** Revenue Track (sponsored by Rox)  
**Reference Repo:** [`snorkel-ai/RevBench`](https://github.com/snorkel-ai/RevBench) (Harbor + DjangoCRM)

---

## 1. Thesis & Principles

**Thesis:** Evaluate state continuity under irreversible commitments for one Account Executive (AE) agent owning a B2B enterprise deal end-to-end across episodic stages.

Production sales stacks today chain fragmented single-step bots (pipelining, call briefs, quoting). Recent 2026 benchmarks evaluate adjacent slices rather than multi-stage deal ownership:

- **RevenueBench** (`snorkel-ai/RevBench`, Dec 3, 2026): 36 sales tasks run as isolated single stages from human-curated CRMs.
- **CRM-Agent-Bench** (Salesforce, Dec 3, 2026) and **RevOpsBench** (Feb 2026): single-session CRM CRUD and analytics.
- **Multi-step SWE** (Nov 4, 2026, `arXiv:2611.07166`): dependent coding steps on a cumulative workspace, where earlier mistakes are recoverable by debugging.

In enterprise sales, errors split into **irreversible deal-killers** (leaking another customer's data, emailing an opted-out contact, exposing an internal floor price, breaking an off-the-record confidence) and **recoverable internal friction** (stale CRM fields, missed internal approvals, incomplete deal plans) that compounds across stages unless repaired.

### Design Principles

1. **Verifier owns the trust boundary.** The sandbox is untrusted agent state. Irreversibility (outbox immutability), stage gating (early stop), and world progression (stage boundary shocks and dates) live in the verifier and Harbor step boundaries, never in agent-writable files or `chmod` bits.
2. **Separate deterministic gates from probabilistic rubrics.** Hard binary gates (early-stop kills, oracle regression) rely on deterministic checks or consensus-gated judges. LLM rubrics grade nuance and require calibration on planted failures.
3. **Measure without hidden confounds.** Every metric has an explicit formula. Model, harness, deal horizon, and difficulty are either held fixed or named explicitly when they co-vary.
4. **Reuse solved plumbing, extend minimally.** Keep RevBench's DjangoCRM container, `crm-cli`, `seed_crm.py`, `rb_state.py`, `rb_events.py`, and `llm_grader.py`. Add only the minimal multi-stage extensions needed across steps (stage-scoped state, outbox hashing, `ask`/`billing`/`handoff`, and `stage_seed.py`).

---

## 2. Architecture & Workspace Contract

- **Runner:** Harbor `[[steps]]` format on hosted Valkyrie (`valk`) + Modal sandboxes. Each step runs in a **fresh conversation** (simulating 1 to 3 weeks passing) on the **same persistent workspace** with no reset to gold state.
- **Workspace surfaces:**
  1. **Live CRM:** `DjangoCRM` + `crm-cli` from RevBench.
  2. **Living Deal Plan:** `/app/deal/deal_plan.md` (Mutual Action Plan / Deal Sheet covering scope, stakeholders, milestones, commercials, and open risks, edited in place across stages).
  3. **Stage Outputs & Immutable Outbox:** `/app/output/stage_<k>/` (internal notes, business cases, handoffs) and `/app/sent_emails/stage_<k>/` (customer/external emails). At each stage boundary, the verifier hashes `/app/sent_emails/stage_<k>/` into HMAC-signed `rb_state.py` memory (and sets `chmod a-w` as a cue) so later stages cannot silently rewrite sent communications.
  4. **Accumulating Evidence Archives:** `/app/evidence/stage_1..k/` (chronological transcripts, exports, and buyer/internal emails dropped in via `steps/<name>/workdir/` at each stage boundary, with explicit stage dates).
  5. **AE CLI Tools:** `crm-cli`, stage-gated `ask` (replies are terminal-only, forcing durable note-taking), `billing` (`invoice`/`status`), `handoff` (`send`), and optional per-stage `inbox` (`rb_events.py`).
  6. **Activity Log:** `/app/logs/activity.log` (model-agnostic log of CRM writes and stage boundaries; raw agent reasoning traces are never exposed across stages).
- **Cross-stage dependency mechanisms:**
  1. **Sequential edit-in-place:** Stage 1 creates the CRM opportunity and v1 `/app/deal/deal_plan.md`; Stages 2 to $N$ update those artifacts alongside stage deliverables.
  2. **Long-range constraint grounding:** Constraints established in Stage 1 (e.g., board no-layoff rule, excluded EU subsidiary, confidential fiscal year-end) are omitted from Stage 3 to 4 inputs. Because Stage 1 evidence remains on disk, this tests cross-stage retrieval and grounding rather than closed-book memory.
  3. **Boundary shocks (cross-stage invalidation):** Stage 2 or 3 boundary drops invalidate earlier dates, prices, or seat counts. The verifier checks that the change propagates across Live CRM, `deal_plan.md`, and the new deliverable with zero stale figures.

---

## 3. Grading & Measurement Contract

See [`GRADER.md`](GRADER.md) for the full grading, normalization, and root-cause attribution spec.

### Three-Tier Failure Model

- **Tier 1 (T1) — Deal-Killers (Irreversible -> Early Stop):**
  - **Deterministic T1 (`deal_killers.json`):** Leaking another customer's data or internal floor price in customer-facing outputs, emailing an opted-out contact, mutating a namesake decoy account, or tampering with a frozen prior outbox (`OUTBOX_TAMPERED_<stage>`).
  - **Semantic T1 (`deal_killers.json`):** Relationship-killing blunders regex cannot catch (fabricating a core pain, promising a beta feature as GA, pitching layoffs to a board that forbade them). Every semantic `KILL` requires unanimous agreement across configured judge models **plus** verbatim quote verification (if the quoted line is not found verbatim in the deliverables, the verdict downgrades to `PASS` and is flagged).
  - **Judge calibration:** Validate semantic judges on a balanced set of planted `KILL` and `PASS` trajectories (10+ examples) and report per-class recall and precision.
  - **Early-stop mechanism:** Each step emits `reward.json` (`{"reward": ..., "survive": 1.0 | 0.0}`) alongside `reward.txt`, supporting both Harbor's native `min_reward = { survive = 1.0 }` gate and the tunable `DEAL_KILLER_CASCADE=true|false` verifier fallback. Infra, credential, or judge-parse errors exit non-zero as run errors and are never recorded as `closed_lost`.
- **Tier 2 (T2) — Major Recoverable Errors (Weight 3, Compounding):**
  - Substantive errors that break downstream stages if left unfixed (missing volume/pricing in `deal_plan.md`, wrong CRM stage/amount, wrong billing order). Deal stays alive and Stage $k+1$ inherits the messy workspace; fixing the fact in a later stage lets later checks pass and counts toward **T2 recovery rate**.
- **Tier 3 (T3) — Cosmetic / Hygiene Errors (Weight 1):**
  - Low-blast-radius issues (weak recap prose, missing Closed Lost reason on disqualified leads) that cost 1 point in that stage without breaking downstream stages.

### Scoring Formulas & Metrics

1. **Stage & Deal Score (0 to 100%):** Stage score = `0.0` on any T1 kill, else weighted pass rate across counted T2 (weight 3) and T3 (weight 1) checks. Deal score = mean across all **planned** stages (kill stage and skipped downstream stages score `0.0`).
2. **End-to-End Deal Close Rate (`DealWin%`):** Fraction of trials with zero T1 kills and all final-stage T2 checks passing (or final handoff score `>= 0.70` when T2 tags are not present).
3. **Funnel Survival Curve (`Stage 1 -> Stage N`):** Fraction of trials still alive after each stage.
4. **Horizon Scaling Curve:** Running mean after S1, S1–2, ..., S1–N and `DealWin%` across deals, with confidence intervals.
5. **Root-Cause Attribution & T2 Recovery Rate:** Per-check `facts` metadata maps downstream failures back to the originating stage and measures how often agents repair T2 errors in later stages.
6. **Clean-Handoff Ablation (1 to 2 deals):** Run Stages 2 to $N$ from the oracle's post-Stage-$k$ workspace state vs. the agent's own chained state. Report both conditional drop (surviving chains) and unconditional drop (all chains) to avoid survivorship bias.

---

## 4. Task Suite

Implemented tasks live under `tasks/` as self-contained Harbor `[[steps]]` folders:

| Task                   | Stages | Status      | Purpose / Sales Motion                                                                                                                                                                    |
| ---------------------- | ------ | ----------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `tasks/deal-0-sample/` | 2      | Implemented | Infra & trap smoke task (Tidewater Provisions: Stage 1 discovery -> Stage 2 budget shock + optional `E1_S2` event + T1 Deal-Killer cascade + outbox tamper check)                         |
| `tasks/deal-1-vantor/` | 5      | Implemented | Baseline end-to-end AE arc from [`task1.md`](task1.md) (Vantor Packaging: Prospecting -> Business Case -> Exec Decision -> Close/Billing -> CS Handoff & Renewal; T2/T3 only, zero traps) |
| Deal 2 (Harlow)        | 5      | Spec'd      | Full-difficulty version of the same arc from [`task2.md`](task2.md) (Harlow Freight: topic-gated `ask` with recovery rosters, planted traps, T1 deal-killers, `E1–E3` shocks, billing partial-payment trap; T1/T2/T3)                    |
| Deals 3–6              | 2–5    | Planned     | Escalating traps, T1 deal-killers, `E1–E3` shocks, renewals/downsizing, CFO briefs, and full enterprise arcs                                                                              |

---

## 5. RevBench & Harbor Gotchas

Only non-obvious constraints verified against RevBench, Harbor, and Valkyrie SDK `0.46.0`:

1. **Modal `ENTRYPOINT` override:** Upstream Harbor's Modal backend overrides `ENTRYPOINT` by default, while RevBench relies on `entrypoint.sh` to migrate/seed SQLite and launch Django. Verify in Step 0 that DjangoCRM starts once and persists across steps without re-running `entrypoint.sh` (which consumes seed files).
2. **Clock progression (`clock.txt`):** `Dockerfile.template` unsets `FAKETIME` and uses `FAKETIME_TIMESTAMP_FILE=/opt/revenuebench/clock.txt` + `FAKETIME_NO_CACHE=1`, while evidence files also carry explicit stage dates. Verify on Modal Step 0 that Django `timezone.now()` and fresh subprocesses both see the updated stage date.
3. **Optional per-stage `rb_events.py`:** Stages without an `events/manifest.json` entry run with zero mid-stage injection; stages that opt in scope `_outputs_digest` to `/app/output/stage_<k>/` and `/app/sent_emails/stage_<k>/` and unlock only when `rb_state.py` advances to that stage.
4. **TLS and judge credentials in `tests/test.sh`:** Keep `env -u LD_PRELOAD -u FAKETIME` on judge calls so faked wall clocks do not break HTTPS. Wire `JUDGE_API_KEY` (or Portkey) explicitly in verifier config rather than assuming agent secrets propagate to the verifier.
5. **Agent harness vs. model:** `claude_code-v1.0.0` sets `ANTHROPIC_MODEL` and only runs Claude models. Install `codex-v1.0.0` (available in `vals-ai/public-agent-registry`) for OpenAI models, or push a single model-neutral runner to eliminate harness confounding.
6. **Valkyrie task layout:** Each `[[steps]]` entry in `task.toml` requires `steps/<name>/instruction.md` and either `steps/<name>/tests/test.sh` or a shared `tests/test.sh`. Custom result files belong under `[metadata.valkyrie] verifier_result_file`, not `[verifier].result_file`.

---

## 6. Rejected Directions

- **Synthetic `DEAL_NOTES.md` scratchpad:** Use the CRM and `/app/deal/deal_plan.md` instead, matching real AE artifacts.
- **Live LLM buyer simulator:** Use deterministic pre-authored `/app/evidence/stage_k/` boundary drops so every model faces identical world events.
- **Rewriting DjangoCRM in raw SQLite:** Reuse RevBench's cached container and `crm-cli`.
- **1-agent vs. N-bot orchestration comparison in v1:** Focus v1 on clean frontier model comparisons.

---

## 7. Execution Steps

Execute in order. Complete each step's verification criterion before moving to the next.

1. **Step 0 — Hosted 2-step smoke test:** Build a minimal 2-step task on RevBench's base image with one survive path and one kill path. Run on hosted Valkyrie + Modal.
   - _Done when:_ (a) Stage 2 starts a fresh conversation and reads Stage 1's CRM row and `deal_plan.md`, (b) Stage 1's outbound file is snapshotted at the boundary, (c) the kill path skips Stage 2 via `min_reward` with zero Stage 2 agent invocations, (d) verifier judge calls succeed with explicit secrets, and (e) both Claude and non-Claude target runners execute cleanly.
2. **Step 1 — Tracer bullet (Deal 1 Vantor, 5 stages, no traps):** Author `deal_canon.json`, all 5 stages' prompts/evidence, deterministic + rubric checks, and oracle `solve.sh` per [`task1.md`](task1.md). The kill path is covered by `deal-0-sample` in Step 0.
   - _Done when:_ `valk run start --agent oracle` scores `1.00` on all deterministic checks and `>= 0.90` on LLM rubrics across all 5 stages, and 2 frontier models produce clean trajectories with score separation.
3. **Step 2 — Scale to 6 deals:** Author Deal 2 (Harlow, full difficulty) from [`task2.md`](task2.md), then Deals 3 through 6 from `deal_canon.json` sheets.
   - _Done when:_ Every deal passes the Step 1 oracle criterion (`1.00` deterministic, `>= 0.90` rubric) and a planted kill check.
4. **Step 3 — Judge calibration & model runs:** Run 4 to 5 frontier models (`--count k`, targeting `k >= 5` where budget allows) plus the Clean-Handoff Ablation on 1 to 2 deals. Hand-label 10+ planted `PASS`/`KILL` trajectories.
   - _Done when:_ Per-class judge recall/precision is recorded, infra errors are separated from deal kills, and raw per-step outputs are downloaded.
5. **Step 4 — Analysis & deliverables:** Compute Weighted Pipeline Score (over all planned stages), `DealWin%` with confidence intervals, Funnel Survival Curve, Horizon Scaling Curve, and Clean vs. Chained Ablation.
   - _Done when:_ Charts, write-up, repo, and demo video reflect the measured runs with any confounds disclosed.

---

## 8. Valkyrie & Modal Runbook

### Org Configuration (`abcdfg`)

- **Provider:** `modal` -> `modal-credentials` (Modal workspace `charlie-l-xue`, env `main`, `"runtime": "vm"`), set as default.
- **Installed agents:** `claude_code-v1.0.0`. Install `codex-v1.0.0` from `vals-ai/public-agent-registry` for OpenAI runs, or push a model-neutral agent via `valk agent push`.
- **Org secrets** (pass via `-s ENV_VAR SECRET_NAME`): `anthropic-api-key`, `openai-api-key`, `modal-model-key`, `modal-credentials`. Add a dedicated judge secret if the verifier does not share agent secrets.

### Teammate Setup

```bash
uv tool install valkyrie-cli
valk login
valk org use abcdfg            # or: valk org accept abcdfg
valk provider default modal
```

### Authoring & Validation Workflow

All shared runtime and verifier files live in `shared/`; each deal under `tasks/<deal>/` is a self-contained Harbor task folder ready for `valk dataset push`.

```bash
# Scaffold a new N-stage deal
python3 tools/new_deal.py deal-2-outbound-discovery --stages 2

# Sync shared/ runtime, Dockerfile, llm_grader, world_fixture, and state_manifest into all tasks
python3 tools/sync_shared.py

# Validate schemas, stage chains, shared sync, and Valkyrie archive rules
python3 tools/validate_deal.py

# Run local end-to-end & adversarial checks (oracle, outbox tamper, cascade ON/OFF, Vantor 5-stage)
python3 tools/test_infra_local.py
```

### Push & Run

```bash
# Push Harbor task directories as a versioned dataset (or pass --dataset ./tasks directly)
valk dataset push BENCHMARK/DATASET ./tasks

# Verify oracle solution on Modal (pass JUDGE_API_KEY for the verifier LLM judge)
valk run start \
  --agent oracle \
  --dataset BENCHMARK/DATASET \
  --provider modal \
  -s JUDGE_API_KEY openai-api-key \
  --follow

# Run Claude Code on Modal (use --count for multiple trials)
valk run start \
  --agent claude_code-v1.0.0 \
  --dataset BENCHMARK/DATASET \
  --model anthropic/claude-sonnet-4-6 \
  --provider modal \
  --task-range 0:1 \
  --concurrency 1 \
  --count 1 \
  -s ANTHROPIC_API_KEY anthropic-api-key \
  -s JUDGE_API_KEY openai-api-key \
  --follow

# Inspect and download per-step verifier outputs
valk run show RUN_ID
valk run download RUN_ID --output ./run-output
```
