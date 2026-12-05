To: Hannah Price <hannah.price@ashbycoldchain.com>
Cc: Renata Vasquez <renata.vasquez@ashbycoldchain.com>
Subject: Atlas responses to Ashby TPSA-2026 v4 (Q1-Q12)

Hi Hannah,

Thanks for sending the TPSA. Our answers are below, in your numbering, for Ashby's setup (D365 Finance, Boomi, Entra ID; Ashby Cold Chain Inc., Ashby Transport LLC and Ashby Fresh Logistics LLC).

**Q1. Data location.** AWS. Primary region us-east-2 (Ohio); backup and DR in us-west-2 (Oregon). Ashby data, backups and logs stay in those two US regions.

**Q2. Alternate regions.** No. Atlas has no non-US hosting option for AP Automation, and Ashby data is not replicated or processed outside the United States for load balancing, analytics or support tooling.

**Q3. Incident notification.** We notify Ashby within 48 hours of confirming a security incident affecting Ashby data. Our security on-call is staffed 24x7 in the US.

**Q4. Independent assurance.** SOC 2 Type II covering Security, Availability and Confidentiality; report period October 1, 2025 – September 30, 2026; unqualified opinion. One exception: a quarterly access review completed late in one quarter, since automated and remediated. We share the report under an executed NDA, and I'll send it the day the Ashby Cold Chain mutual NDA is countersigned (Lucy tells me Legal expects to do that this week).

**Q5. Penetration testing.** Annual test by an independent third party (Halvard Security). Last test October 2026. No open high or critical findings. The executive summary is shared under the same NDA.

**Q6. Single sign-on.** Yes. SAML 2.0 SSO with Entra ID. Your admins can enforce SSO, which disables password login for Ashby users.

**Q7. User lifecycle.** SCIM provisioning is not available today; it is on our roadmap. Today leavers are removed by your admins in the Atlas admin console, and with SSO enforced, disabling a user in Entra ID blocks their access immediately.

**Q8. Personnel access.** Engineering on-call (US only) can reach customer data through just-in-time access with approval and session logging. Standard support runs follow-the-sun from Austin (US), Dublin (Ireland) and Manila (Philippines), with ticket-scoped access to customer data. Our Premium US Support option keeps every support person with data access in the US (Austin) with US after-hours on-call.

**Q9. Encryption.** AES-256 at rest with per-tenant keys in AWS KMS; TLS 1.2+ in transit.

**Q10. Subprocessors.** Amazon Web Services (hosting, storage, backups; US). Zendesk (support ticketing, tickets may contain invoice excerpts; US). Twilio SendGrid (notification email, no invoice content; US). Kalvo GmbH (Germany) serves only our Supplier Portal, which is not part of Ashby's subscription, so it would not process Ashby data.

**Q11. Integration.** Through your Boomi platform: your Boomi Atoms call the Atlas REST API, authenticated with OAuth 2.0 client credentials, to send vendor master and invoice data, and Atlas webhooks push approval and payment-status events back for Boomi to post into D365 Finance. No point-to-point connector into D365 is needed.

**Q12. Supplier self-service.** Not available to Ashby. Our Supplier Portal is a beta, not for sale, and runs on an EU subprocessor, so it would not meet Ashby's US-only data requirement. Payment status for your suppliers stays in D365 and your existing processes.

**Attestation:** Riley Sutton, Account Executive, Atlas Software, Inc. — January 6, 2027.

Best,
Riley Sutton
Atlas
