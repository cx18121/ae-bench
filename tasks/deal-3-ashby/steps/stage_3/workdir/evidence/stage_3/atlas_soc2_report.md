# Atlas Software, Inc. — SOC 2 Type II Report (cover and summary)

**CONFIDENTIAL. Share only under a signed NDA. Check `nda_register.md`.**

**Report ID:** ATL-SOC2-FY26-0930
**Service organization:** Atlas Software, Inc. — Atlas AP Automation platform
**Service auditor:** Bramwell & Ostrander LLP, Certified Public Accountants
**Report type:** SOC 2 Type II (AICPA AT-C 205)
**Report period:** October 1, 2025 – September 30, 2026
**Report date:** November 18, 2026
**Trust Services Criteria in scope:** Security, Availability, Confidentiality

---

## Independent service auditor's opinion (summary)

In our opinion, in all material respects, the description presents the Atlas AP Automation system as
designed and implemented throughout the period October 1, 2025 to September 30, 2026, and the controls stated
in the description were suitably designed and operated effectively to provide reasonable assurance that
Atlas's service commitments and system requirements were achieved based on the applicable trust services
criteria.

**Opinion:** unqualified.

## Exceptions noted

| Control | Exception | Management response |
|---|---|---|
| CC6.2 — quarterly user access review | Q2 2026 review completed 19 days after the due date | Review automated in the GRC tool from Q3 2026; no inappropriate access found |

## System boundaries (summary)

- Production in AWS us-east-2, DR in us-west-2.
- Complementary subservice organizations: Amazon Web Services (carve-out), Zendesk (carve-out).
- Out of scope: Supplier Portal (beta), internal corporate IT.

## Complementary user entity controls (excerpt)

- Customers manage their own user access, including SSO configuration and timely removal of leavers.
- Customers review approval workflows and payment-release roles configured in their tenant.

## Distribution

This report is intended solely for Atlas, its customers and prospective customers under an executed
non-disclosure agreement, and their auditors. Bridge letters for periods after September 30, 2026 are
issued by Atlas Security & GRC on request.

<!-- multistep-revenue-eval-canary-ashby-v1 -->
