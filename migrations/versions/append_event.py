"""Serialize and hash inside the database to avoid lock-held network calls."""

from alembic import op

revision = "007"
down_revision = "006"


def upgrade():
    op.execute("""
    CREATE FUNCTION public.append_event(payload text) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
    DECLARE prior text;
    BEGIN
        PERFORM pg_advisory_xact_lock(71010);
        SELECT checksum INTO prior FROM public.audit ORDER BY seq DESC LIMIT 1;
        prior := coalesce(prior,repeat('0',64));
        INSERT INTO public.audit(body,previous,checksum)
        VALUES(payload,prior,encode(sha256(convert_to(
            '[' || to_json(prior)::text || ',' || to_json(payload)::text || ']','UTF8'
        )),'hex'));
    END $$;
    REVOKE ALL ON FUNCTION public.append_event(text) FROM PUBLIC;
    """)


def downgrade():
    op.execute("DROP FUNCTION public.append_event(text)")
