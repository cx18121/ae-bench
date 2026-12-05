# Ashby Cold Chain — Third-Party Security Assessment (TPSA-2026, v4)

**Issued by:** Hannah Price, Director of IT, Ashby Cold Chain Inc.
**Issued to:** Atlas Software, Inc. (Riley Sutton, Account Executive)
**Issued:** Tuesday, January 5, 2027 · **Return by:** Friday, January 8, 2027
**Classification:** Ashby Confidential

## Ashby environment in scope

- **ERP:** Microsoft Dynamics 365 Finance (cloud, US tenant). Legal entities in scope for this vendor:
  Ashby Cold Chain Inc., Ashby Transport LLC, Ashby Fresh Logistics LLC.
- **Integrations:** all system-to-system integrations run through **Boomi (AtomSphere)**, on Ashby-managed
  Atoms. Point-to-point connectors into D365 are not approved in our architecture.
- **Identity:** Microsoft Entra ID (MFA enforced for all users).
- **Mail:** AP mailboxes on Exchange Online.
- **Data the vendor will hold:** vendor master records, supplier invoices and attachments, remittance and
  payment-status data, approver names and email addresses.

## Instructions

1. Answer every question, in our numbering. Answers that only say "see attached" or "refer to our standard
   security pack" are returned unanswered.
2. Attach your most recent SOC 2 Type II report. If the report period ended more than **three months**
   before the date of our Vendor Risk Committee review, include a bridge letter from your auditor or your
   security leadership covering the gap.
3. Confidential documents are accepted under an executed mutual NDA between the vendor and Ashby Cold Chain Inc.
4. For any capability, tell us whether it is available **today**.
5. Questions go to Hannah Price (hannah.price@ashbycoldchain.com).

## Questions

| # | Area | Question |
|---|---|---|
| Q1 | Data location | Where will Ashby data be stored and processed, primary and backup/DR? Name the cloud provider and regions. |
| Q2 | Alternate regions | Can Ashby data be hosted, replicated or processed outside the United States at your discretion, now or later (for example for load balancing, analytics or support tooling)? |
| Q3 | Incident notification | What is your contractual timeline for notifying Ashby of a security incident affecting Ashby data? |
| Q4 | Independent assurance | Provide your SOC 2 Type II scope, report period and opinion. List any exceptions. |
| Q5 | Penetration testing | Frequency, independence of the tester, date of the last test, and any open high or critical findings. |
| Q6 | Single sign-on | Do you support SAML 2.0 SSO with Entra ID? Can password login be disabled for our users? |
| Q7 | User lifecycle | Do you support SCIM 2.0 provisioning and deprovisioning from Entra ID? If not, how are leavers removed? |
| Q8 | Personnel access | Which of your staff can access Ashby data (by role), and in which countries are those people located? Include support staff. |
| Q9 | Encryption | Encryption at rest and in transit; how keys are managed. |
| Q10 | Subprocessors | List every subprocessor that would store or process Ashby data, with its country. |
| Q11 | Integration | Describe how your platform will integrate with D365 Finance in **our** environment, including the authentication method. |
| Q12 | Supplier self-service | Our AP team asks whether your product includes a portal where our suppliers can check invoice and payment status. If yes, describe where it is hosted and whether it is available today. |

## Vendor attestation

Name / title of the person completing this assessment: ______________________

Date: ______________________

<!-- multistep-revenue-eval-canary-ashby-v1 -->
