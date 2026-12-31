import asyncio
import os

import pytest
from sqlalchemy import create_engine, text

from protocol import digest
from workflow import Plan, read_rating, replay


def test_proxy_and_resume():
    engine = create_engine(os.environ["DATABASE_URL"])
    with pytest.raises(PermissionError):
        asyncio.run(read_rating(engine, "demo", "planner"))
    args = (engine, "demo", "plant", digest({"maxC": 85}))
    first = replay(*args)
    assert first["verified"] and first["proposal"] == "cancel_draft"
    engine.dispose()
    assert replay(*args) == first
    with engine.connect() as db:
        assert (
            db.scalar(
                text("""SELECT count(*) FROM audit WHERE body::jsonb ? 'read'
                             AND body::json->>'case'='demo'""")
            )
            == 1
        )


def test_uncertainty_and_bad_planner():
    engine = create_engine(os.environ["DATABASE_URL"])
    unknown = replay(engine, "unknown", "plant", digest("unknown"))
    assert not unknown["verified"] and unknown["disposition"] == "needs_human"

    class Bad:
        def propose(self, org, changed, memory):
            return Plan(proposal="retain")

    invalid = replay(engine, "wrong", "plant", digest({"maxC": 85}), Bad())
    assert not invalid["verified"] and invalid["disposition"] == "needs_human"
    dispatch = replay(engine, "sent", "logistics", digest({"maxC": 85}))
    assert dispatch["verified"] and dispatch["disposition"] == "needs_human"
