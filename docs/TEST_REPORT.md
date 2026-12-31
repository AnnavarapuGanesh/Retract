# Verification evidence
2026-12-31, local Docker Compose, Python 3.12 and PostgreSQL 16. Command in README. 10 tests passed in 3.09 seconds. Branch mode reported 16/16 branches in protocol.py and 12/12 in delivery.py. This measures the current core only.
- test_protocol.py covers authority, signature alteration, validity window, signed route, cycle prevention, receipt binding, unresolved states and uncertainty.
- test_delivery.py covers transactional rollback, replay suppression, conflicting payloads, reconnect after lease loss, retries, dead-letter state, successful acknowledgement, chain integrity and rejection of audit edits. Expected database errors on three mutation attempts.
- Windows host collection failed under Application Control. Docker run passed without host policy changes.
- Service boundaries, impact analysis, hosted model, security, UI, performance, accessibility, backup and release gates remain unverified.
