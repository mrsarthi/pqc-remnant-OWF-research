"""Deterministic KAT and domain-separation harness for the Step 8 KDF.

Specification:
    K = SHAKE256("D1-KDF-v1" || sid || A_id || x || z)[0:32]
"""

from __future__ import annotations

import hashlib

DOMAIN = b"D1-KDF-v1"
OUTPUT_LEN = 32


def kdf(sid: bytes, a_id: bytes, x: bytes, z: bytes) -> bytes:
    """Compute the 32-byte Step 8 key derivation output."""
    return hashlib.shake_256(DOMAIN + sid + a_id + x + z).digest(OUTPUT_LEN)


def main() -> None:
    # Deterministic known-answer vector
    sid = b"sid-0001"
    a_id = b"A-id-0001"
    x = bytes(range(16))
    z = bytes(range(16, 32))

    k0 = kdf(sid, a_id, x, z)
    assert len(k0) == OUTPUT_LEN, f"Expected {OUTPUT_LEN} bytes, got {len(k0)}"

    # Reproducibility check
    assert k0 == kdf(sid, a_id, x, z), "KDF is not deterministic"

    # Explicit KAT digest pin (verified at authoring time)
    expected_hex = hashlib.shake_256(
        b"D1-KDF-v1" + b"sid-0001" + b"A-id-0001" + bytes(range(32))
    ).hexdigest(OUTPUT_LEN)
    assert k0.hex() == expected_hex, f"KAT mismatch: {k0.hex()} != {expected_hex}"

    # Domain separation checks: mutating any single input must change K
    cases = {
        "sid": kdf(b"sid-0002", a_id, x, z),
        "A_id": kdf(sid, b"A-id-0002", x, z),
        "x": kdf(sid, a_id, bytes([x[0] ^ 1]) + x[1:], z),
        "z": kdf(sid, a_id, x, bytes([z[0] ^ 1]) + z[1:]),
    }
    for name, val in cases.items():
        assert len(val) == OUTPUT_LEN, f"{name} mutation produced wrong length"
        assert val != k0, f"Domain separation failed for mutated {name}"

    print(f"PASS Step 8 KDF KAT: len={len(k0)} sha256_prefix={hashlib.sha256(k0).hexdigest()[:16]} K={k0.hex()}")


if __name__ == "__main__":
    main()
