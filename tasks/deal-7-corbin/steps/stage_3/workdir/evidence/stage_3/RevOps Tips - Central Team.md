# RevOps tips · inherited desk page
Internal · May desk copy · Vik Sethi

- Deck pulls CRM Commit and Best Case at **13:30 PT**. Inez needs the memo at 12:00 for the 14:00 PT call.
- Amount is annual recurring subscription value in USD. For existing customers use full revised renewal ARR on the opportunity. Forecast deck is adjusted for net ARR movement. Exclude co-term stub, services, taxes and POs from Amount.
- Close date = defensible forecast signature/booking date, not kickoff or an old fiscal target. Use the actual CRM category gates in policy; don't write the category only in the description and leave stage wrong.
- One next action, named owner and date; use the description for role/forecast context. The CRO reads next steps aloud. Leave closed history unchanged.
- Carried over from the queue-migration note: `crm-cli update-deal --stage` didn’t persist in the old build; use the web UI. No one has verified this line in the current build.

## Legacy import footer
`LEG-7228` / Northgate Platform Expansion: amount loaded from raw legacy field; Feb 18 next step points back to legacy record. No active quote link, no installed platform ID, no customer thread in the import packet. Account’s net-new evaluation is under a distinct CRM row. Inspect rather than merging amounts.
