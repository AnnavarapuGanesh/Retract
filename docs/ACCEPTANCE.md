# Release gates
All entries require recorded evidence. Unrun checks remain open.
1. Design reviews prior art, specifications, trust boundaries and evaluation before implementation.
2. Protocol proves issuer authority, tamper, expiry, replay, idempotency, cycles, durable retries, incomplete closure, uncertainty and append-only audit with adversarial and property tests. Exercise crashes on PostgreSQL 16.
3. Three independent A2A services demonstrate a signed thin path and failure recovery. Test SDK wire compatibility and database isolation.
4. Verify MCP read capture, checkpoint recovery, tool policies, fake and hosted adapters, quotas and schema rejection.
5. Prove approval binding and single compensation, draft cancellation and untouched distractor.
6. Check all ten screens at 360, 768, 1280 and 1920 px, keyboard, reduced motion, graph list and offline states. Inspect screenshots. Require WCAG 2.2 AA, zero serious axe findings and Lighthouse accessibility and performance each at least 90.
7. Test tenant isolation, attacks and secrets. No known high or critical vulnerabilities.
8. Reproduce paired experiments and ablations in one command.
9. Clean lint, types and full suite. At least 85% branch coverage separately on protocol and impact. Non-model API p95 under 500 ms at 20 concurrent users. Restore backup and validate integrity.
10. Record results in TEST_REPORT.md. Run clean clone with one command, complete both demo modes, runbook, research report, script and interview notes. Present local access and priced resource plan. Stop before deployment.
