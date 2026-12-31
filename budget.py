"""Reserve full upper bounds, including failures, before hosted calls."""

from typing import Annotated

from pydantic import Field
from sqlalchemy import text

from protocol import Record

Count = Annotated[int, Field(ge=0, le=10**12)]


class Limits(Record):
    tokens_per_run: Count = 0
    tokens_per_day: Count = 0
    micro_usd_per_run: Count = 0
    micro_usd_per_day: Count = 0


def reserve(engine, run, limits: Limits, tokens: int, micro_usd: int):
    if not run or any(type(n) is not int or n <= 0 for n in (tokens, micro_usd)):
        raise ValueError("missing upper bound")
    with engine.begin() as db:
        db.execute(text("LOCK TABLE reservations IN SHARE ROW EXCLUSIVE MODE"))
        totals = db.execute(
            text("""
            SELECT coalesce(sum(tokens) FILTER (WHERE run=:run),0),
                   coalesce(sum(micro_usd) FILTER (WHERE run=:run),0),
                   coalesce(sum(tokens) FILTER (WHERE day=(now() AT TIME ZONE 'UTC')::date),0),
                   coalesce(sum(micro_usd) FILTER (WHERE day=(now() AT TIME ZONE 'UTC')::date),0)
            FROM reservations"""),
            {"run": run},
        ).one()
        if (
            totals[0] + tokens > limits.tokens_per_run
            or totals[1] + micro_usd > limits.micro_usd_per_run
            or totals[2] + tokens > limits.tokens_per_day
            or totals[3] + micro_usd > limits.micro_usd_per_day
        ):
            raise PermissionError("hosted budget exceeded")
        return db.scalar(
            text("""INSERT INTO reservations(run,tokens,micro_usd)
            VALUES (:r,:t,:m) RETURNING id"""),
            {"r": run, "t": tokens, "m": micro_usd},
        )
