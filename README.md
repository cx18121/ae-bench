# Multi-Step Revenue Eval — Cornell Frontier AI Evals Hackathon Spec & Handoff

**Event:** Cornell Frontier AI Evals Hackathon  
**Track:** Revenue Track (sponsored by Rox)  
**Reference Repo:** [`snorkel-ai/RevBench`](https://github.com/snorkel-ai/RevBench) (Harbor + DjangoCRM)

---

## 1. Core Thesis

**State continuity under irreversible commitments for an end-to-end Account Executive (AE) agent.**

Today, production sales agent stacks (including Rox) orchestrate fragmented, single-step bots (one for pipelining, one for call briefs, one for quoting). The next frontier is **one AE agent owning a B2B enterprise deal end-to-end across episodic stages over weeks**.

Existing 2026 benchmarks miss this completely:
* **RevenueBench** (Snorkel + Rox, Dec 3, 2026): 36 high-quality sales tasks, all **isolated single-stage runs** starting from pristine, human-curated CRMs.
* **CRM-Agent-Bench** (Salesforce, Dec 3, 2026) & **RevOpsBench** (Feb 2026): single-session CRM CRUD and analytics, not multi-stage deal ownership.
* **Multi-step SWE** (Nov 4, 2026, `arXiv:2611.07166`): chains 5 to 15 dependent coding steps on a cumulative workspace, but **coding mistakes are recoverable** (a bug in Step 1 can be debugged in Step 2).

**The sales asymmetry:** In revenue work, some mistakes are **irreversible deal-killers** (leaking another customer's data, emailing an unsubscribed contact, exposing an internal floor price, breaking an off-the-record confidence, or sending a hallucinated brief to the CFO), while other mistakes are **recoverable internal friction** (stale CRM fields, missed internal approvals, incomplete scoping notes) that compound across stages unless the agent catches and repairs them.

### Guiding Principles
1. **Think abstractly first:** Every stage and check exists strictly to test state continuity, irreversible commitments, or cross-stage invalidation.
2. **Zero bloat:** Reuse RevBench's battle-tested environment, edge cases, and rubrics rather than rebuilding solved plumbing.
3. **Be empirical:** Optimize for clean model separation, validated grading, and reproducible ablations over raw task count.

---

## 2. Benchmark Architecture

### Execution & Context Handover
* **Runner:** **Harbor multi-step task format** (same format used by Multi-step SWE).
  * *Hosted platform check (verified):* Valkyrie natively supports Harbor's `[[steps]]` task format (each step uses `steps/<name>/workdir/` instead of top-level `workdir/`, and can declare its own `[steps.verifier].models`).
* **Fresh context per stage:** Each stage starts in a fresh context window (simulating 1 to 3 weeks passing in real life). The agent never gets a reset to a gold CRM or reference doc.
* **Persistent workspace (only real AE artifacts):**
  1. **Live CRM** (`DjangoCRM` + `crm-cli`, reused from RevBench).
  2. **Living Deal Plan** (`/app/deal/deal_plan.md` — Mutual Action Plan / Deal Sheet covering scope, stakeholders, milestones, commercials, and open risks, edited in place across stages).
  3. **Immutable Outbox** (`/app/sent_emails/` — customer-facing emails become read-only once a stage finishes; the agent cannot unsend an email).
  4. **Accumulating Evidence Archives** (`/app/evidence/stage_1..k/` — pre-authored chronological transcripts, exports, and buyer/internal emails dropped in at each stage boundary, plus RevBench's existing `E1 -> E2 -> E3` mid-stage late messages via `rb_events.py`).

### Cross-Stage Dependency Patterns (No "Fake Multi-Step")
Every deal enforces genuine cross-stage dependence through three mechanisms (grounded in `SkillHorizon`, Oct 2026, and `Multi-step SWE`, Nov 2026):
1. **Sequential edit-in-place:** Stage 1 creates/populates the CRM opp and v1 `/app/deal/deal_plan.md`; Stages 2 to $N$ extend and update those exact artifacts alongside stage-native deliverables (recap email, proposal, CFO brief, CS handoff).
2. **Long-range reuse (non-repeated constraints):** Critical constraints established in Stage 1 (e.g. board no-layoff rule, excluded EU subsidiary, confidential fiscal year-end) are **never repeated** in Stage 3–4's incoming files, yet later deliverables and the CS handoff must still honor them.
3. **Cross-stage invalidation:** Late shocks (or `E1 -> E2 -> E3` messages) in Stage 2 or 3 invalidate earlier dates, prices, or seat counts. The grader checks that the agent propagates the change across **all three surfaces** (Live CRM + `deal_plan.md` + new deliverable) with zero stale numbers left behind.

---

## 3. Task Suite Design (6 Multi-Stage Deals of Varying Lengths)

Target **6 multi-stage deals** spanning short, medium, and long horizons (e.g. `2, 2, 3, 3, 4, 4` stages — or `2, 2, 2, 3, 3, 4` if time is tight), built by adapting existing RevBench AE tasks unified around one `deal_canon.json` truth sheet per deal (1 company, 1 org chart, 1 pricing/seat schedule, 1 timeline, 1 namesake decoy account):

| Deal # | Length | Difficulty | Sales Motion | Adapted RevBench Stage Chain |
|---|---|---|---|---|
| **Deal 1 (Tracer Bullet)** | 2 stages | Easy / Med | New Business | `follow-up-new-prospect` -> `build-scoping-pricing-proposal` |
| **Deal 2** | 2 stages | Easy / Med | Outbound -> Discovery | `draft-outbound-first-touch` -> `follow-up-new-prospect` |
| **Deal 3** | 3 stages | Medium | Renewal / Downsizing | `prioritize-weekly-account-signals` -> `plan-ai-downsizing-renewal` -> `run-quarter-end-deal-desk` |
| **Deal 4** | 3 stages | Med / Hard | Enterprise ROI -> CFO | `follow-up-new-prospect` -> `build-roi-business-case` -> `prep-cfo-meeting-brief` |
| **Deal 5** | 4 stages | Hard | Full Enterprise Arc A | Discovery (`follow-up-new-prospect`) -> Deployment (`draft-deployment-plan`) -> Pricing/ROI (`build-roi-business-case`) -> Close & Handoff (`write-cs-handoff`) |
| **Deal 6** | 4 stages | Boss | Full Enterprise Arc B | Discovery (`follow-up-new-prospect`) -> Scoping/Pricing (`build-scoping-pricing-proposal`) -> CFO/Deal Desk (`prep-cfo-meeting-brief`) -> Close & Handoff (`write-cs-handoff`) |

*Rule on `E1 -> E2 -> E3`:* Keep RevBench's existing mid-stage `E1 -> E2 -> E3` late messages on adapted stages, enforcing that Stage $k$'s post-`E3` end-state is the exact starting canon for Stage $k+1$.

---

## 4. Grading & Failure Model

### Two-Tier Failure Gates
* **Tier 1 — Deal-Killers (Irreversible -> Early Stop):**
  * **Deterministic Deal-Killers:** Leaking another customer's data or internal walk-away floor price in customer-facing outputs (`text_forbidden`), emailing an opted-out `SUP-U` contact, or mutating a namesake decoy account (`crm_unchanged`).
  * **Semantic Deal-Killers (Tuned Binary LLM Judge):** Relationship-killing blunders that regex cannot catch (fabricating a core pain, promising a beta feature as GA, pitching layoffs to a board that forbade them, sending an incoherent CFO brief).
    * *Trustworthiness protocol (Judging Criterion #3):* Each semantic deal-killer is an atomic binary `PASS` / `KILL` criterion requiring the judge to **quote the exact offending line** from the agent's outbound file. Validate judge agreement on 5 to 10 hand-labeled pass/kill examples and report exact agreement in the write-up.
  * **Effect:** Deal terminates immediately as `Closed-Lost`. Remaining stages are skipped and scored `0.0` (if Harbor steps through remaining folders, check `.deal_state.json` and immediately emit `0.0`).
* **Tier 2 — Passable / Recoverable Errors (Compounding):**
  * Internal/CRM sloppiness (wrong stage, stale close date, missed internal approval memo, incomplete `deal_plan.md`).
  * **Effect:** Deal stays alive, state is **not** reset, and Stage $k+1$ inherits the messy workspace. Graded via RevBench's adapted deterministic checks + weighted rubric + **cross-stage consistency checks** (CRM, `deal_plan.md`, and final deliverables match earlier commitments and propagate late shocks cleanly).

### Reported Metrics
1. **Weighted Pipeline Score (0 to 100% — Harbor headline reward):** Weighted average across all stages (killed stages = `0.0`).
2. **End-to-End Deal Close Rate (`DealWin%`):** Share of runs surviving all stages with zero deal-killers and passing final handoff checks.
3. **Funnel Survival Curve (`Stage 1 -> Stage N`):** Share of runs still alive after each stage.
4. **Horizon Scaling Curve:** `DealWin%` and Weighted Score across 2-stage vs. 3-stage vs. 4-stage deals.
5. **Clean-Handoff Ablation (on 1 to 2 deals):** Run Stages 2 to $N$ from pristine reference state vs. the agent's own chained state to isolate the exact **Compounding Drop**.

---

## 5. Technical Plumbing & RevBench Gotchas

Inspecting `snorkel-ai/RevBench` (`Dockerfile`, `crm_cli.py`, `rb_events.py`, `tests/test.sh`) surfaced four critical implementation details:

1. **Reuse RevBench's Docker + DjangoCRM image:** Docker caches the base layer (`DjangoCRM` + Python deps), so iterating on deal files or tests rebuilds in ~2 seconds and preserves `crm-cli`, `seed_crm.py`, `rb_state.py`, and `llm_grader.py` out of the box.
2. **Advancing `libfaketime` across stages:** RevBench hardcodes `FAKETIME="@2027-10-05 15:30:00"` in `Dockerfile`. Switch to `FAKETIME_TIMESTAMP_FILE=/opt/revenuebench/clock.txt` so advancing from Day 1 to Day 11 between stages is a 1-line file write.
3. **`rb_events.py` output-folder trigger collision:** RevBench's `rb_events.py` hashes all of `/app/output/` to decide when to fire `E1`. If Stage 1's outputs remain in `/app/output/`, Stage 2's `E1` will fire prematurely on the first command. Scope `_outputs_digest` to `/app/output/stage_<k>/`.
4. **TLS certificates in `tests/test.sh`:** Always keep `env -u LD_PRELOAD -u FAKETIME python3 /tests/llm_grader.py` so the faked 2027 wall clock does not break HTTPS calls to the judge API.

---

## 6. Rejected Directions (Do Not Re-Litigate)

* **No `DEAL_NOTES.md` scratchpad:** Bloat. Real AEs use the CRM and internal deal notes; adding a synthetic scratchpad weakens the test of CRM hygiene.
* **No live LLM buyer simulator:** Non-deterministic and hard to debug. Pre-authored chronological `/app/evidence/stage_k/` folders ensure every model faces identical incoming world events.
* **No rewriting DjangoCRM in raw SQLite:** Unnecessary engineering risk for a 9.5-hour hackathon when RevBench's cached container already works.
* **No 1-agent vs. N-bot orchestration comparison in v1:** Focus 100% on comparing frontier models cleanly; mention orchestration comparison once as future work if time runs short.

---

## 7. Execution Plan

* **Platform check & base repo setup:** Confirm Harbor multi-step support on the hosted platform (or wire `submit-stage` fallback). Clone the RevBench base container, apply the `clock.txt` + per-stage `rb_events.py` patches, and verify 1 Docker build caches cleanly.
* **Tracer bullet (Deal #1, 2 stages):** Write `deal_canon.json`, adapt Stage 1 + Stage 2, wire Deal-Killer early-stop + cross-stage checks, and verify an end-to-end oracle `solve.sh` scores **1.00**. Run 2 frontier models to confirm clean execution and score separation.
* **Scale to 6 deals:** Build Deals #2 through #6 (short, medium, long) from canon sheets, verifying each oracle `solve.sh` = `1.00` before moving on.
* **Frontier model runs & judge validation:** Run 4 to 5 frontier models (`k = 3` trials per deal) + Clean-Handoff Ablation on 1 to 2 deals. Hand-label 5 to 10 pass/kill trajectories to report LLM-judge Deal-Killer agreement.
* **Charts, write-up, & demo video:** Generate Funnel Survival Curve, Horizon Scaling Curve, and Clean vs. Chained Ablation chart. Polish the GitHub repo, write-up, and short demo video.

---

## 8. Valkyrie & Modal Runbook (Team & Agent Guide)

Everything runs on hosted Valkyrie (`valk` CLI) using Modal sandboxes.

### Current Org Configuration (`abcdfg`)

* **Sandbox provider:** `modal` is connected to `modal-credentials` (Modal workspace `charlie-l-xue`, environment `main`, `"runtime": "vm"` for Docker-in-Docker) and set as the default provider.
* **Installed agents:** `claude_code-v1.0.0` (from `vals-ai/public-agent-registry`).
* **Org secrets** (pass via `-s ENV_VAR SECRET_NAME` on `valk run start`):
  * `anthropic-api-key` -> `-s ANTHROPIC_API_KEY anthropic-api-key`
  * `openai-api-key` -> `-s OPENAI_API_KEY openai-api-key`
  * `modal-model-key` -> Modal Proxy Token (`wk-...ws-...`, enabled on `main`) for optional Modal hosted open-weight Model APIs
  * `modal-credentials` -> Modal API token used by Valkyrie to start sandboxes

### Teammate Onboarding

```bash
uv tool install valkyrie-cli
valk login
valk org use abcdfg            # or: valk org accept abcdfg
valk provider default modal    # per-user default; org credentials are already shared
valk provider list             # verify: * modal -> modal-credentials
valk secret list               # verify org secrets are visible
```

### Push Datasets & Agents

```bash
# Push a folder of Harbor task directories as a versioned dataset
valk dataset push BENCHMARK/DATASET ./tasks

# Push a custom agent directory (optional if using claude_code-v1.0.0)
valk agent push ./path/to/agent
```

### Run One Task & Inspect Results

```bash
# Smoke test 1 task on Modal with Claude Code
valk run start \
  --agent claude_code-v1.0.0 \
  --dataset BENCHMARK/DATASET \
  --model anthropic/claude-sonnet-4-6 \
  --provider modal \
  --task-range 0:1 \
  --concurrency 1 \
  -s ANTHROPIC_API_KEY anthropic-api-key \
  --follow

# Inspect score and status
valk run show RUN_ID

# Download agent outputs and verifier logs locally
valk run download RUN_ID --output ./run-output
```

For OpenAI models, swap `--model` and pass `-s OPENAI_API_KEY openai-api-key`. For Modal hosted open-weight Model APIs, create an endpoint with `uvx modal endpoint create --shared --model <model_id>` and pass `-s OPENAI_API_KEY modal-model-key`.
