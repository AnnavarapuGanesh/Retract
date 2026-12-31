import os
import time

import pytest
from sqlalchemy import create_engine

from protocol import digest
from recovery import approve, recover, trace
from test_protocol import notice


def test_recovery_and_approval():
    assert trace({"a": ["b", "c"], "b": ["c"], "c": ["a"]}, "a") == {"a", "b", "c"}
    engine = create_engine(os.environ["DATABASE_URL"])
    with engine.begin() as db:
        unknown = recover(
            db,
            notice,
            "plant",
            {
                "case": notice.case,
                "org": "plant",
                "replacement": notice.replacement,
                "verified": True,
            },
        )
        assert (
            unknown["outcome"] == "needs_human" and unknown["state"]["draft"] == "draft"
        )
        for org, allow in (("plant", False), ("logistics", False), ("logistics", True)):
            n = notice.model_copy(
                update={
                    "replacement": digest({"maxC": 85}),
                    "case": digest([org, allow]),
                    "expires": int(time.time()) + 120,
                }
            )
            result = {
                "case": n.case,
                "org": org,
                "replacement": n.replacement,
                "verified": True,
            }
            row = recover(db, n, org, result)
            if org == "plant":
                assert row["state"]["draft"] == "cancelled"
                assert row["state"]["similar"] == "draft"
                assert "similar" not in row["state"]["affected"]
                continue
            with pytest.raises(PermissionError):
                approve(db, n.case, row["plan"], allow, "supplier")
            with pytest.raises(ValueError):
                approve(db, n.case, "wrong", allow, "logistics:reviewer")
            saved = approve(db, n.case, row["plan"], allow, "logistics:reviewer")
            assert saved["outcome"] == ("compensated" if allow else "needs_human")
            assert saved["state"]["shipment"] == "dispatched"
            assert recover(db, n, org, result) == saved
            with pytest.raises(ValueError):
                approve(db, n.case, row["plan"], allow, "logistics:reviewer")
