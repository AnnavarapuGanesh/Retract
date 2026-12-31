from alembic import op

revision = "001"
down_revision = None


def upgrade():
    op.execute("""
    CREATE TABLE inbox (
      issuer text, cid text, root_hash text NOT NULL,
      PRIMARY KEY (issuer,cid)
    );
    CREATE TABLE outbox (
      id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
      issuer text NOT NULL, cid text NOT NULL, recipient text NOT NULL,
      body text NOT NULL, due bigint NOT NULL, attempts integer NOT NULL DEFAULT 0,
      state text NOT NULL DEFAULT 'ready' CHECK (state IN ('ready','leased','dead','done')),
      UNIQUE (issuer,cid,recipient),
      FOREIGN KEY (issuer,cid) REFERENCES inbox
    );
    CREATE TABLE audit (
      seq bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
      body text NOT NULL, previous text NOT NULL, checksum text NOT NULL
    );
    CREATE FUNCTION reject_change() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN RAISE EXCEPTION 'append only'; END $$;
    CREATE TRIGGER immutable BEFORE DELETE OR UPDATE OR TRUNCATE ON audit
    FOR EACH STATEMENT EXECUTE FUNCTION reject_change();
    """)


def downgrade():
    raise RuntimeError("restore from backup to retain audit evidence")
