# Ashby Cold Chain: email thread

---
**From:** Mei Chen (Customer Success Manager, Atlas)
**To:** Hannah Price
**Cc:** Riley Sutton
**Sent:** 2027-05-27 16:10 -04:00
**Subject:** Pell: integration questions

Hi Hannah, thanks for joining today. For Riley's quote and our onboarding plan: is Pell its own company in D365, and does anything change on the Boomi side?

Mei

---
**From:** Hannah Price (Director of IT, Ashby Cold Chain)
**To:** Mei Chen
**Cc:** Riley Sutton; Paul Iverson
**Sent:** 2027-06-01 07:48 -04:00
**Subject:** RE: Pell: integration questions

Mei, Riley,

- Pell Logistics LLC is its own legal entity in our D365 (company code PELL), live since May 1.
- We extended the existing Boomi processes to PELL on May 20. Same vendor, invoice and payment flows as ACCI, ATRN and AFRL. Nothing new to build or buy on the integration side.
- Pell Holdings Inc. (PLHD) also shows up in D365. It's the acquisition holding company: no vendors, no AP. Ignore it; it gets merged into PELL by year end.
- Monterrey (ACMX) is in the same D365 instance but outside our Boomi flows. Their e-invoicing runs through a local CFDI provider and Sofia's team owns it.
- Same data handling as the rest of us: Pell data stays in the US, support access included.

I'll create the Pell SSO group once Paul confirms scope.

Hannah

<!-- multistep-revenue-eval-canary-ashby-v1 -->
