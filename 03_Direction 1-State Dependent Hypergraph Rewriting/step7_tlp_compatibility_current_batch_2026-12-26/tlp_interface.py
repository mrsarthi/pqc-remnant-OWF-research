"""Abstract Step-7 TLP interface for the exact-binary F_A family.

This file is intentionally NOT a secure SRE/rGC implementation.
It is a functional reference model for the Agrawal-Malavolta-Zhang compiler interface.
"""
from __future__ import annotations
from dataclasses import dataclass
import hashlib
import secrets

N = 320
ELL = 2
K = N * ELL
Q = 4

@dataclass
class Puzzle:
    x: bytes
    m: bytes
    r: bytes
    masked_bit: int
    # In a real TLP, x and m are replaced by a secure SRE/rGC encoding.


def xor_bytes(a: bytes, b: bytes) -> bytes:
    return bytes(x ^ y for x, y in zip(a, b))


def gl_inner_product(r: bytes, m: bytes) -> int:
    s = 0
    for a, b in zip(r, m):
        s ^= ((a & b).bit_count() & 1)
    return s


def toy_pgen(message_bit: int, x: bytes, m: bytes | None = None) -> Puzzle:
    if len(x) != 80:
        raise ValueError("x must be an 80-byte encoded q=4 state")
    if m is None:
        m = secrets.token_bytes(80)
    r = secrets.token_bytes(80)
    return Puzzle(x=x, m=m, r=r, masked_bit=gl_inner_product(r, m) ^ message_bit)


def toy_psolve(p: Puzzle, endpoint: bytes) -> int:
    """Functional check only; a real SRE solver would obtain m' at the endpoint."""
    # Endpoint is intentionally unused in this toy interface; real compiler uses it
    # internally to recover the masked message. Kept here to make the security boundary explicit.
    return gl_inner_product(p.r, p.m) ^ p.masked_bit


def generate_test_state(seed=b"step7-interface") -> bytes:
    return hashlib.shake_256(seed).digest(80)

if __name__ == "__main__":
    x = generate_test_state()
    p = toy_pgen(1, x)
    assert toy_psolve(p, b"\0" * 80) == 1
    print("PASS: toy TLP interface correctness; NOT cryptographically secure")
