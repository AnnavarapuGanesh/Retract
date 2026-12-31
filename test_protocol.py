import pytest
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from hypothesis import given
from hypothesis import strategies as st

from protocol import Artifact, Notice, Receipt, Route, classify, digest, resolved

private = {
    name: Ed25519PrivateKey.generate() for name in ("supplier", "plant", "logistics")
}
keys = {name: key.public_key() for name, key in private.items()}
subject = Artifact(issuer="supplier", artifact=digest({"temperature": 125}))
notice = Notice(
    **subject.model_dump(),
    case=digest("case"),
    reason="rating",
    replacement=digest({"temperature": 85}),
    created=10,
    expires=20,
).sign(private["supplier"])
root = Route(notice=notice, path=())
plant = root.forward("plant", private["supplier"])
end = plant.forward("logistics", private["plant"])


@given(st.integers())
def test_interval(now):
    if 10 <= now < 20:
        notice.check(subject, keys, now)
    else:
        with pytest.raises(ValueError):
            notice.check(subject, keys, now)


def test_authority():
    with pytest.raises(InvalidSignature):
        notice.sign(private["plant"]).check(subject, keys, 11)
    with pytest.raises(ValueError):
        notice.model_copy(update={"issuer": "plant"}).sign(private["plant"]).check(
            subject, keys, 11
        )


@given(st.text(min_size=1, max_size=25).filter(lambda x: x != "rating"))
def test_tampering(reason):
    with pytest.raises(InvalidSignature):
        notice.model_copy(update={"reason": reason}).check(subject, keys, 11)


def test_routing():
    Route.model_validate_json(end.model_dump_json()).check(
        subject, keys, 12, "plant", "logistics"
    )
    with pytest.raises(ValueError, match="cycle"):
        end.forward("supplier", private["logistics"])
    with pytest.raises(ValueError, match="path"):
        Route(notice=notice, path=end.path[1:]).check(
            subject, keys, 12, "plant", "logistics"
        )
    with pytest.raises(ValueError, match="endpoint"):
        end.check(subject, keys, 12, "supplier", "plant")


def test_receipts():
    receipt = Receipt(
        case=notice.case,
        artifact=subject.artifact,
        responder="plant",
        recipient="supplier",
        revision=1,
        status="recomputed",
        evidence=digest("synthetic"),
    ).sign(private["plant"])
    receipt.check(notice, keys, "plant", "supplier")
    with pytest.raises(ValueError):
        receipt.check(notice, keys, "plant", "supplier", 1)
    with pytest.raises(InvalidSignature):
        receipt.model_copy(update={"status": "compensated"}).check(
            notice, keys, "plant", "supplier"
        )


@pytest.mark.parametrize("state", ["failed", "unreachable", "needs_human"])
def test_closure(state):
    assert not resolved("unaffected", ["plant"], {})
    assert not resolved("recomputed", ["plant"], {"plant": state})
    assert not resolved(state, [], {})
    assert resolved("recomputed", ["plant"], {"plant": "compensated"})
    assert classify(None) == classify(True) == "needs_human"
    assert classify(False) == "unaffected"
