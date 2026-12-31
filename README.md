# Retract

Retract asks which decisions need repair when an AI output is withdrawn. The local demo exchanges signed notices and receipts across a supplier, manufacturer and logistics provider. Each owns a PostgreSQL 16 database, signing key, policy and checkpoint history.

## Start the replay

Windows prerequisites are Docker Desktop with its Linux engine running, Node 24 with npm and PowerShell 7. The first build needs internet access for pinned packages and images. From the repository root run:

    pwsh -File .\run.ps1

Open [the local console](http://localhost:8787/). Use localhost exactly. The browser receives an isolated operator session automatically. The local Logistics reviewer code is **review-85**. No GitHub, AWS or paid provider sign-in is required. The sample reviewer credential is deliberately shared across private synthetic sessions. Never expose this build to the internet.

Choose **Start recall**, inspect both branches and select **View approval**. Enter the reviewer code and choose **Approve credit**. Check the command centre and signed evidence. Reset to try declining instead. Finish a decision within ten minutes. Reset starts a new isolated case and retains the original audit. There is no real order, shipment, email, payment or hosted inference.

On Linux with Node and Docker Compose v2 supporting include:

    (cd web && npm ci && npm run build) && docker compose -p retract up -d --build console

Stop with `docker compose -p retract down`. This retains data and signing material. The demo starts in replay mode unconditionally. Never store credentials in .env.example. Real model verification remains deferred.

## Reproduce and verify

Backend dependencies are pinned in pyproject.toml and uv.lock. The container installs the hash-checked requirements.txt export. Refresh it after dependency edits with `uv export --locked --no-emit-project --output-file requirements.txt`. The browser client uses web/package-lock.json.

    docker compose -p retract-core -f compose.test.yaml run --build --rm test
    docker compose -p retract-core -f compose.test.yaml down
    docker run --rm retract-core-test ruff check .
    docker run --rm retract-core-test mypy --check-untyped-defs --explicit-package-bases .
    docker compose -p retract run --no-deps --rm probe

The core test stack is disposable. Stop it between runs so tests see a fresh database. With Chrome installed, run from web after startup:

    npm test
    npm run lint
    node security.mjs
    node check.mjs

Playwright captures local screenshots under web/reports. Generate the results table, raw CSV and SVG chart from the repository root with Python 3.12 in one command:

    python experiments.py

Refresh the web build after changing generated data. See [verification evidence](docs/TEST_REPORT.md) for load testing and known limits.

## Project guide

- [Three-minute walkthrough and interview trade-offs](docs/DEMO.md)
- [Research findings](docs/RESEARCH_REPORT.md) and [prior work](docs/RELATED_WORK.md)
- [Product](docs/PRD.md), [architecture](docs/ARCHITECTURE.md), [wire contract](docs/PROTOCOL.md) and [design decisions](docs/DECISIONS.md)
- [Threat model](docs/THREAT_MODEL.md), [evaluation design](docs/EVALUATION_PLAN.md) and [acceptance gates](docs/ACCEPTANCE.md)
- [Operations and restore drill](docs/RUNBOOK.md) and [proposed AWS plan](docs/DEPLOYMENT.md)

Deployment is paused. There is no public endpoint.
