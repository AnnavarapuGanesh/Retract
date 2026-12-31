# Verification evidence
2026-12-31, local Docker Compose, Python 3.12 and PostgreSQL 16. Command in README. 10 tests passed in 3.09 seconds. Branch mode reported 16/16 branches in protocol.py and 12/12 in delivery.py. This measures the current core only.
- test_protocol.py covers authority, signature alteration, validity window, signed route, cycle prevention, receipt binding, unresolved states and uncertainty.
- test_delivery.py covers transactional rollback, replay suppression, conflicting payloads, reconnect after lease loss, retries, dead-letter state, successful acknowledgement, chain integrity and rejection of audit edits. Expected database errors on three mutation attempts.
- Windows host collection failed under Application Control. Docker run passed without host policy changes.
- Service boundaries, impact analysis, hosted model, security, UI, performance, accessibility, backup and release gates remain unverified.
A2A integration - the Compose probe passed. All three Agent Cards required recall v1, missing extension requests returned 400, Logistics received a valid POST (200) and Supplier reported plant needs_human and resolved false. Core rerun 10 passed in 3.16 seconds. This verifies the thin path only.
Failure injection - stopped Logistics, observed unreachable with resolved false, restarted Plant, started Logistics. Case prefix 0395ab reached done on supplier attempt 3 and plant attempt 2 with needs_human at both and one Logistics inbox row. All three services connected to their own DB and failed to resolve peer database names. This checks network names only.

## Agent gate
The integrated replay probe returned needs_human with resolved false (case 98cdf752). Direct inspection of each disposable test database showed one recorded input read and seven checkpoints per organisation. The 14-test suite passed in 4.53 seconds. Protocol and delivery branch counts remained 16/16 and 12/12. This is not coverage for the full codebase.
Tested the official MCP SDK through in-memory transport, role denial, checkpoint reuse, unknown correction, unsafe mocked proposal, six concurrent reservations competing for two slots, and a mocked Responses API contract. No hosted inference was performed. No claim of model performance.
Open issues include synthetic fixed threshold and lookup, limited graph capture, unverified provider pricing and real usage, temporary DB owner roles and an internal-only unauthenticated synthetic trigger. The probe verifies propagation and escalation only. It does not perform a cancellation or compensation.
