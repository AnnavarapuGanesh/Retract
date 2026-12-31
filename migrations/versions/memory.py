from alembic import op

revision = "003"
down_revision = "002"


def upgrade():
    op.execute("""CREATE TABLE memory (
        id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        cid text NOT NULL, correction text NOT NULL CHECK (length(correction)<=512)
    )""")


def downgrade():
    raise RuntimeError("retain corrections")
