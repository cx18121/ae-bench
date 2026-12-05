# Atlas Professional Services · Pemberton Finance Workflow · draft v0.3

**Updated:** Fri 2027-03-19  
**Owner:** Grace Liu (PS) · **SE:** Ian Kowal · **Customer dependency:** Owen Price (SAP & security)  
**Coverage:** Five production sites, 400 named users, SAP S/4HANA native connector, Entra SSO, operational and audit acceptance, 30 days hypercare.

## Delivery sequence

Months start at signature; kickoff and the fixed standard services invoice are in month 1. The plan assumes ready counterparties at signature, not a pre-signature start.

| Month | Phase | Main activities | Gate |
|---|---|---|---|
| 1 | Kickoff / design | SSO and role mapping; SAP interface specs, sample and exception mappings; security review | Owen approves field list, sponsor confirms access and approvers |
| 2 | Configure | Deploy exception rules in test; test source-document links and reconciliation logging; train supervisor champions | Integration test and rollback plan ready for CAB |
| 3 | UAT / cutover | Coordinators test ordinary and outlier deductions; train all sites, run permissions table, cut over at month-end | Nate signs UAT; Owen books production CAB and go/no-go |
| 4 | Live and care | All users live first day of month 4, then 30 days hypercare and weekly operating measures | Joint handoff; actuals for realization review |

No production value before go-live. PoV and test transactions are not billable production cases or counted benefits. This is a single coordinated cutover, not a five-part phase-in.

## Dependency log (open as of v0.3)

| Item | Owner | What slips if late | Mitigation |
|---|---|---|---|
| SAP analyst and change window | Owen Price | Integration validation and cutover | Name backup; lock CAB dates at kickoff, confirm with Owen |
| Finance tester coverage | Nate Sorensen | Thin exception classes outside pilot | Put AP and deductions leads from non-pilot sites on UAT |
| Routing rule ownership | Finance Ops | Suggestions ignored or parked | Weekly disposition/adoption check, assign queue stewards |
| SAP transport conflict | Pemberton IT | Two projects need same analyst | Shared IT calendar with Freight Imaging; separate mapping and acceptance |
| Close bridge and baseline | Phil Ostrander | Reported saving not reflected in spend | Validate contractor invoices and overtime against close calendar |

## Working history

> v0.2 margin comment (archived): "Can we move Joliet to production during integrated testing and call that first value?" No production traffic or credit before cutover. UAT evidence belongs to the test environment, not the Finance case.
>
> Grace, Mar 19: Please keep dates in signature-relative months until Legal confirms the order-form path. Customer-side preview is the phase plan, not a reserved start date.
