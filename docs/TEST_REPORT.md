# Local release evidence · 31 December 2026

**Replay verified. Hosted inference deferred by request. Deployment blocked pending approval and public hardening.** Windows host with Docker Desktop Linux engine, CPython 3.12, PostgreSQL 16, Node 24.15 and Chrome. See [commands](../README.md). The final backend changes are in commit ed4ccb0.

|Area|Observed result|
|---|---|
|Fresh source checkout|A local Git clone ran pwsh -File ./run.ps1 successfully. It used the existing Docker engine, cache and named project volumes. Separate initial development runs created fresh databases. The final audit migration was subsequently verified on new test tables and upgraded local volumes.|
|Python|18 tests passed in 5.08 s against the disposable PostgreSQL test stack. Ruff passed. mypy --check-untyped-defs --explicit-package-bases . passed for 31 files. This is not strict Python typing.|
|Branch coverage|protocol.py 16/16, delivery.py 12/12 and impact.py 22/22. Coverage.py branch mode reported 100% in those files. Other modules were outside that coverage report.|
|Browser client|Strict TypeScript and production build passed. ESLint and one Vitest unit test passed.|
|Interfaces|SDK Agent Cards, extension requirement, SendMessage, signed receipt propagation, Plan schema and in-memory MCP read checks passed. One checkpointed run per organisation reused the immutable scenario. The replay path retains case-specific approval and receipt data.|
|User flow|Playwright completed recall, approval, closure and reset at 360, 768, 1280 and 1920 px. At 1280 it also visited secondary screens and tested three attack variants. Screenshots are generated under web/reports. Visually inspected the landing page, desktop graph and mobile list. Keyboard Tab and Enter activated Start recall at 768.|
|Accessibility|Sampled axe-core checks returned no serious or critical issues after fixing timeline list structure. Fixed graph controls and spacing after screenshot review. Lighthouse 13.9.1 on the landing page scored performance 100 and accessibility 100. This is not a manual site-wide WCAG certification.|
|Security|Browser checks rejected cross-session CSRF, an arbitrary URL field, a missing reviewer credential and a foreign review. Declining left the incident open. The service denied anonymous synthetic starts and a non-reviewer token. The runtime role can execute append_event but cannot directly insert or update audit rows. npm audit and pip-audit found no known vulnerabilities. Gitleaks scanned committed history. No claim about undisclosed vulnerabilities or container OS packages.|
|Restore|After load testing, pg_dump and pg_restore into temporary databases matched counts and row-content fingerprints for nine tables at all three organisations. See [runbook](RUNBOOK.md) for limits.|
|Reproducibility|Two runs produced equal hashes for raw CSV, table, chart and UI results. See [research report](RESEARCH_REPORT.md).|
|Infrastructure|Local Terraform 1.17.3 fmt, init -backend=false and validate succeeded using locked AWS provider 6.75.0. Caddy validation succeeded with networking disabled and a reserved invalid hostname. No remote CI execution or cloud plan/apply.|

## Invariant evidence

- test_protocol.py checks issuer authority, key forgery, altered reasons, validity windows, signed route integrity, cycle prevention, receipt binding, stale revisions, unresolved closure and uncertain inputs. Hypothesis samples timestamps and edits.
- test_delivery.py checks transaction rollback, repeated or conflicting notices, case-scoped leases, restart recovery, stale acknowledgements, exponential retry and terminal dead state. It checks chain tampering, SQL mutation rejection and compatibility of the SQL append function with Python verification, including escaped characters.
- test_recovery.py covers the diamond, cycle, unaffected draft, unknown field, exact plan, role check, rejection and single compensation. probe.py checks the complete live signed approval path.
- test_workflow.py exercises checkpoint re-entry, tool denial, unknown input and unsafe proposals. test_hosted.py uses a mock only. test_budget.py tests concurrent reservations. test_impact.py checks evaluation separation and instability.
- Earlier fault drill stopped Logistics and restarted Manufacturer. Case 0395ab remained unresolved until Logistics returned. Supplier completed delivery on attempt 3 and Manufacturer on attempt 2, with one downstream inbox entry. All three isolation probes connected locally and failed to resolve other database names. The final fast path also received a separate concurrency regression test.

## Performance and failures

Run the following from PowerShell after startup, allowing a quiet minute between bursts so the 25 starts/minute demo limit is respected.

    $cid = docker compose -p retract ps -q console
    Get-Content -Raw load.js | docker run --rm -i --network "container:$cid" grafana/k6@sha256:3d8e5c7f1d53ec59408c2ffbd9943602a0985ffcbd4a2430ec00f3ffca89796e run --quiet -

Each of 20 simultaneous visitors creates a session and incident, polls 12 times and approves one credit. The threshold is aggregate HTTP p95 below 500 ms. This short burst is not a soak test. Final two runs yielded 416.76 and 297.32 ms. Both passed 280 checks across 300 requests with zero HTTP failures. The maximum individual time in the first of those runs was 521.33 ms.

Initial p95 was 2.3 s with seven failed checks. A worker could claim another request's job. Scoped claims, checkpointed replay, pooled connections and indexing produced a 304.17 ms result, then 539.7 ms on repeat. Moving audit work into PostgreSQL reduced lock duration. One intermediate burst had a 503 despite the action being recorded. Added transport reconciliation for reads and approvals, shortened idle keepalive and reran unchanged thresholds. No automatic retry of issuance.

Windows Application Control blocked native Python test imports. All reported Python results used Linux containers without changing host policy. One Compose up run ended with code 137 and no evidence of OOM. Subsequent runs used compose run and checked the exit status. Hosted cost controls are mock-tested only. See [deployment prerequisites](DEPLOYMENT.md) before considering real traffic.
