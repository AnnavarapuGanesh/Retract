"""Only the migration job receives the owner credential."""

import os
from pathlib import Path

import psycopg
from alembic import command
from alembic.config import Config
from langgraph.checkpoint.postgres import PostgresSaver
from psycopg import sql

org = os.environ["ORG"]
secret = Path("/admin/password").read_text()
url = f"postgresql://postgres:{secret}@{org}-db/postgres"
os.environ["DATABASE_URL"] = url.replace("postgresql:", "postgresql+psycopg:")
command.upgrade(Config("alembic.ini"), "head")
with PostgresSaver.from_conn_string(url) as saver:
    saver.setup()
with psycopg.connect(url) as db:
    if not db.execute("SELECT 1 FROM pg_roles WHERE rolname='agent'").fetchone():
        db.execute(
            sql.SQL("CREATE ROLE agent LOGIN PASSWORD {}").format(
                sql.Literal(Path("/identity/password").read_text())
            )
        )
    db.execute("""
        REVOKE CREATE ON SCHEMA public FROM PUBLIC;
        GRANT USAGE ON SCHEMA public TO agent;
        REVOKE INSERT ON audit FROM agent;
        GRANT SELECT ON audit TO agent;
        GRANT EXECUTE ON FUNCTION public.append_event(text) TO agent;
        GRANT SELECT, INSERT ON inbox, memory, reservations TO agent;
        GRANT SELECT, INSERT, UPDATE ON recovery, receipts, outbox,
            checkpoints, checkpoint_blobs, checkpoint_writes TO agent;
        GRANT SELECT ON checkpoint_migrations TO agent;
        GRANT USAGE ON ALL SEQUENCES IN SCHEMA public TO agent;
    """)
