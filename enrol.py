"""One-shot enrolment for an isolated synthetic test network."""

from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

for org in ("supplier", "plant", "logistics"):
    path = Path("/keys") / org / "private"
    if not path.exists():
        path.write_bytes(Ed25519PrivateKey.generate().private_bytes_raw())
        path.chmod(0o600)
    key = Ed25519PrivateKey.from_private_bytes(path.read_bytes())
    (Path("/public") / org).write_bytes(key.public_key().public_bytes_raw())
    import secrets

    for target in (
        path.parent / "password",
        path.parent / "token",
        Path("/admin") / org / "password",
    ):
        if not target.exists():
            target.write_text(secrets.token_hex(32))
    (Path("/control") / org).write_text((path.parent / "token").read_text())
    if org == "logistics":
        reviewer = path.parent / "reviewer"
        if not reviewer.exists():
            reviewer.write_text(secrets.token_hex(32))
        (Path("/control") / "reviewer").write_text(reviewer.read_text())
