"""All mutations below affect synthetic local records only."""

import time

from sqlalchemy import text

from delivery import audit
from protocol import canonical, digest


def trace(edges, root):
    seen, pending = set(), [root]
    while pending:
        item = pending.pop()
        if item not in seen:
            seen.add(item)
            pending.extend(edges.get(item, ()))
    return seen


def recover(db, n, org, result):
    edges = {
        "maxC": ["thermal", "design"],
        "thermal": ["design", "draft"],
        "design": ["draft", "export"],
        "export": ["shipment"],
        "packaging": ["similar"],
    }
    affected = trace(edges, "maxC")
    verified = (
        result["verified"]
        and result["case"] == n.case
        and result["org"] == org
        and result["replacement"] == n.replacement == digest({"maxC": 85})
    )
    state = {"verified": verified}
    outcome = "recomputed" if verified else "needs_human"
    if org == "plant":
        state.update(
            edges=edges,
            design="withdrawn" if verified else "pending",
            draft="cancelled" if verified and "draft" in affected else "draft",
            similar="draft",
            affected=sorted(affected),
        )
    elif org == "logistics":
        state.update(shipment="dispatched", credit="pending")
        outcome = "needs_human"
    elif verified:
        state.update(maxC=85)
    plan = digest([n.case, n.replacement, org, state, "synthetic credit", n.expires])
    created = db.scalar(
        text("""INSERT INTO recovery(cid,organization,plan,state,expires,outcome)
        VALUES(:c,:o,:p,CAST(:s AS jsonb),:e,:r) ON CONFLICT DO NOTHING RETURNING cid"""),
        {
            "c": n.case,
            "o": org,
            "p": plan,
            "s": canonical(state).decode(),
            "e": n.expires,
            "r": outcome,
        },
    )
    if created:
        if result.get("template"):
            audit(
                db,
                {
                    "case": n.case,
                    "read": {
                        "field": "maxC",
                        "artifact": n.artifact,
                        "source_checkpoint": result["template"],
                    },
                },
            )
        audit(db, {"case": n.case, "recovery": state, "plan": plan})
    return read(db, n.case)


def read(db, case):
    return dict(
        db.execute(text("SELECT * FROM recovery WHERE cid=:c"), {"c": case})
        .mappings()
        .one()
    )


def approve(db, case, plan, allow, role):
    if role != "logistics:reviewer" or type(allow) is not bool:
        raise PermissionError("reviewer required")
    row = db.execute(
        text("SELECT * FROM recovery WHERE cid=:c FOR UPDATE"), {"c": case}
    ).one()
    if (
        row.organization != "logistics"
        or not row.state["verified"]
        or row.plan != plan
        or row.expires <= time.time()
        or row.state["credit"] != "pending"
    ):
        raise ValueError("invalid or spent approval")
    state = dict(row.state, credit="issued" if allow else "declined")
    db.execute(
        text("""UPDATE recovery SET state=CAST(:s AS jsonb), outcome=:o,
                    revision=revision+1 WHERE cid=:c"""),
        {
            "c": case,
            "s": canonical(state).decode(),
            "o": "compensated" if allow else "needs_human",
        },
    )
    saved = read(db, case)
    if saved["state"] != state or state["shipment"] != "dispatched":
        raise ValueError("verification failed")
    db.execute(
        text("INSERT INTO memory(cid,correction) VALUES(:c,:r)"),
        {"c": case, "r": state["credit"]},
    )
    audit(db, {"case": case, "review": state["credit"], "plan": plan, "actor": role})
    return saved
