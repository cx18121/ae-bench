# Call notes | Returns First: deployment scoping

Thu Sep 9, 2027 · 13:00–14:15 ET · Jordan Hale, Atlas AE · internal working notes
Rachel Ostrowski (sponsor), Kim Tran (Care Ops), Tariq Hassan (IT Applications), Elena Varga (IT Security, part), Simone Lefèvre (EU Care), Leah Kim (SE), Jordan.

## Workflow at the desk

Columbus (310) and Reno (110) work in Zendesk. Returns agents switch from the ticket into SAP to check return status and verify a refund, then re-key the answer into the Zendesk interaction. Everything else was 8.5 min in the August snapshot; don't use that as the returns baseline. Kim: “If the agent can't see status and refund lookup in the return flow, we're putting the swivel-chair back in on day one.”

Where-is-my-order and damage claims share the workspace configuration but aren't added to the returns measurement cohort. Leah will check whether the SAP option on the demo diagram matches the actual delivery route. No changes to the underlying refund transaction were requested. Keep the normal supervisor approval path outside this deployment.

## What the customer asked for

- Kim will lead the project and get the named UAT testers and operations sign-off from both US sites.
- Tariq called out identity, production change windows and a peak change hold. He'll send his vendor excerpt and confirm the fall calendar later.
- Elena said she'll send the intake list and timing. Her assessment is required for live integrations.
- Simone raised her works council requirements. My meeting attendance sheet has one shared training line with 9 US and 3 Amsterdam leads; follow up before using that count.
- Paul owns paper; Rachel is the signer. Do not treat sign-off on a meeting note as an order.

## Acceptance discussion · Rachel and Kim

| Measure | Recent read | Satisfaction target |
|---|---:|---|
| Returns handle time | 14 min | ≤10 min by day 60 after US go-live |
| Returns first-contact resolution | 61% | ≥70% by day 60 after US go-live |
| US licensed agents weekly active | — | ≥90% by day 30 after US go-live |
| US licensed agents provisioned via Okta/SCIM | — | all at cutover; no local accounts |

Kim wants both sites in the same US wave. Keep the success clock at actual user go-live, not first admin login or first training session. She'll need a walkthrough of how the workflow and reporting transfer to her operations team after launch; no request to build an additional report was agreed in this session.

## Rough whiteboard, not reviewed by IT or delivery

Oct 4 start, Nov 16 users; one review in week one? Marisa against identity; old block in the slide labeled “SAP connector.” Rachel would like a date before stores are at peak. We did not reserve a team or CAB slot.

## Follow-up

Jordan: final steering milestone dates with Paul. Leah: Trust submission and product wording. Kim: confirm UAT sign-off and trainer list. Need the proposal and plan to reflect what is feasible, not showcase dates from the demo.
