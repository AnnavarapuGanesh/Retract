import os

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.exc import DBAPIError

from delivery import claim, finish, intact, receive
from protocol import Route
from test_protocol import keys, plant, private, subject


def accept(db, route=plant):
    return receive(
        db,
        route,
        subject,
        keys,
        12,
        "supplier",
        "plant",
        ["supplier", "logistics", "logistics"],
        private["plant"],
    )


def test_delivery_and_audit():
    engine = create_engine(os.environ["DATABASE_URL"])
    with pytest.raises(RuntimeError), engine.begin() as db:
        assert accept(db)
        raise RuntimeError("simulated crash")
    with engine.begin() as db:
        assert accept(db)
        assert not accept(db)
        assert db.scalar(text("SELECT count(*) FROM outbox")) == 1
        assert claim(db, 12, case="different-case") is None
        job = claim(db, 12)
        Route.model_validate_json(job.body).check(
            subject, keys, 12, "plant", "logistics"
        )
    engine.dispose()
    with engine.begin() as db:
        assert claim(db, 41) is None
        recovered = claim(db, 42)
        assert recovered.id == job.id
        with pytest.raises(ValueError, match="stale"):
            finish(db, job, 42, True)
        assert finish(db, recovered, 42, False) == "ready"
        assert claim(db, 45) is None
        for now in (46, 54, 70):
            result = finish(db, claim(db, now), now, False)
        assert result == "dead"
        assert claim(db, 999) is None
        rows = db.execute(text("SELECT * FROM audit ORDER BY seq")).all()
        assert len(rows) == 5 and intact(rows)
        assert not intact(rows[1:])
    for sql in ("DELETE FROM audit", "UPDATE audit SET body='x'", "TRUNCATE audit"):
        with pytest.raises(DBAPIError, match="append only"), engine.begin() as db:
            db.execute(text(sql))


def test_collision_and_success():
    from protocol import Route, digest
    from test_protocol import notice

    engine = create_engine(os.environ["DATABASE_URL"])
    second = notice.model_copy(update={"case": digest("second"), "expires": 1000})

    def routed(n):
        return Route(notice=n.sign(private["supplier"]), path=()).forward(
            "plant", private["supplier"]
        )

    with engine.begin() as db:
        assert accept(db, routed(second))
        with pytest.raises(ValueError, match="conflicting"):
            accept(db, routed(second.model_copy(update={"reason": "different"})))
        job = claim(db, 12)
        assert finish(db, job, 12, True) == "done"
        assert claim(db, 100) is None
        # Keep the shared disposable database independent of test order.
        db.rollback()


def test_database_audit_matches_python():
    from delivery import audit

    engine = create_engine(os.environ["DATABASE_URL"])
    with engine.begin() as db:
        audit(db, {"text": 'degree ° "quote" \\ /', "items": [None, True, 1]})
        assert intact(db.execute(text("SELECT * FROM audit ORDER BY seq")).all())
        db.rollback()
