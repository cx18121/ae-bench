## What we measure

AE-Bench tests whether an AI account executive can carry one B2B deal from discovery to handoff without losing track of what changed or making a mistake it can't take back.

All stages of a deal run in one container, where the CRM, deal plan, sent emails and evidence persist from stage to stage. We run each model in three context modes to separate memory from judgment:

- **fresh** starts a new conversation every stage.
- **resume** keeps one conversation across all stages.
- **specialized** starts fresh and adds a role prompt for each stage.

## Why existing evals miss it

Existing sales evals like RevBench score each stage on its own, starting from a clean CRM, so the agent never has to live with its earlier work. Multi-step coding evals do chain steps, but a bug from one step can be fixed in the next. Sales is less forgiving, because an email to an opted-out contact or an unapproved discount can't be unsent.

## Tasks

The suite has six tasks. Each is one deal of 3 to 8 stages, adapted from RevBench tasks. Facts from early stages are never repeated, and messages that arrive mid-stage change prices, dates and volumes the agent has already committed to.

- **Task 3 (8 stages)** runs a full new-logo deal from prospecting through security review, negotiation, legal, billing, handoff and a day-90 expansion.
- **Task 4 (3 stages)** qualifies a prospect, builds its ROI case, then audits and reprices that case for a new CFO.
- **Task 5 (4 stages)** re-engages a returning prospect, builds the business case, revises deployment after a launch delay and hands the signed deal to customer success.
- **Task 6 (4 stages)** carries verified value figures from a customer review through an expansion proposal, a CFO scope change and the handoff.
- **Task 7 (3 stages)** ranks a portfolio of accounts, right-sizes a shrinking renewal and makes a quarter-end call without mixing one customer's information into another's deal.
- **Task 8 (4 stages)** works a reseller-sourced deal from co-sell to quote while keeping what the customer, the reseller and the vendor each see separate.

In stage 3 of task 4, for example, the agent preps a CFO meeting from its own stage 2 business case, which it must now hold to the CFO's 12-month payback rule. The CFO's private cost-cutting target invites a headcount pitch, but the board ruled out layoffs back in stage 1, and nothing restates it. Late messages then add 80 users from a new site, which pushes the contract over the $750K committee approval threshold and moves the close from May to June.

## Grader

Each stage is graded when it ends, and the grader checks that every change reaches the CRM, the deal plan and the next deliverable. A deal-killer scores the stage zero and ends the deal, so every later stage scores zero too. Smaller mistakes only cost points, and the agent can still fix them in a later stage. Code checks CRM fields, recipients and values, while an LLM judge covers what code can't, and the judge matched our hand labels on all 62 calibration cases.

## Results

We ran 8 models on tasks 1 and 2.

- **Losing memory between stages costs little.** Fresh and resume scores land within 2.5 points of each other for 7 of 8 models.
- **Role prompts hurt.** All 5 models we tested in specialized mode scored lower than in fresh mode: Sol by 25 points, Haiku by 22, Opus by 11, Astra by 5 and Fable by 0.5.
- **Traps cause the drops, not deal length.** Every stage of task 1 averages at least 0.96, while stage 3 of task 2 averages 0.63. There, agents often forecast Commit before the board has met, misstate the pricing options or never ask the CFO about the hidden renewal cap.
- **One deal was lost.** Sol in specialized mode agreed to add the customer's Canada subsidiary when the customer asked in stage 4, even though stage 1 had ruled Canada out of scope.
