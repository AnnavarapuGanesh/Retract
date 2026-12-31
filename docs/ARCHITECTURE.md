# Trust boundaries and transactions
```mermaid
flowchart LR
  UI --> Gateway
  Gateway --> Supplier
  Gateway --> Plant
  Gateway --> Logistics
  Supplier -->|A2A| Plant
  Plant -->|A2A| Logistics
  Logistics -->|feedback| Supplier
  Supplier --> S[(Supplier DB)]
  Plant --> P[(Plant DB)]
  Logistics --> L[(Logistics DB)]
```
Each service owns its database, signing key, policy, incident memory and checkpoints. No shared ORM session or privileged runtime user. Route by authenticated tenant. Keep corrections local. Public graph projections contain synthetic labels and signed summaries only.
```mermaid
sequenceDiagram
  participant C as Coordinator
  participant D as Local store
  participant W as Worker
  participant R as Recipient
  C->>D: Commit case, audit and outbox
  W->>D: Lease due delivery
  W->>R: Signed notice
  R->>R: Verify and deduplicate
  R-->>W: Signed branch status
  W->>D: Verify, store and aggregate
```
LangGraph checkpoints track progress. Domain tables remain authoritative after crashes. Decision tools capture reads via middleware and MCP. Analyst traverses candidate edges. Planner proposes typed operations. Verifier independently checks preconditions and postconditions. Coordinator alone emits deliveries. A human grant binds the exact plan hash and expires on change. Reserve token and money budgets atomically before hosted inference. Cache only tenant-local pure interpretations by model, schema and content revision. Trace opaque correlation IDs.
