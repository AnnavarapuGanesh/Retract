from alembic import op

revision = "005"
down_revision = "004"


def upgrade():
    op.execute("""CREATE TABLE recovery (
        cid text PRIMARY KEY, organization text NOT NULL, plan text NOT NULL,
        state jsonb NOT NULL, expires bigint NOT NULL,
        outcome text NOT NULL, revision integer NOT NULL DEFAULT 1
    )""")


def downgrade():
    raise RuntimeError("retain recovery evidence")
