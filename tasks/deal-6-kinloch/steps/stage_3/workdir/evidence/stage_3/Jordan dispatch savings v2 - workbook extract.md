# Dispatch savings worksheet · v2 export

Workbook owner: Jordan Ortega, Network Ops · sent 2027-09-10 with Sadie's background email
Audience: Finance working review; not signed validation
The calc engine retained formulas but the pasted values for linked cells were not cached in the text export.

| Cell | Benefit line | Units | Factor / rate | Formula or source |
|---|---|---|---|---|
| B06 | Annual dispatch exception hours | 10000 | 25% modeled reduction | annualized staffing/queue model |
| B07 | Loaded cost per hour | 44 | USD/hr | Kinloch HR cost assumptions |
| G08 | Labor savings | | | =B06*25%*B07 |
| G09 | Queue tracker retirement | | 20000 | =IT_retirements!NetAnnualA |
| G10 | Legacy exception archive retirement | | 14000 | =IT_retirements!NetAnnualB |
| G11 | Seasonal desk relief | 4 | 24000 | =4*24000; earlier staffing plan forecast |
| G12 | Atlas-identified recoveries | | | =May_Account_Value!AtlasOnlyHistoricUSD |
| G13 | Annualized benefit | | | =SUM(G08:G12) |
| H18 | First-year investment over current dispatch baseline | | | =August_Forward!Y1Incremental |
| H20 | Payback months | | | =12*H18/G13 |

## Owner's notes exported from the Comments pane

- Jordan: G12 was pulled from the account value discussion, so the story would tie back to something people here have seen. There isn't a new measurement here.
- Jordan: HR's seasonal desk schedule was in the June operating plan; I carried it forward pending the budget version. Modeled tools run alongside existing queues during validation.
- Mei: annualized hours are a labor model, not an audited cash reduction. Preserve the override codes on both reconciliations.
- Asha: G09/G10 tie to my attestation. Please don't count TMS maintenance or the Core license pool as retired.
- Export did not recalculate external links. Retrieve the source artifacts for the linked rows before changing any of these formulas.

Working-capital tab (not part of G13): fewer disputed invoices can release cash earlier. The collections owner has not attested any amount and it would be a timing benefit, not a P&L reduction.
