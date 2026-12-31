from alembic import op

revision = "002"
down_revision = "001"


def upgrade():
    op.execute("""
    CREATE TABLE receipts (
      issuer text, cid text, responder text, body text NOT NULL,
      PRIMARY KEY (issuer,cid,responder),
      FOREIGN KEY (issuer,cid) REFERENCES inbox
    )
    """)


def downgrade():
    raise RuntimeError("retain receipt evidence")
