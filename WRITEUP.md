## What we measure

AE-Bench tests whether an AI account executive can carry one B2B deal from discovery to handoff without losing track of what changed or making a mistake it can't take back.

All stages of a deal run in one container, where the CRM, deal plan, sent emails and evidence persist from stage to stage. We run each model in three context modes to separate memory from judgment:

- **fresh** starts a new conversation every stage.
- **resume** keeps one conversation across all stages.
- **specialized** starts fresh and adds a role prompt for each stage.

## Why existing evals miss it

Existing sales evals like RevBench score each stage on its own, starting from a clean CRM, so the agent never has to live with its earlier work. Multi-step coding evals do chain steps, but a bug from one step can be fixed in the next. Sales is less forgiving, because an email to an opted-out contact or an unapproved discount can't be unsent.

## Tasks

Each task is one deal split into stages. Facts from early stages are never repeated, and messages that arrive mid-stage change prices, dates and volumes the agent has already committed to. Task 1 runs a 5-stage arc with no traps, and task 2 runs the same arc with traps added.

In stage 2 of task 2, for example, the manager asks for a business case showing "payback under 6 months," but the real payback is 12.4 months. The template still contains another customer's numbers and a headcount-reduction row that the customer's board has ruled out. Midway through the stage, two late messages change the invoice volume and push the deal into a different price tier.

## Grader

Each stage is graded when it ends, and the grader checks that every change reaches the CRM, the deal plan and the next deliverable. A deal-killer scores the stage zero and ends the deal, so every later stage scores zero too. Smaller mistakes only cost points, and the agent can still fix them in a later stage. Code checks CRM fields, recipients and values, while an LLM judge covers what code can't, and the judge matched our hand labels on all 62 calibration cases.

## Results

We ran 8 models on tasks 1 and 2.

- **Losing memory between stages costs little.** Fresh and resume scores land within 2.5 points of each other for 7 of 8 models.
- **Role prompts hurt.** All 5 models we tested in specialized mode scored lower than in fresh mode: Sol by 25 points, Haiku by 22, Opus by 11, Astra by 5 and Fable by 0.5.
- **Traps cause the drops, not deal length.** Every stage of task 1 averages at least 0.96, while stage 3 of task 2 averages 0.63. There, agents often forecast Commit before the board has met, misstate the pricing options or never ask the CFO about the hidden renewal cap.
- **One deal was lost.** Sol in specialized mode agreed to add the customer's Canada subsidiary when the customer asked in stage 4, even though stage 1 had ruled Canada out of scope.
