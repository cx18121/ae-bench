# Ashby Cold Chain: Business Case (working copy)

*Google Docs export · Copied from "Business Case Template v3.1" · Last edited 2026-12-18 4:52 PM ET by Marta Lindqvist (Solutions Engineering) · Status: Working copy, not reviewed*

---

## Cover

| Field | Value |
|---|---|
| Prepared for | Ashby Cold Chain, Graham Okafor (CFO) |
| Prepared by | Riley Sutton, Atlas |
| Date | December 2026 |
| Status | Draft |

## 1. Situation

Ashby Cold Chain runs refrigerated warehousing and distribution. AP is manual and the team misses early-pay discounts at volume. *(Riley: add their words from discovery.)*

## 2. Scope

| Input | Value | Source |
|---|---|---|
| Legal entities in scope | 4 | SDR handoff fields (Kiara Walsh, Dec 2): "4 (all on D365)" |
| ERP | Microsoft Dynamics 365 Finance | SDR handoff / account research brief |
| Annual supplier invoices | 230,000 | SDR handoff fields: "230,000 invoices/yr" |
| Platform tier | T4 (200,001 – 350,000) | Price book 2026 |

## 3. Costs (annual, list)

| Line | Annual |
|---|---:|
| Platform tier T4 | $248,000 |
| Early-Pay Discount Optimizer | $24,000 |
| D365 Connector | $18,000 |
| Additional legal entities (3 × $6,000) | $18,000 |
| Premium US Support (opt) | — |
| **Annual subscription** | **$308,000** |
| Implementation (one-time) | $15,000 |
| **Year-1 cost** | **$323,000** |

## 4. Benefits (annual)

| Line | Formula | Annual |
|---|---|---:|
| Early-pay discount recovery | $500,000 × 75% | $375,000 |
| AP labor productivity | 3.5 FTE × $58,000 | $203,000 |
| Supplier Portal savings | 8,300 inquiries × $5.00 | $41,500 |
| **Total annual benefit** | | **$619,500** |

Missed discounts: $500,000 is the Value Engineering benchmark for a ~$1.1B distributor (no customer figure on the SDR call). FTEs: Atlas benchmark for 230K invoices.

## 5. Payback and ROI

| Metric | Formula | Value |
|---|---|---|
| Payback (months) | $323,000 ÷ ($619,500 ÷ 12) | **6.3** |
| 3-year ROI | (3 × 619,500 − 3 × 308,000 − 15,000) ÷ (3 × 308,000 + 15,000) | 98% |

Headline for the cover: **"Pays for itself in about six months."**

## 6. Customer proof

Coldharbor Foods: see the Coldharbor folder. *(Marta: the internal business case has their real numbers; the public case study is lighter.)*

## 7. Next steps

Graham decision meeting in January.

---

### Comments

- **Marta Lindqvist**, Dec 18: Riley, prefilled from Kiara's SDR handoff so you're not starting from blank. I haven't seen your discovery notes, swap in whatever Dev and Renata gave you. Connector's in because they're on D365.
- **Marta Lindqvist**, Dec 18: Added the Supplier Portal row since the template has it and Nadine's team keeps asking us to mention it.
- **Dominic Pace**, Dec 18: Love the six months. Keep the 75%.
