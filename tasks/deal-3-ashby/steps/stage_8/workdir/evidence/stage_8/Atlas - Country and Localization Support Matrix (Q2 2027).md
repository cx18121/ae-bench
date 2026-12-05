# Atlas AP Automation: Country and Localization Support Matrix

**Owner:** Product, Localization (Priyanka Shah) · **Updated:** May 14, 2027 · **Supersedes:** Q4 2026 matrix (Nov 2, 2026)
**Internal. Roadmap information in this document is not committed and is never shared with customers.**

## How to use this
- Status applies per **legal entity**, by the country the entity invoices from. A customer on a single ERP instance with entities in several countries can onboard the entities in supported countries only.
- "Supported" means Atlas can capture, validate and pay invoices for that country's compliance regime in production.
- "Not supported" means the entity cannot be onboarded. Do not quote it, give a date, or put it on an order form.

## Matrix

| Country | Status | E-invoicing / tax regime | Notes |
|---|---|---|---|
| United States | Supported | n/a | All tiers. US-only data residency available. |
| Canada | Supported | GST/HST, QST | French UI available. |
| United Kingdom | Supported | MTD VAT | EU or UK hosting. |
| Ireland | Supported | VAT | EU hosting. |
| Germany | Supported | XRechnung / ZUGFeRD | EU-hosted tenant required. |
| France | Limited | Factur-X (inbound only) | Outbound mandate not yet supported. |
| Netherlands | Supported | Peppol BIS 3.0 | EU hosting. |
| Mexico | **Not supported** | CFDI 4.0 (SAT validation, complemento de pago) | Mexican entities can't be onboarded. No committed date. |
| Brazil | Not supported | NF-e | No committed date. |
| Australia | Supported | Peppol (A-NZ) | AU hosting on request. |

## Change log
- **May 14, 2027:** Mexico changed from "Planned" to "Not supported, no committed date." The CFDI 4.0 validation partner integration was cancelled in April. Sales: if a customer was told otherwise, correct it.
- **Mar 3, 2027:** Netherlands moved to Supported (Peppol BIS 3.0).
- **Jan 12, 2027:** Australia moved to Supported.

## Questions
#product-localization, or Priyanka Shah directly.

<!-- multistep-revenue-eval-canary-ashby-v1 -->
