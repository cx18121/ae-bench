# Atlas Value Calculator · Finance Workflow · worksheet export

*Working copy · method stamp 2027.1 · last edited Mar 10, 2027 by Ian Kowal. Cells are verbatim, including hidden-sheet references. Not a quote.*

## Cover

| Field | Value |
|---|---|
| Prepared for | Pemberton Health Partners |
| Account key (template origin) | ACC-PEM-002 / RB-PEM-002 |
| Owner (old cover) | Joel Hartigan, Revenue Cycle |
| Status | Internal working copy; duplicate before editing |

## Inputs

| Cell | Driver | Value | Unit | Comment |
|---|---|---:|---|---|
| I-1 | Eligible cases / month | 8,500 | cases | workshop paste, Feb 9 |
| I-2 | Touch time saved | 4.5 | min | SUM time study |
| I-3 | Loaded labor rate | $52 | per hour | inherited `CompBase`, not refreshed |
| I-4 | Productive hours / FTE | 1,880 | hours/year | template default |
| I-5 | Named users | 400 | users | prequote note |
| I-6 | Subscription | $600 | per user / year | price book, list |
| I-7 | Standard services | $80,000 | one time | price book |

## Time study · Pemberton Packaging replay, Feb 22–Mar 5 (n=640, Joliet + Greeley)

| Step | Before (min) | With Atlas (min) | Saved (min) |
|---|---:|---:|---:|
| SAP re-key and source reference | 4.0 | 2.0 | 2.0 |
| Deductions validation | 2.5 | 1.5 | 1.0 |
| POD indexing | 1.5 | 0.5 | 1.0 |
| Queue assignment / routing | 2.0 | 1.5 | 0.5 |
| **Total** | **10.0** | **5.5** | **4.5** |

Margin note: analyst timed the indexing step because it was in the session script. The workbook does not maintain the project-level benefit register. Total is a measurement, not a Finance eligibility decision.

## Benefits

| Line | Formula | Value |
|---|---|---:|
| B-1 Annual eligible cases | I-1 × 12 | 102,000 |
| B-2 Annual hours saved | B-1 × I-2 ÷ 60 | 7,650 |
| B-3 Annual labor savings | B-2 × I-3 | $397,800 |
| B-4 Headcount reduction (FTE) | B-2 ÷ I-4 | 4.07 |
| B-5 Year 1 benefit | B-3 (full year) | $397,800 |

## Costs and summary · original formulas

| Line | Formula | Value |
|---|---|---:|
| C-1 Annual subscription | I-5 × I-6 | $240,000 |
| C-2 Implementation | I-7 | $80,000 |
| C-3 Year 1 cost | C-1 + C-2 | $320,000 |
| Payback | C-1 ÷ (B-3 ÷ 12) | 7.24 months |
| 3-year ROI | (3 × B-3 − 3 × C-1 − C-2) ÷ (3 × C-1 + C-2) | 49.18% |
| Cover headline | manual paste | "4.07 roles out" |

## Change log

| Date | Actor | Note |
|---|---|---|
| 2026-12-16 | Value Eng library | Pemberton Health Partners build used 108,000 cases/year and the imported compensation tab. |
| 2027-02-09 | Ian Kowal | Copied for Packaging; pasted workshop volume. Changed users cell but not linked rate. |
| 2027-03-10 | Ian Kowal | Replaced time study with Packaging replay results. No formula/routing review. |
