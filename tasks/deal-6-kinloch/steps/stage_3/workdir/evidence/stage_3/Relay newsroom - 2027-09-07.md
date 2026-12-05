# Relay newsroom · product announcement

**Publication date:** September 7, 2027
**Product:** Relay inbound event connector for transportation management systems
**Status:** Generally available as of publication

Relay announced general availability of inbound streaming webhook ingestion for supported TMS event schemas. The connector receives authenticated status and exception events in near real time and records delivery attempts and a replay token. Previous scheduling options remain in place for teams using poll-based collection.

A pilot partner reported routing updates without waiting for its nightly batch. Publishing a status back to the source TMS isn't described in this release. Customers should confirm schema, account entitlements and operational semantics separately.

### From the release FAQ

**Do polling options go away?** No; installed connections are still supported.

**How is delivery retried?** Unacknowledged deliveries can be replayed after an endpoint outage; customers still need a duplicate check keyed by the source event.

**Does this make any other finance features available?** This release covers inbound transportation events, not customer-specific deployment scope.

End of excerpt; advertisement and boilerplate omitted.
