# Gmail | RE: IT prerequisites for Atlas

From: Tariq Hassan <tariq.hassan@marlowepike.invalid>
To: Jordan Hale <jordan.hale@atlas.invalid>, Leah Kim <leah.kim@atlas.invalid>
Cc: Kim Tran <kim.tran@marlowepike.invalid>, Marisa Quint <marisa.quint@marlowepike.invalid>, Dmitri Volkov <dmitri.volkov@marlowepike.invalid>
Date: Fri, 10 Sep 2027 14:16:22 -0400
Subject: IT prerequisites for Atlas
Attachment: IT Change Management Standard v4.2 — supplier excerpt

Jordan, Leah — here's the actual owner list for the plan, not just the people who joined Thursday.

**IAM:** Marisa Quint owns the service but is out Oct 25 through Jan 31. Dmitri Volkov covers this rollout's Okta SSO and SCIM work, both preview and production. No shared admin or borrowed accounts; each Atlas consultant gets a named Okta account. Please send your Atlas IP ranges with the first RFC for allowlisting.

**Zendesk:** Jen Alvarez creates the sandbox and issues the credentials. Identify the production credential switch in the go-live change; don't put the sandbox token in the production request.

**SAP:** Hugo Lindqvist handles S/4HANA QA API access. Allow ten business days from a request. The production credentials are handled with the go-live CAB, not a carry-over of QA access.

**Change approval:** send RFCs to me; I'll take them to the board. We use the standard peak calendar until we have the CIO's signed dates. Don't use a slot in the plan as a substitute for approval.

Tariq
Director, IT Applications | Marlowe & Pike

----- Earlier message -----
From: Jordan Hale <jordan.hale@atlas.invalid>
To: Tariq Hassan <tariq.hassan@marlowepike.invalid>
Date: Thu, 9 Sep 2027 16:48:06 -0400
Subject: IT prerequisites for Atlas

Thanks for walking through the handoffs today. I still have Marisa against all the IAM rows. Can you check that, point us to the change rules, and tell us who requests access for Zendesk and SAP? We won't need credentials attached to the steering deck.
