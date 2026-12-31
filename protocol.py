"""Immutable, domain-separated v1 wire records."""

import json
from hashlib import sha256
from typing import Annotated, Literal

from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)
from pydantic import BaseModel, ConfigDict, Field

Org = Literal["supplier", "plant", "logistics"]
Digest = Annotated[str, Field(pattern="^[a-f0-9]{64}$")]
Status = Literal[
    "unaffected", "recomputed", "compensated", "needs_human", "failed", "unreachable"
]
CLOSED = {"unaffected", "recomputed", "compensated"}


def canonical(value):
    return json.dumps(
        value, ensure_ascii=True, separators=(",", ":"), sort_keys=True, allow_nan=False
    ).encode()


def digest(value):
    return sha256(canonical(value)).hexdigest()


class Record(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)


class Artifact(Record):
    issuer: Org
    artifact: Digest


class InputRead(Artifact):
    operation: Digest
    field: str


class Decision(Record):
    operation: Digest
    outcome: Digest


class Action(Decision):
    kind: Literal["reversible", "compensable", "irreversible"]


class DependencyEdge(Record):
    source: Digest
    target: Digest
    field: str | None


class Signed(Record):
    signature: str = Field(default="", pattern="^([0-9a-f]{128})?$")

    def payload(self):
        return (
            b"retract/v1/"
            + type(self).__name__.encode()
            + b"|"
            + canonical(self.model_dump(mode="json", exclude={"signature"}))
        )

    def sign(self, key: Ed25519PrivateKey):
        return self.model_copy(update={"signature": key.sign(self.payload()).hex()})

    def verify(self, key: Ed25519PublicKey):
        key.verify(bytes.fromhex(self.signature), self.payload())


class Notice(Signed, Artifact):
    case: Digest
    reason: str = Field(min_length=1, max_length=512)
    replacement: Digest | None
    created: int
    expires: int

    def check(self, subject: Artifact, keys, now: int):
        if (self.issuer, self.artifact) != (subject.issuer, subject.artifact):
            raise ValueError("unknown origin")
        if not self.created <= now < self.expires:
            raise ValueError("outside validity")
        self.verify(keys[subject.issuer])


class Hop(Signed):
    parent: Digest
    sender: Org
    recipient: Org


class Route(Record):
    notice: Notice
    path: tuple[Hop, ...] = Field(max_length=2)

    def forward(self, recipient, key):
        visited = [self.notice.issuer] + [h.recipient for h in self.path]
        if recipient in visited:
            raise ValueError("cycle")
        hop = Hop(
            parent=digest(self.model_dump()), sender=visited[-1], recipient=recipient
        )
        return Route(notice=self.notice, path=self.path + (hop.sign(key),))

    def check(self, subject, keys, now, peer, local):
        self.notice.check(subject, keys, now)
        prefix = Route(notice=self.notice, path=())
        visited = [self.notice.issuer]
        for hop in self.path:
            if (
                hop.sender != visited[-1]
                or hop.parent != digest(prefix.model_dump())
                or hop.recipient in visited
            ):
                raise ValueError("invalid path")
            hop.verify(keys[hop.sender])
            visited.append(hop.recipient)
            prefix = Route(notice=self.notice, path=prefix.path + (hop,))
        if visited[-2:] != [peer, local]:
            raise ValueError("wrong endpoint")


class Receipt(Signed):
    case: Digest
    artifact: Digest
    responder: Org
    recipient: Org
    revision: int = Field(ge=1)
    status: Status
    evidence: Digest

    def check(self, notice, keys, peer, local, previous=0):
        if (self.case, self.artifact, self.responder, self.recipient) != (
            notice.case,
            notice.artifact,
            peer,
            local,
        ) or self.revision <= previous:
            raise ValueError("invalid receipt binding")
        self.verify(keys[peer])


def resolved(local, expected, verified):
    return (
        local in CLOSED
        and set(verified) == set(expected)
        and all(status in CLOSED for status in verified.values())
    )


def classify(changed: bool | None) -> Status:
    if changed is None:
        return "needs_human"
    return "needs_human" if changed else "unaffected"
