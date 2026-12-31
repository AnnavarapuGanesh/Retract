# Retract
Phase 0 - research and design
Done - inspected empty workspace, established working agreement and docs directory.
Next - prior art and standards, design documents, then gated protocol core, three organisations over A2A, MCP and agents, recovery and approvals, UI, security, experiments, hardening, documentation, local release, stop.
Blockers - none identified. Deployment not authorised.
Decisions - initialise a local repository. See docs/DECISIONS.md.
Done - prior art screen documented. User informed of Retcon and MemTX overlap. Next - standards review.
Done - checked A2A extensions, MCP revision and both Python SDKs. Wrote PRD, architecture, protocol, threat model, evaluation and acceptance. Phase 1 - protocol core. Next - signed envelopes and PostgreSQL delivery tests. Blocker for hosted validation only - no provider credentials or spending authorisation.
Done - locked Python dependencies, implemented signed records and tests. Host Windows Application Control blocked coverage launcher and Hypothesis native module during collection. No tests passed yet. Next - validate in Linux Docker without changing Windows policy. PostgreSQL image pull in progress.
Done - added initial Alembic migration, leased transactional outbox, inbox deduplication and chained audit. Next - run Compose gate in Linux and examine results. Test DB uses ephemeral storage and local disposable credentials.
Phase 2 - three services. Protocol core passed 10 tests with PostgreSQL 16 in Docker. See docs/TEST_REPORT.md. Next - signed A2A thin path.
