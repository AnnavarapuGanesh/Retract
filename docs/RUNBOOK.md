# Local operations

## Start and observe
Use the README command, then check `docker compose -p retract ps`. Expect three agent services, three private PostgreSQL instances and the console. Enrolment and migrations are one-shot jobs. Use `docker compose -p retract logs --tail 50 plant` to inspect structured status and trace IDs. Services do not expose database ports. Never attach untrusted containers to these networks. Only the localhost demo should be reachable.

Replay requires no model key. The app has a one-hour in-memory session, a ten-minute approval window and a limit of 25 starts per minute across the gateway. Reset clears the visitor's view. It preserves local audit history. Browser refresh retains a session until expiry or gateway restart. Recreate a case after expiry. Do not use real data. Keep .env out of version control and the Docker context.

## Failure drill
1. Start the console. Run `docker compose -p retract stop logistics`, then initiate a recall. The gateway may show a peer error until it can collect all three views. A partial receipt is never proof of closure.
2. Restart the plant with `docker compose -p retract restart plant`. Restore Logistics promptly using `docker compose -p retract start logistics`. On the same session refresh the case when the view is available. Check rows with `docker compose -p retract exec -T plant-db psql -U postgres -c "SELECT id,attempts,due,state FROM outbox ORDER BY id DESC LIMIT 10"`.
3. Leases last 30 seconds. Negative acknowledgements trigger exponential backoff. Five failed attempts enter the dead state. Investigate peer identity, signing evidence and expiry before requesting a fresh issuer decision. Do not edit receipts, bypass grants or mark failed work complete.
4. Reset and replay an isolated new case if a failed first load left the console without a snapshot. The original audit persists. Operators can inspect local records independently.

## Backup and restore
Quiesce writes before a consistent cross-service export. Do not delete the named volumes. Keep backups and key volumes encrypted with access restricted to the matching administrator. For each organisation use pg_dump -Fc against its own database. Example for supplier, from PowerShell:

    docker compose -p retract exec -T supplier-db pg_dump -U postgres -Fc -f /tmp/supplier.dump postgres
    docker compose -p retract cp supplier-db:/tmp/supplier.dump ./supplier.dump

Move private dumps off the workstation using your approved encrypted storage process. Preserve the corresponding signing keys, runtime credential volumes and gateway enrolment material separately. Never commit them. Create fresh PostgreSQL 16 instances, provision the matching roles and restore with pg_restore --exit-on-error --single-transaction into empty databases. Confirm integrity before switching workloads. The automated drill below creates and removes only its own temporary restore database and file.

    foreach ($org in 'supplier','plant','logistics') {
      Get-Content -Raw restore-check.sh | docker compose -p retract exec -T "$org-db" sh -c "tr -d '\r' | sh -e"
      if ($LASTEXITCODE) { throw "Restore check failed" }
    }

This drill checks table contents in the same database cluster, not a full host or signing-key disaster recovery. Archive and rotate signing material separately. Re-enrol after a compromise. A chain cannot detect privileged rollback of the entire database without an external anchor.

## Stop and rollback
Use `docker compose -p retract down` to stop local services while preserving persistent volumes. Retain the prior commit, images, database dumps and key backups. For an incompatible schema restore into separate empty databases matching that commit. Review its migrations and rerun the wire probe before resuming. Never downgrade by deleting audit history. See [deployment planning](DEPLOYMENT.md) for prospective cloud shutdown.
