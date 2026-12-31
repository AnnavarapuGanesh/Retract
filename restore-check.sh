#!/bin/sh
set -eu
# Run inside one of the project's database containers.
export PGUSER=postgres
db="restore_check_$$"
archive=$(mktemp)
pg_dump -Fc -f "$archive" postgres
createdb "$db"
trap 'dropdb "$db"; rm -f "$archive"' EXIT
pg_restore --single-transaction --exit-on-error -d "$db" "$archive"
for t in audit inbox outbox recovery receipts memory checkpoints checkpoint_blobs checkpoint_writes; do
  query="select count(*), md5(string_agg(row_to_json(t)::text, ',' order by row_to_json(t)::text)) from $t t"
  expected=$(psql -v ON_ERROR_STOP=1 -At -d postgres -c "$query")
  actual=$(psql -v ON_ERROR_STOP=1 -At -d "$db" -c "$query")
  test "$expected" = "$actual"
  echo "$t verified"
done
