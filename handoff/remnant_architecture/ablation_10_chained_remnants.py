"""Ablation 10: chained Remnants versus equivalent longer TLP chain.

Iterated SHA-256 is used only as a toy sequential stand-in, not as a lattice
TLP or a cryptographic security claim.
"""

from __future__ import annotations

import hashlib
import json

T = 100
REMNANTS = 4


def iterate(state: bytes, steps: int) -> bytes:
    for _ in range(steps):
        state = hashlib.sha256(state).digest()
    return state


def run() -> dict:
    seed = b"toy-seed"

    # A: one ordinary TLP-like chain.
    a_output = iterate(seed, T)
    a = {
        "sequential_depth_steps": T,
        "total_attacker_work": T,
        "parallel_wraths": 1,
        "output_resolved": bool(a_output),
    }

    # B: creation is chained. R_i cannot start until R_{i-1}'s output exists.
    # Parents remain active, but their already-computed prefix is not repeated.
    state = seed
    creation_outputs = []
    for _ in range(REMNANTS + 1):
        state = iterate(state, T)
        creation_outputs.append(state)
    b = {
        "sequential_depth_steps": (REMNANTS + 1) * T,
        "total_attacker_work": (REMNANTS + 1) * T,
        "parallel_wraths": REMNANTS + 1,
        "creation_events": len(creation_outputs),
        "output_resolved": bool(creation_outputs[-1]),
    }

    # A2: the direct control: no Remnants, simply make the TLP 5x longer.
    a2_output = iterate(seed, (REMNANTS + 1) * T)
    a2 = {
        "sequential_depth_steps": (REMNANTS + 1) * T,
        "total_attacker_work": (REMNANTS + 1) * T,
        "parallel_wraths": 1,
        "output_resolved": bool(a2_output),
    }

    # This toy B is intentionally equivalent to A2 in its sequential work.
    pass_gate = (
        b["sequential_depth_steps"] > a["sequential_depth_steps"]
        and b["sequential_depth_steps"] > a2["sequential_depth_steps"]
        and b["total_attacker_work"] < a2["total_attacker_work"]
    )
    return {
        "parameters": {
            "model": "iterated SHA-256 toy sequential stand-in; not a lattice TLP",
            "T": T,
            "remnants": REMNANTS,
            "parent_remains_active": True,
            "attacker_wraths": 5,
        },
        "results": {
            "System A: TLP alone": a,
            "System B: Chained Remnants": b,
            "System A2: single 5T TLP": a2,
        },
        "judgement": (
            "PASS" if pass_gate else
            "FAIL: System B equals a 5T sequential chain in this toy model; it does not beat System A2."
        ),
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
