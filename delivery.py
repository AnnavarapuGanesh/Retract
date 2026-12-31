"""Caller owns transaction boundaries. Never hold a lease transaction across I/O."""

from sqlalchemy import text

from protocol import canonical, digest


def audit(db, event):
    db.execute(text("SELECT pg_advisory_xact_lock(71010)"))
    previous = (
        db.scalar(text("SELECT checksum FROM audit ORDER BY seq DESC LIMIT 1"))
        or "0" * 64
    )
    body = canonical(event).decode()
    db.execute(
        text("INSERT INTO audit(body, previous, checksum) VALUES (:b,:p,:c)"),
        {"b": body, "p": previous, "c": digest([previous, body])},
    )


def intact(rows):
    previous = "0" * 64
    for row in rows:
        if row.previous != previous or row.checksum != digest([previous, row.body]):
            return False
        previous = row.checksum
    return True


def receive(db, route, subject, keys, now, peer, local, targets, key):
    route.check(subject, keys, now, peer, local)
    notice = route.notice
    values = {"i": notice.issuer, "c": notice.case, "h": digest(notice.model_dump())}
    inserted = db.scalar(
        text("""
        INSERT INTO inbox VALUES (:i,:c,:h) ON CONFLICT DO NOTHING RETURNING root_hash
    """),
        values,
    )
    if inserted is None:
        known = db.scalar(
            text("SELECT root_hash FROM inbox WHERE issuer=:i AND cid=:c"), values
        )
        if known != values["h"]:
            raise ValueError("conflicting notice")
        return False
    visited = {notice.issuer, *(h.recipient for h in route.path)}
    for target in sorted(set(targets) - visited):
        forward = route.forward(target, key)
        db.execute(
            text("""
          INSERT INTO outbox(issuer,cid,recipient,body,due) VALUES (:i,:c,:t,:body,:now)
        """),
            dict(**values, t=target, body=forward.model_dump_json(), now=now),
        )
    audit(db, {"accepted": values["h"]})
    return True


def claim(db, now, retry=False, case=None):
    return db.execute(
        text("""
        UPDATE outbox SET state='leased', due=:now+30, attempts=attempts+1
        WHERE id=(SELECT id FROM outbox WHERE state IN ('ready','leased') AND due<=:now
                  AND (CAST(:case AS text) IS NULL OR cid=:case)
                  AND (NOT :retry OR attempts>0 OR due<=:now-2) ORDER BY due,id LIMIT 1 FOR UPDATE SKIP LOCKED)
        RETURNING *
    """),
        {"now": now, "retry": retry, "case": case},
    ).first()


def finish(db, job, now, acknowledged):
    state = "done" if acknowledged else ("dead" if job.attempts >= 5 else "ready")
    result = db.execute(
        text("""
        UPDATE outbox SET state=:state, due=:due
        WHERE id=:id AND attempts=:attempt AND state='leased'
    """),
        {
            "id": job.id,
            "attempt": job.attempts,
            "state": state,
            "due": now + 2 ** min(6, job.attempts),
        },
    )
    if not result.rowcount:
        raise ValueError("stale lease")
    audit(db, {"delivery": job.id, "attempt": job.attempts, "state": state})
    return state
