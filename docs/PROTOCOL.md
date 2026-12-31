# Recall v1
Use the [A2A specification](https://a2a-protocol.org/latest/specification/) and [official SDK](https://pypi.org/project/a2a-sdk/1.4.1/). Advertise required urn:retract:recall:v1 in AgentCard capabilities.extensions on the dedicated endpoint. Negotiate A2A-Version and A2A-Extensions, require activation, reject downgrade. Carry structured data in SendMessage. Pin peer identities locally. No URL discovery from incoming data.

Use [MCP 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28) with [Python SDK](https://pypi.org/project/mcp/2.4.1/). Local capability-authenticated in-memory proxy binds principal to role, validates typed arguments and records returned field identifiers before releasing values. Deny unknown tools and resource links.

## Signature profile
Hash immutable canonical content with SHA-256. Identify by issuer plus digest. Sign typed domain-separated compact sorted ASCII JSON with Ed25519, fixed schemas, integer seconds and explicit nulls. Reject unexpected fields. The signed root binds case ID, issuer, digest, reason, replacement, creation and expiry. Bind forwarding path separately to authenticated hops so relays cannot edit the root. Require the enrolled origin key. Reject future or stale messages. A repeat can retrieve cached acknowledgement but cannot reapply effects.

The gateway binds each isolated session to its random case ID. Track each local delivery by issuer, case and recipient. Separate seen cases from individual parents for diamonds. Break cycles by checking signed ancestry and never count a back edge as evidence of success. Commit inbox, observed state, audit and next deliveries atomically. Lease due work, retry with capped exponential delay and dead-letter after exhaustion. Reconcile missing acknowledgements before repeating side effects.

Signed receipts bind case, subject digest, responder, recipient, revision, status and opaque evidence commitment. Only unaffected, recomputed and compensated close a verified branch. Failed, unreachable and needs_human keep it open. Require every expected branch and local verification before closure. Reject stale revisions and do not expose tool data, private edges or raw prompts.

