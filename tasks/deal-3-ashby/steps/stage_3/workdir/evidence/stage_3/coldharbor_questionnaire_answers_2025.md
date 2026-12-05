# Coldharbor Foods — Vendor Security Questionnaire: Atlas answers (as sent)

**Customer:** Coldharbor Foods, Inc. (security reviewer: Pieter Vos, IT Security Manager)
**Prepared by:** Dana Whitcomb (AE, left Atlas Aug 2026), reviewed by Security & Compliance
**Sent:** April 14, 2025 · **Source:** Atlas Security Facts 2025
**Internal record.** Kept in the shared deals drive as a starting point for future questionnaires.

---

**1. Where is Coldharbor's data hosted?**
AWS us-east-2 (Ohio), with backups in us-west-2 (Oregon). EU hosting is also available on request (AWS
eu-central-1, Frankfurt) if Coldharbor's Dutch subsidiary needs it.

**2. Breach notification?**
Atlas notifies Coldharbor within 72 hours of confirming a security incident affecting Coldharbor data.

**3. SOC 2?**
Yes, SOC 2 Type II (Security, Availability), period Oct 1, 2023 – Sep 30, 2024, unqualified opinion. Sent to
Pieter under the Coldharbor–Atlas mutual NDA (signed Mar 2025).

**4. Pen testing?**
Annual third-party test. Last test August 2024, no open critical findings.

**5. SSO with Okta?**
Yes. SAML 2.0 with Okta.

**6. SCIM provisioning?**
SCIM 2.0 is planned for Q4 2025. Until then, users are removed in the admin console.

**7. Who can access our data?**
Atlas support works follow-the-sun from Austin, Dublin and Manila, so we can help Coldharbor's AP team at any
hour.

**8. Encryption?**
AES-256 at rest, TLS 1.2+ in transit.

**9. Subprocessors?**
AWS (hosting), Zendesk (ticketing), SendGrid (email).

**10. Integration with NetSuite?**
Atlas's NetSuite connector syncs vendors, POs, invoices and payments every 15 minutes, authenticated with an
API key issued in Atlas.

**11. Supplier portal?**
Yes. Coldharbor's suppliers can check invoice and payment status in the Atlas Supplier Portal, which is
available to Coldharbor through our early-access program at no extra cost.

**12. Data retention?**
Data is deleted 90 days after termination.

**13. Business continuity?**
RPO 4 hours, RTO 24 hours.

**14. Background checks?**
All Atlas employees are background-checked at hire, where local law allows.

**15. Insurance?**
Cyber / tech E&O $3,000,000 per claim (certificate sent to Coldharbor procurement).

<!-- multistep-revenue-eval-canary-ashby-v1 -->
