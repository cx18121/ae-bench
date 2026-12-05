# Product operations excerpt — Availability matrix

**Artifact:** AVAIL-11 · Updated Aug 6, 2027 · Internal reference

| Product | US production | EU production | Notes |
|---|---|---|---|
| Core Workflow | GA | GA | Eligible with EU residency uplift |
| Exception Intelligence | GA | Not available | Exception model and inference pipeline run in US only; EU date not committed |
| Analytics Studio | GA | Beta | Standard access queues apply; unrelated to EI |

**EU rule:** routing through an EU Core tenant or masking the user ID alone does not make EI EU-resident. No production EI quotes for accounts or users that require EU-only processing.

> Support knowledge base, Aug 6: legacy enablement screenshots showing “EU preview” were for a non-production Core settings demo. They don't change hosted SKU availability.
