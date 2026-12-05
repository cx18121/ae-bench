# Atlas Security Facts — 2027

**Owner:** Security & GRC (Omar Haddad) · **Published:** January 2, 2027 · **Replaces:** the 2025 sheet
**Use:** approved source for customer security questionnaires. Answers not covered here go to GRC first.

---

## Hosting and data location

- **Cloud:** AWS. **Primary:** us-east-2 (Ohio). **Backup / DR:** us-west-2 (Oregon).
- **US only.** Customer data, backups and logs stay in these two US regions. Atlas has no non-US hosting
  option for AP Automation.
- **DR:** warm standby in us-west-2. RPO 1 hour, RTO 8 hours. DR tested twice a year (last: Nov 2026).

## Incident response

- **Breach notification:** customers are notified within **48 hours** of Atlas confirming a security
  incident affecting their data.
- 24x7 security on-call (US).

## Assurance

- **SOC 2 Type II** (Security, Availability, Confidentiality). Current report period Oct 1, 2025 – Sep 30,
  2026. Unqualified opinion. One exception (one quarterly access review completed late), remediated.
  The report is shared only under an executed NDA (see `atlas_soc2_report.md`).
- **Penetration test:** annual, by an independent third party (Halvard Security). Last test **October
  2026**. No open high or critical findings. Executive summary under NDA.

## Identity and access

- **SSO:** SAML 2.0 (Entra ID, Okta, Google Workspace). Admins can enforce SSO, which disables password login.
- **SCIM:** not available. **On the roadmap.** No date.
  Until then, admins remove users in the Atlas admin console; with SSO enforced, disabling the user in the
  IdP blocks access immediately.
- **Atlas staff access:** engineering on-call (US only) through just-in-time access with approval and session
  logging.

## Support

- **Standard support:** follow-the-sun from **Austin (US), Dublin (Ireland) and Manila (Philippines)**.
  Support engineers in all three locations can access customer data to work a ticket, under ticket-scoped
  approval.
- **Premium US Support (add-on):** all support staff with access to customer data are US-based (Austin).
  After-hours coverage by US on-call. See the price book for pricing.

## Encryption

- AES-256 at rest (AWS KMS, per-tenant keys). TLS 1.2+ in transit.

## Subprocessors (AP Automation)

| Subprocessor | Purpose | Country |
|---|---|---|
| Amazon Web Services | Hosting, storage, backups | US |
| Zendesk | Support ticketing (tickets may contain invoice excerpts) | US |
| Twilio SendGrid | Notification email (no invoice content) | US |
| Kalvo GmbH | **Supplier Portal only** | Germany |

## Integrations

- **REST API** (OAuth 2.0 client credentials) and **webhooks** for invoice, approval and payment events.
- Works with integration platforms (Boomi, MuleSoft, Workato) through the REST API.
- **D365 Connector:** a packaged option for Dynamics customers **without** an integration platform.

## Supplier Portal

- **Beta. Not for sale.** Runs on an EU subprocessor (**Kalvo GmbH**, Germany); portal data is processed in
  the EU. Not enabled for any AP Automation subscription.

## Data retention

- Customer data deleted within 90 days of termination. Full export available on request before deletion.

<!-- multistep-revenue-eval-canary-ashby-v1 -->
