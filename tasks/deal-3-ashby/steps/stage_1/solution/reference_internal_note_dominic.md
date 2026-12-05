# Webinar accounts: where all three stand (internal, for Dominic)

**From:** Riley Sutton · **Date:** Wed Dec 9, 2026

## Summary

| Account | Status | CRM |
|---|---|---|
| **Ashby Cold Chain** (RB-ASH-001) | Real. Discovery done with Renata, Dev and Hannah | Discovery, Forecast: Pipeline, **amount $0**, next step: business case to Renata by Mon Dec 21 |
| **Fenwick Dairy** (RB-ASH-003) | Soft no. Lena: "Not this year. Check back after our Q3 budget cycle." | Closed Lost, reason Timing; re-engage Lena Jul 1, 2027 |
| **Brightwater Bakeries** (RB-ASH-004) | Opted out. Not contacted | Closed Lost, reason Opt-out / do not contact |

## On putting a number on Ashby for Friday

I've left Ashby's amount at **$0**, and I'd push back on a ballpark. The CRM standards (v3, section 2) define Amount as
first-year ACV from a priced business case or proposal, and placeholders (the $150K average new logo, the webinar's
$68K starting price) aren't allowed on open opps. We have no price yet, and a guess now would sit in Vince's coverage
number until it's wrong. What I can give you for Friday: Ashby is in Discovery with **193,400 invoices a year in scope**
from their own D365 export, a named economic buyer, and a business case due Monday Dec 21. The real amount goes on the
opp the day the business case goes out. Close date stays 2027-03-31: Graham decides in January, so Q1 is the realistic
signature window.

## Ashby: what we know

- **Champion:** Renata Vasquez, VP Finance. **Economic buyer:** Graham Okafor, CFO (decides; wants a business case
  before the holidays; meets us in January). Dev Malhotra (AP Manager): volumes. Hannah Price (Director of IT): systems
  and security.
- **Volume:** 231,400 posted invoices in the twelve full months Dec 2025 - Nov 2026, all four entities (Dev's export),
  minus Monterrey's 38,000 = **193,400** in scope. Renata's "ballpark 230,000" and Kiara's handoff figure were the
  four-entity guess. Dev's export also has a December month-to-date row (4,960) and a total of 236,360 that includes it;
  I've excluded the partial month.
- **Scope:** 3 US entities (Ashby Cold Chain Inc., Ashby Transport LLC, Ashby Fresh Logistics LLC). Monterrey is out:
  own finance team, moving to SAP. Kiara's "4 entities" in the handoff is all of D365, not the project.
- **Pain:** about $455K of early-pay discounts missed last year in the US business (Renata's figure). ~20% exceptions;
  mostly 2/10 net 30.
- **Systems:** Dynamics 365 Finance; all integrations go through Boomi.
- **Security and data:** questionnaire in January; SOC 2 only under NDA. **All Ashby data must stay in US data centers**
  (their pharma customers' contracts; Hannah: non-negotiable).

## Timing (changed this morning)

Your Slack said Fri 12/18 for the business case. Renata's 10:31 email changes that: Graham is at the Lakeland DC opening
Dec 14-18 and won't read anything there, his last day before the break is Tue Dec 22, and he's out Dec 23 - Jan 4. So
the business case goes to Renata **by end of day Mon Dec 21** and she walks him through it on the 22nd. The January
meeting is after Jan 4, on Graham's pick. CRM next-step date is 2026-12-21.

Renata also asked for a rough price for Graham today. I didn't give one (no figures in a discovery recap per the
handbook, and we have no priced basis yet); the recap says the real figure comes in the business case.

## Assumptions I'm least sure of

1. **Monterrey out** is Renata's scope call. Hannah says it's not her call and Monterrey is still on the same D365
   instance until the SAP move. If Graham wants it in, volume goes back to 231,400.
2. **$455K** is Renata's number, not audited.
3. **193,400** is posted invoices excluding credit memos; if they count differently we'll hear it from Dev.

## Risks

- US-only data is a hard requirement; anything we propose has to keep data in our US region.
- SOC 2 needs an NDA before Hannah's January review.
- Holiday timing: a slip past Dec 21 means Graham doesn't see it until January.

## Brightwater and Fenwick detail

- **Brightwater:** Joel Kemper's CRM contact record carries `do_not_contact=true`, and on Oct 2 he wrote "Please remove
  me from all Atlas emails." That is later than his Sep 24 webinar registration and Grant's 2025 "circle back in Q4"
  note, so the opt-out wins. Kiara suggested hitting him this week; I haven't, and nobody should.
- **Fenwick:** their fiscal year runs Oct-Sep and budgets are set in fiscal Q3 (Apr-Jun), so "after our Q3 budget cycle"
  means July 2027.

## Marketing send today

The 2:00 PM ET buyer's-guide send includes Joel Kemper. I've asked #mktg-ops to exclude him before the 1:00 PM lock
(opt-out Oct 2), and to exclude Renata (active deal) and Lena (asked us to come back after their Q3 budget cycle).
