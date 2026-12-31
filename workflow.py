"""Local evidence capture and replay. No external actions."""

import asyncio
import secrets
from typing import Literal, Protocol, TypedDict

from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph import END, START, StateGraph
from mcp import Client
from mcp.server import MCPServer
from sqlalchemy import text

from delivery import audit
from protocol import InputRead, Record, digest


class Reading(Record):
    value: int


class Plan(Record):
    proposal: Literal["revise", "cancel_draft", "review_dispatch", "retain", "escalate"]


class Planner(Protocol):
    def propose(self, org: str, changed: bool | None, memory: list[str]) -> Plan: ...


POLICY: dict[str, Literal["revise", "cancel_draft", "review_dispatch"]] = {
    "supplier": "revise",
    "plant": "cancel_draft",
    "logistics": "review_dispatch",
}


class Replay:
    def propose(self, org, changed, memory):
        if changed is None:
            return Plan(proposal="escalate")
        return Plan(proposal=POLICY[org] if changed else "retain")


class State(TypedDict, total=False):
    case: str
    org: str
    replacement: str
    before: int
    corrected: int | None
    approved: bool
    changed: bool | None
    proposal: str
    verified: bool
    disposition: str


async def read_rating(engine, case, role):
    if role != "decision":
        raise PermissionError("role cannot call read_rating")
    capability = secrets.token_urlsafe(32)
    server = MCPServer("local-specification")

    @server.tool()
    def read_spec(grant: str) -> Reading:
        """Read the enrolled synthetic component temperature rating."""
        if not secrets.compare_digest(grant, capability):
            raise PermissionError("invalid grant")
        return Reading(value=125)

    async with Client(server) as client:
        result = await client.call_tool("read_spec", {"grant": capability})
        if result.is_error:
            raise ValueError("read failed")
        reading = Reading.model_validate(result.structured_content)
    record = InputRead(
        issuer="supplier",
        artifact=digest({"maxC": reading.value}),
        operation=digest([case, "thermal"]),
        field="maxC",
    )
    with engine.begin() as db:
        audit(db, {"read": record.model_dump(), "case": case})
    return reading.value


def graph(engine, saver, planner: Planner):
    def decide(s):
        before = asyncio.run(read_rating(engine, s["case"], "decision"))
        return {"before": before, "approved": before >= 100}

    def analyse(s):
        corrected = 85 if s["replacement"] == digest({"maxC": 85}) else None
        changed = None if corrected is None else s["approved"] != (corrected >= 100)
        return {"corrected": corrected, "changed": changed}

    def plan(s):
        with engine.connect() as db:
            memory = list(
                db.scalars(
                    text("SELECT correction FROM memory ORDER BY id DESC LIMIT 5")
                )
            )
        proposal = planner.propose(s["org"], s["changed"], memory)
        return Plan.model_validate(proposal).model_dump()

    def verify(s):
        valid = (
            s["before"] == 125
            and s["corrected"] == 85
            and s["approved"]
            and s["changed"] is True
            and s["proposal"] == POLICY[s["org"]]
        )
        return {"verified": valid}

    def coordinate(s):
        return {
            "disposition": "pending_recovery"
            if s["verified"] and s["org"] != "logistics"
            else "needs_human"
        }

    def instrument(name, fn):
        def run(state):
            result = fn(state)
            with engine.begin() as db:
                audit(
                    db, {"case": state["case"], "role": name, "result": digest(result)}
                )
            return result

        return run

    builder = StateGraph(State)
    prev = START
    for node in (decide, analyse, plan, verify, coordinate):
        name = node.__name__
        builder.add_node(name, instrument(name, node))
        builder.add_edge(prev, name)
        prev = name
    builder.add_edge(prev, END)
    return builder.compile(checkpointer=saver)


def replay(engine, case, org, replacement, planner=None):
    uri = engine.url.set(drivername="postgresql").render_as_string(hide_password=False)
    config = {"configurable": {"thread_id": digest([case, org, replacement])}}
    with PostgresSaver.from_conn_string(uri) as saver:
        if engine.url.username != "agent":
            saver.setup()
        flow = graph(engine, saver, planner or Replay())
        prior = flow.get_state(config)
        if prior.values and not prior.next:
            return prior.values
        initial = {"case": case, "org": org, "replacement": replacement}
        return flow.invoke(None if prior.values else initial, config)
