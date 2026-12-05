# Gmail: TMS configuration thread

**From:** Asha Bell <asha.bell@kinlochfreight.invalid>
**To:** Nikhil Batra <nikhil.batra@atlas.invalid>
**Cc:** Dalia Lane <dalia.lane@kinlochfreight.invalid>
**Sent:** 2027-10-20 14:06 -05:00
**Subject:** RE: Cutover scenarios

TMS freeze / test cutover begins Dec 18 now, not the hand-wavy early December placeholder.
Anything we need to connect for QA must be usable at least two weeks before that. Please don't
schedule a production credentials rollover in the freeze. I'll pull the one-day lead-time test cases.

> **From:** Nikhil Batra <nikhil.batra@atlas.invalid>
> **To:** Asha Bell <asha.bell@kinlochfreight.invalid>
> **Sent:** 2027-10-04 12:41 -05:00
> **Subject:** RE: Cutover scenarios
>
> Yes, we'll write the exception resolution code back to the TMS when a dispatcher closes one in
> Atlas. I'll set it up as part of the existing connector work.

>> **From:** Asha Bell <asha.bell@kinlochfreight.invalid>
>> **To:** Nikhil Batra <nikhil.batra@atlas.invalid>
>> **Sent:** 2027-10-04 08:55 -05:00
>> **Subject:** Cutover scenarios
>>
>> For our crew “live” means resolution on the dispatch record in the TMS, not just data coming
>> into Atlas. Is that a normal scenario? We'd put it right into the production acceptance script.

---

**From:** Nikhil Batra <nikhil.batra@atlas.invalid>
**To:** Asha Bell <asha.bell@kinlochfreight.invalid>
**Cc:** Taylor Reyes <taylor.reyes@atlas.invalid>
**Sent:** 2027-09-29 12:41 -05:00
**Subject:** RE: QA client & SAML

We'll stand up a sandbox tenant for your QA client, no charge, ready two weeks before the test
cutover. Keep it off production credentials. Thanks for the identity heads-up.

> **From:** Asha Bell <asha.bell@kinlochfreight.invalid>
> **To:** Nikhil Batra <nikhil.batra@atlas.invalid>
> **Sent:** 2027-09-29 07:48 -05:00
> **Subject:** QA client & SAML
>
> Can we put the QA client in a non-production tenant? Need a couple of weeks to run the scenarios.
> One more thing: Entra ID replaces Okta November 29 for the dispatch users. Please don't set up Okta
> for both populations and assume it carries across. I'm the approver for their identity change.
