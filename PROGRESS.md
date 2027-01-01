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
Done - added SDK message codec, Agent Cards, isolated service networks and one-shot key enrolment. Next - run wire probe and regression suite. Business decisions intentionally pending review until workflow verification exists.
Done - A2A probe passed and core rerun green. Next - isolation and offline restart checks before MCP. Service test roles still database owners and recovery currently conservative.
Done - verified service isolation by DNS, outage and restart recovery. Next - MCP proxy and persistent agent checkpoints.
Phase 3 - MCP and agents. Implemented local capability-bound MCP reads, typed replay proposal and PostgreSQL checkpoint integration. Next - test resume and bad plans, verify A2A regression. Hosted provider key and spend pending.
Done - implemented default-deny budget ledger and candidate OpenAI Responses adapter from official structured outputs guide. No API key detected. Next - test with synthetic HTTP mock and exercise concurrency.
Done - integrated replay wire probe and 14 tests passed. One observed input and seven checkpoints in each DB. Hosted adapter contract tested with mock only. Next - hosted provider selection and live smoke validation with reviewed pricing and approved spend, then recovery and approvals. Blockers - no .env provider credential and no approved spend. No public endpoints or cloud resources.
Committed the budget ledger and mock-tested hosted planner separately. Paid calls remain disabled. Temporary test containers stopped after verification.
Replay-only authorised. Paid calls prohibited. Real model verification deferred. Phase 4 - implement recovery and approvals.
Phase 4 implementation - idempotent local recovery, human plan binding and receipt refresh. Next - verify fault and approval paths.
Recovery gate - 15 tests passed after correcting synthetic fixture; added unknown-field protection. Probe verified signed closure. Next - UI and session gateway.
UI - ten views implemented. Strict build, ESLint, Vitest and browser checks passed at four widths. Fixed axe list structure and low-contrast controls. Next - authenticated internal roles and hardening. Lab data follows experiments.
Security - separate enrollment tokens, migration jobs and runtime roles. Verified initial probe under restricted roles. Next - reviewer gate, cross-session and CSRF regression.
Security gate - signed probe, reviewer role, decline, session isolation, CSRF, schema and browser regressions passed. npm audit and pip-audit clean. Next - impact experiments and ablations.
Experiment implementation frozen for first held-out run. Development fixtures passed. Hidden oracle, attack, independent support, distractor and instability tests. Next - held-out results.
Experiments - raw, table, chart and replay report generated twice with identical hashes. 17 tests passed via compose run, 100 percent branch coverage protocol, delivery and impact. Next - hardening, load, backup, documentation and local release.
Hardening - corrected outbox concurrency, verified k6 retry at 304.17 ms p95, Lighthouse 100/100, backups restored in three separate databases, Gitleaks clean through 14 commits. Validation of final release in progress.
Final load regression exposed variable latency after cold startup. Moved audit append to PostgreSQL, added chain equivalence regression and transport reconciliation. No thresholds changed. Local Terraform and Caddy validations passed. Fresh checkout runner passed.
Terraform 1.17.3 validated locally against the locked AWS provider. No plan, apply, AWS login, DNS edit or public endpoint. Prepared resource inventory and cost estimate.
 
## Current handoff — local release, deployment gate
31 December 2026. Earlier phase notes above are historical. The latest instruction requires replay only. No paid calls, provider credential use, remote push, DNS change or AWS authentication/provisioning.
Done — protocol, three services, MCP, replay workflows, approval/recovery, UI, security controls, experiments, load and restore checks, CI definition, local Terraform validation, runbook, research and handoff documents. Main project is running on http://localhost:8787/ with a synthetic reviewer login. See README.md and docs/TEST_REPORT.md for commands, measurements, scope and earlier failures. Latest 18 backend tests passed. Two final k6 runs passed. No external deployment.
Decisions — see docs/DECISIONS.md. Fixed demo input uses an organisation-local replay checkpoint. A nonempty key field found in tracked .env.example was moved to ignored .env before work. No value was printed, committed or supplied to the services.
Next — user tests the local app. Hosted verification remains deferred. Before public exposure address demo auth, exact HTTPS origin, real account pricing, resource limits and retention in docs/DEPLOYMENT.md. Do not change cloud or DNS until the user gives the exact deployment approval for the proposed plan. Ask before any push.
Local walkthrough - started existing Docker services and opened the Guided demo in replay mode. Step 1 is ready for the user. No recall issued or deployment performed. Next - user checks propagation, approval and closure. No local blockers.
Chrome walkthrough - observed case 0A7E97DF58 already resolved, cancelled draft, similar draft unchanged, dispatched shipment and issued credit. Evidence shows recomputed and compensated receipts. Left Evidence open for user. Next - audit review or independent rejection replay. No deployment.
Replay walkthrough - Chrome Attack lab history was empty on inspection. Reran all three local synthetic tests for 0A7E97DF58. Forged and injected returned 403 Blocked, replay returned 200 Blocked. Case remained resolved. Left results open for user to reset and decline a fresh case. No blockers or deployment.
Rejection walkthrough check - visible Chrome case 0A7E97DF58 is still the latest local record, credit issued. Verified both signed revision 3 receipts and all three audit chains. No later rejection located. Next - reconcile user case ID before further actions. No reset or new decision made.
Rejection investigation - no new Chrome command after lab in observed logs. Reproduced stale revision 2 on both receipts even though the fresh case was escalated and audited. Regression test fails on unchanged receipt. Next - bind receipts to review revisions and address stale session feedback.
