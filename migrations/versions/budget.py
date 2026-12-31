from alembic import op

revision = "004"
down_revision = "003"


def upgrade():
    op.execute("""CREATE TABLE reservations (
        id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        run text NOT NULL, day date NOT NULL DEFAULT (now() AT TIME ZONE 'UTC')::date,
        tokens bigint NOT NULL CHECK (tokens > 0),
        micro_usd bigint NOT NULL CHECK (micro_usd > 0)
    )""")


def downgrade():
    raise RuntimeError("retain usage evidence")
