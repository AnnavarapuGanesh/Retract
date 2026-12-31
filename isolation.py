"""Execute inside each service container."""

import os
import socket

from sqlalchemy import text

from service import engine

local = os.environ["ORG"]
with engine.connect() as db:
    assert db.scalar(text("SELECT 1")) == 1
for org in {"supplier", "plant", "logistics"} - {local}:
    try:
        socket.getaddrinfo(org + "-db", 5432)
    except socket.gaierror:
        continue
    raise AssertionError("foreign database unexpectedly visible")
print(local, "private database check passed")
