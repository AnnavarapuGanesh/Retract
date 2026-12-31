import os
from concurrent.futures import ThreadPoolExecutor

import pytest
from sqlalchemy import create_engine

from budget import Limits, reserve


def test_atomic_limits():
    engine = create_engine(os.environ["DATABASE_URL"])
    with pytest.raises(PermissionError):
        reserve(engine, "off", Limits(), 1, 1)
    cap = Limits(
        tokens_per_run=5, tokens_per_day=10, micro_usd_per_run=4, micro_usd_per_day=8
    )
    with pytest.raises(PermissionError):
        reserve(engine, "x", cap, 6, 1)
    with pytest.raises(PermissionError):
        reserve(engine, "x", cap, 1, 5)

    def attempt(i):
        try:
            reserve(engine, str(i), cap, 5, 4)
            return True
        except PermissionError:
            return False

    with ThreadPoolExecutor(max_workers=6) as pool:
        assert sum(pool.map(attempt, range(6))) == 2
