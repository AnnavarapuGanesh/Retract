# Retract
Research prototype for recalling AI outputs across organisational boundaries. Currently under development. The runnable target below exercises the protocol core only.

## Local protocol gate
With Docker Compose and a Linux container engine, run from the repository root in a fresh checkout.

    docker compose -p retract-core -f compose.test.yaml up --build --exit-code-from test

The test stack creates a private PostgreSQL 16 instance with disposable data in tmpfs. No API key or cloud account is needed. Stop and remove the test stack with:

    docker compose -p retract-core -f compose.test.yaml down

Use uv 0.13.8 to refresh the hash-checked Linux dependency export after changing the lock.

    uv export --locked --no-emit-project --output-file requirements.txt

See [progress](PROGRESS.md), [design](docs/ARCHITECTURE.md) and [release criteria](docs/ACCEPTANCE.md).

## Internal A2A test

    docker compose -p retract-wire -f compose.wire.yaml run --build --rm probe
    docker compose -p retract-wire -f compose.wire.yaml down

Private test networks only. Keys persist in project volumes. Databases are disposable. The local test entry point is unauthenticated and must not be published.
