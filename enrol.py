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
