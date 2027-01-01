"""Loopback replay gateway. Only fixed peer endpoints can be called."""

import secrets
import time
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Lock
from typing import Literal

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict

from protocol import Receipt, digest, resolved

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
sessions: dict[str, dict] = {}
starts: deque[float] = deque()
lock = Lock()
client = httpx.Client(
    timeout=25,
    trust_env=False,
    follow_redirects=False,
    limits=httpx.Limits(max_keepalive_connections=72, keepalive_expiry=2),
)
pool = ThreadPoolExecutor(12)
orgs = ["supplier", "plant", "logistics"]


class Command(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    action: Literal[
        "start", "restart", "approve", "decline", "reset", "attack", "refresh"
    ]
    plan: str = ""
    passcode: str = ""
    attack: Literal["forged", "replayed", "injected"] = "forged"


@app.middleware("http")
async def protect(request, call_next):
    host = request.headers.get("host", "")
    if host not in ("localhost:8787",):
        return JSONResponse({}, 403)
    if request.method != "GET" and (
        request.headers.get("origin") != "http://" + host
        or request.headers.get("content-type") != "application/json"
        or not request.headers.get("content-length", "").isdigit()
        or int(request.headers["content-length"]) > 2048
    ):
        return JSONResponse({}, 403)
    response = await call_next(request)
    response.headers.update(
        {
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "Referrer-Policy": "no-referrer",
            "Cache-Control": "no-store"
            if request.url.path.startswith("/api") or request.url.path == "/"
            else "public, max-age=300",
            "Content-Security-Policy": "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'; object-src 'none'",
        }
    )
    return response


def session(request):
    now = time.monotonic()
    sid = request.cookies.get("retract", "")
    with lock:
        for old in [k for k, v in sessions.items() if now - v["born"] > 3600]:
            del sessions[old]
        if sid not in sessions:
            if len(sessions) >= 300:
                raise HTTPException(429)
            sid = secrets.token_urlsafe()
            sessions[sid] = {
                "born": now,
                "csrf": secrets.token_urlsafe(),
                "guard": Lock(),
                "case": None,
                "snapshot": None,
                "history": [],
                "attacks": [],
                "calls": deque(),
            }
        s = sessions[sid]
        calls = s["calls"]
        while calls and calls[0] < now - 60:
            calls.popleft()
        if len(calls) >= 150:
            raise HTTPException(429)
        calls.append(now)
    return sid, s


def snapshot(s):
    return {
        "csrf": s["csrf"],
        "incident": s["snapshot"],
        "attacks": s["attacks"],
        "history": s["history"],
    }


@app.get("/api/session")
def get_session(request: Request):
    sid, s = session(request)
    response = JSONResponse(snapshot(s))
    response.set_cookie(
        "retract", sid, httponly=True, samesite="strict", max_age=3600, secure=True
    )
    return response


def peer(org, path, body=None):
    url = f"http://{org}:8000/synthetic/{path}"
    scope = "reviewer" if path.endswith("/review") else org
    headers = {"Authorization": "Bearer " + (Path("/control") / scope).read_text()}
    try:
        response = (
            client.get(url, headers=headers)
            if body is None
            else client.post(url, json=body, headers=headers)
        )
    except httpx.TransportError:
        # Reads and receipt refreshes have no external effects. Never repeat issuance.
        if body is None:
            response = client.get(url, headers=headers)
        elif path.endswith("/refresh"):
            response = client.post(url, json=body, headers=headers)
        elif path.endswith("/review"):
            current = peer(org, path.split("/")[0])
            expected = "issued" if body["allow"] else "declined"
            if (
                current["plan"] == body["plan"]
                and current["state"]["credit"] == expected
            ):
                return current
            raise
        else:
            raise
    response.raise_for_status()
    return response.json()


def update(s):
    cid = s["case"]
    rows = list(pool.map(lambda org: peer(org, cid), orgs))
    signed = [Receipt.model_validate(r) for row in rows for r in row["receipts"]]
    complete = resolved(
        rows[0]["outcome"], orgs[1:], {r.responder: r.status for r in signed}
    )
    events = [
        {"org": name, "event": event}
        for name, row in zip(orgs, rows)
        for event in row["events"]
    ]
    s["snapshot"] = {
        "id": cid,
        "closed": complete,
        "rows": rows,
        "events": events,
        "commitment": digest(events),
    }


@app.post("/api/command")
def command(request: Request, cmd: Command):
    _, s = session(request)
    if not secrets.compare_digest(request.headers.get("x-csrf", ""), s["csrf"]):
        raise HTTPException(403, "Session changed. Reload before continuing.")
    if not s["guard"].acquire(blocking=False):
        raise HTTPException(409)
    try:
        print({"requested": cmd.action, "case": (s["case"] or "")[:10]}, flush=True)
        if (
            cmd.action in ("restart", "reset")
            and s["snapshot"]
            and cmd.plan != s["snapshot"]["rows"][2]["plan"]
        ):
            raise HTTPException(
                409, "The active case changed. Reload before continuing."
            )
        if cmd.action == "reset":
            s.update(case=None, snapshot=None, attacks=[], history=[])
        elif cmd.action in ("start", "restart"):
            if cmd.action == "start" and s["case"]:
                raise HTTPException(409)
            if cmd.action == "restart" and (
                not s["snapshot"]
                or s["snapshot"]["rows"][2]["state"]["credit"] == "pending"
            ):
                raise HTTPException(409)
            with lock:
                now = time.monotonic()
                while starts and starts[0] < now - 60:
                    starts.popleft()
                if len(starts) >= 25:
                    raise HTTPException(429)
                starts.append(now)
            new_case = {"case": peer("supplier", "start", {})["case"]}
            update(new_case)
            s.update(new_case, attacks=[])
        elif not s["case"]:
            raise HTTPException(409)
        elif cmd.action == "attack":
            result = peer("supplier", s["case"] + "/attack", {"kind": cmd.attack})
            s["attacks"] = [result] + s["attacks"][:9]
        else:
            if cmd.action in ("approve", "decline"):
                if not secrets.compare_digest(cmd.passcode.encode(), b"review-85"):
                    raise HTTPException(
                        403, "Check the demo reviewer passcode. No decision recorded."
                    )
                if not s["snapshot"] or cmd.plan != s["snapshot"]["rows"][2]["plan"]:
                    raise HTTPException(409)
                peer(
                    "logistics",
                    s["case"] + "/review",
                    {
                        "allow": cmd.action == "approve",
                        "role": "logistics:reviewer",
                        "plan": cmd.plan,
                    },
                )
            try:
                peer("supplier", s["case"] + "/refresh", {})
            finally:
                update(s)
        print({"completed": cmd.action, "case": (s["case"] or "")[:10]}, flush=True)
        return snapshot(s)
    except httpx.HTTPStatusError as err:
        if err.response.status_code == 409:
            raise HTTPException(
                409, "Review expired or already handled. Refresh the case."
            ) from err
        raise HTTPException(
            503, "Receipt update failed. Refresh before retrying."
        ) from err
    except httpx.HTTPError as err:
        print({"action": cmd.action, "error": type(err).__name__}, flush=True)
        raise HTTPException(503, "Peer unavailable or review expired") from err
    finally:
        s["guard"].release()


app.mount("/", StaticFiles(directory="/ui", html=True), name="web")
