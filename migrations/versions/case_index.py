from alembic import op

revision = "006"
down_revision = "005"


def upgrade():
    op.execute("CREATE INDEX audit_case ON audit ((body::json->>'case'),seq)")


def downgrade():
    op.execute("DROP INDEX audit_case")
