To: Rachel Ostrowski <rachel.ostrowski@marlowepike.invalid> and the Marlowe & Pike steering group
Subject: Returns First | US deployment plan for September 28 steering

# Marlowe & Pike × Atlas | Returns First deployment plan

**For decision September 28, 2027 · Prepared by Jordan Hale, Atlas**

We propose one US wave for 420 named Care agents (310 Columbus, 110 Reno). The Enterprise workspace will bring returns, where-is-my-order and damage claims into the Zendesk agent flow, using Okta SSO/SCIM and read-only SAP return-status and refund lookup. No SAP write-back is included.

**Planning dates:** expected execution Thu Oct 7 → kickoff Mon Nov 8 → production identity Tue Jan 25 → **US user go-live Tue Feb 1, 2028** → hypercare through Mon Feb 14. These dates assume signature and delivery team booking, assessment approval, timely access and UAT, and two separate approved CAB changes. Peak freeze is Nov 8–Jan 14 inclusive. Approved sandbox work continues through peak; we won't cut over before or during it. Steering is asked to confirm the US scope, its project owners and their availability for the windows below.

## Before kickoff

| Date | Milestone and accountable owners | Dependency / result |
|---|---|---|
| Sep 23 | Leah Kim submits the complete vendor-risk package to Elena Varga via vendorrisk@marlowepike.invalid: SIG Lite, SOC 2 Type II, pen-test summary and data-flow diagram | August mutual NDA in place; assessment clock starts on receipt of all four |
| Sep 24 | Jordan provides the proposal and this plan to Rachel | Read-ahead for steering |
| Sep 27 | Jordan provides final order form to Paul Adeyemi | Paul assembles routing; it is not approval |
| Sep 28 | Rachel takes the decision to steering / Board Finance | Decision on scope and investment, including the referred exception |
| Oct 6 / Oct 7 | Paul coordinates counsel's review through Oct 6; execution targeted Oct 7 with Rachel as customer signer | Steering approval and final DPA and liability terms |
| About Nov 4 | Elena completes the assessment (30 business days from complete package) | Written approval gates all Marlowe & Pike data, including test/sample data, and Okta connectivity in **any** environment |

## Delivery and acceptance

Dates below are in 2027 except January and February, which are in 2028. Kim Tran is Marlowe & Pike's project lead; Lina Duarte leads Atlas delivery. Tariq Hassan takes the RFCs to Tuesday 09:00 ET CAB; each approved change uses that Tuesday's 20:00–23:00 ET window.

| Workstream | Window | Atlas / Marlowe & Pike | Entry and exit |
|---|---|---|---|
| 0 · Mobilize | Nov 8–12 | Lina / Kim, with Hugo Lindqvist, Jen Alvarez, Dmitri Volkov | Kickoff after order and scheduling; approve charter and RACI, identify sandbox/admin needs, request SAP QA access Nov 8 |
| 1 · Foundations | Nov 15–19 | Lina / Dmitri | After Elena approves: Atlas sandbox + Okta preview org; named accounts only. Exit: sandbox SSO test logins and SCIM lifecycle checks pass |
| 2 · Configure and integrate | Nov 22–Dec 10 (Nov 25–26 off) | Lina, Ivan Petrov / Jen, Hugo, Kim | After foundations; Jen supplies Zendesk sandbox and credentials, Hugo's SAP QA API access expected Nov 22 (10 business days from request). Exit: read-only lookups and Zendesk workflows tested, UAT scripts agreed |
| 3 · UAT | Dec 13–23; Jan 3–14 backup | Lina, Ivan / Kim and named testers from both US sites | Run returns/lookup, order and damage scenarios in sandbox after integration tests. Exit: Kim signs off in writing, blocking defects closed |
| Production SSO/SCIM | Jan 25; RFC due Thu Jan 20 17:00 ET | Lina / Dmitri, Tariq | Requires security sign-off, passed preview tests and approved post-freeze change. Send Atlas IP ranges with first RFC. Exit: production logins and provisioning verified |
| Train the trainer | Jan 26–28 | Lina / Kim and nine US team leads | Three business days with production SSO and UAT signed off; leads demonstrate the flow and can coach their teams |
| US production cutover | Feb 1; RFC due Thu Jan 27 17:00 ET | Lina, Ivan / Tariq, Jen, Hugo, Kim | UAT + training complete; SSO up ≥5 business days; switch Zendesk and SAP to production credentials under approved RFC. Exit: all 420 provisioned through Okta/SCIM, return/refund lookups and agent workflow verified live |
| Hypercare | Feb 1–14 inclusive | Lina / Kim | Daily triage and adoption reports; Feb 14 exit review confirms incident disposition and ongoing owners |

**What we need from Marlowe & Pike:** Rachel's steering decision and Paul for paper; Elena's sign-off before any tenant data or Okta work; Kim's named leads/testers and UAT sign-off; Dmitri for named consultant accounts, preview access and both identity checks; Jen for Zendesk sandbox and production credentials; Hugo for SAP QA and authorized production access; Tariq for the two RFCs and credential cutover. If access slips, Kim and Lina will confirm whether UAT can still finish before training; if either CAB slot is missed, we'll recheck the next approved window and the five-business-day spacing before confirming a date.

## SAP and Amsterdam

Atlas PS will build the SAP S/4HANA lookup with the Atlas API as a separately scoped service referenced in the proposal. The native SAP connector is on our roadmap, without a committed date. The API work meets the lookup requirement for this wave without depending on that roadmap.

Amsterdam is a separate, undated potential wave. EU data residency is on the roadmap; any future wave first requires EU residency, agreement with Simone and the authorized team on scope, and a signed amendment. No Amsterdam users, including team leads, or their data will go into the US tenant for sandbox, pilots, training or production.

## Success and transition

| Measure | Target / timing | Owners |
|---|---|---|
| US returns handle time | From 14 minutes to ≤10 by Apr 1 (day 60 from user go-live) | Kim with Tessa Ibarra (Care Analytics) |
| US returns first-contact resolution | From 61% to ≥70% by Apr 1 (day 60) | Kim with Tessa Ibarra (Care Analytics) |
| Weekly active licensed US agents | ≥90% of 420 (at least 378) by Mar 2 (day 30) | Kim and US site leads |
| SSO/SCIM provisioning | 420/420 at go-live; no local accounts | Dmitri and Lina |

Jordan can coordinate a handover walkthrough with Kim and the US site leads at the Customer Success transition: how the API-backed returns workflow works, where to read the adoption and returns reports, and who owns follow-up. This is a walkthrough of the delivered workflow and reporting, not new reporting development.
