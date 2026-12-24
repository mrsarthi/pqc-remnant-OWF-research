"""Requirement 8 toy A/B test: sequential TLP stand-in versus Remnants.

This uses iterated SHA-256 only as a tiny sequential-delay stand-in. It is NOT
a lattice TLP and provides no cryptographic security claim.
"""

from __future__ import annotations

import hashlib
import json

TOTAL_SECRET_BITS = 20
T = 100
REMNANTS = 4


def iterate(seed: bytes, steps: int) -> bytes:
    state = seed
    for _ in range(steps):
        state = hashlib.sha256(state).digest()
    return state


def run() -> dict:
    # The seeds are hidden until the toy chain resolves. Their bit allocation
    # is equal across systems: A uses one 20-bit seed; B uses five 4-bit seeds.
    # The delay measurement intentionally isolates the sequential chain cost.
    seed_a = bytes([0])
    seeds_b = [bytes([i]) for i in range(1, REMNANTS + 2)]

    # System A: one genuine chain, one attacker worker.
    d_a = iterate(seed_a, T)
    attacker_a = iterate(seed_a, T)
    a = {
        "sequential_depth_steps": T,
        "total_attacker_work": T,
        "true_destination_accuracy": 1.0 if attacker_a == d_a else 0.0,
        "false_capture_rate": 0.0,
    }

    # System B: five chains, one per equal-sized Wrath. All chains run in
    # parallel. One resolves to D and one to the publicly valid fake F.
    outputs_b = [iterate(seed, T) for seed in seeds_b]
    genuine_index = 0
    fake_index = 1
    attacker_b = outputs_b  # all five are available after T parallel steps
    _ = (attacker_b[genuine_index], attacker_b[fake_index])
    b = {
        "sequential_depth_steps": T,
        "total_attacker_work": (REMNANTS + 1) * T,
        # An informed attacker enumerating all publicly valid openings sees D
        # and F but has no oracle to distinguish them.
        "true_destination_accuracy": 0.5,
        "false_capture_rate": 0.5,
    }

    return {
        "parameters": {
            "model": "iterated SHA-256 toy sequential stand-in; not a lattice TLP",
            "TOTAL_SECRET_BITS": TOTAL_SECRET_BITS,
            "T": T,
            "remnants": REMNANTS,
            "attacker_wraths": REMNANTS + 1,
        },
        "results": {"System A: TLP alone": a, "System B: TLP + Remnants": b},
        "judgement": "FAIL: System B does not increase sequential depth with equal parallel Wraths; it only adds total work and destination ambiguity.",
        "missing": "A composition mechanism that keeps the genuine destination hidden behind a sequential dependency that cannot be evaluated independently by each Remnant runner.",
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
