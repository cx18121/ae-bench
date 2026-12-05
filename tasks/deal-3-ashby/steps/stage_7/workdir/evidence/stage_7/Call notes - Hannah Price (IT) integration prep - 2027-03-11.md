# Call notes: Ashby IT prep for implementation

**Date:** Thu Mar 11, 2027, 1:00–1:40 PM ET (Teams)
**Attendees:** Hannah Price (Director of IT, Ashby), Tomasz Wrona (PS), Kenji Ito (Integrations, Atlas)
**Notes by:** Kenji Ito

---

**Environment**
- D365 Finance, single production instance (ASHPROD) plus a UAT copy refreshed monthly (next refresh Apr 2).
- Every integration at Ashby goes through their own integration platform; Hannah's team owns the processes. Hannah: "Nobody installs a point connector into D365 here. Build it on our platform against your API, like everyone else."
- Kenji: fine, we'll use the Boomi reference process v4 against the Atlas REST API. No Atlas connector needed.

**Company codes**
- Hannah sent the full legal-entity export on Mar 10. "That's everything in the instance, including Monterrey and the old Cold Storage company we keep for history. I don't know what Riley sold. Filter to whatever's on the contract."
- Tomasz asked whether Monterrey should be built now "since it's the same instance". Hannah: "Not my call. Ask Riley or Paul."

**Calendar**
- IT has no change freeze in March–May. Their D365 UAT copy refreshes Apr 2.
- Hannah: "Paul's AP team is the one with a busy April, not mine. Year-end audit. Ask him for dates."

**SSO and access**
- SAML SSO via their Entra ID tenant. Hannah will create the enterprise app in week 2.
- Hannah wants a list of every Atlas person who'll have access to the tenant during implementation, with location, before week 2. Tomasz to send.

**Actions**
| # | Action | Owner | Due |
|---|---|---|---|
| 1 | Boomi sandbox credentials and API allow-list | Hannah | Mar 19 |
| 2 | List of Atlas implementation staff with tenant access, with location | Tomasz | Mar 19 |
| 3 | Confirm in-scope company codes | Tomasz (from Riley) | Mar 15 |
| 4 | Integration design walkthrough | Kenji | Mar 22 |
