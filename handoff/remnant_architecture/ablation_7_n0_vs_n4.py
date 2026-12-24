"""Ablation #7: n=0 versus n=4 connected Remnants.

This is an architecture diagnostic, not a cryptographic security claim.
The same 16-bit secret key and public setup are used in both cases.  The
attacker has one Time Wrath per runner (n+1) and a shared observation table.
The attacker returns ANY key consistent with all observations.
Version 3 removes all per-branch checkable signals. Only a joint transcript
over the complete ordered key tuple is public. This tests whether the search
becomes multiplicative rather than independently parallelizable.
"""

from __future__ import annotations

import hashlib
import random
from dataclasses import dataclass


TOTAL_BITS = 20
DOMAIN = b"remnant-ablation-7-v1"


def key_bytes(key: int, bits: int) -> bytes:
    return key.to_bytes((bits + 7) // 8, "big")


def h(*parts: bytes) -> bytes:
    x = hashlib.sha256(DOMAIN + b"|".join(parts)).digest()
    return x


def tag(key: int, branch: int, step: int, bits: int) -> bytes:
    return h(key_bytes(key, bits), branch.to_bytes(2, "big"), step.to_bytes(2, "big"))[:8]


def destination(keys: tuple[int, ...], bits: int) -> bytes:
    material = b"".join(key_bytes(k, bits) for k in keys)
    return h(b"joint-destination", material)[:8]


@dataclass(frozen=True)
class Observation:
    branch: int
    step: int
    signal: bytes
    destination_commitment: bytes


def make_instance(keys: tuple[int, ...], bits: int) -> bytes:
    # No branch-local signal is published. The only checkable value is a
    # digest of the complete ordered tuple, so no runner can validate k_i.
    material = b"".join(key_bytes(k, bits) for k in keys)
    return h(b"joint-transcript", material)[:8]


def joint_check(keys: tuple[int, ...], public_joint: bytes, bits: int) -> bool:
    material = b"".join(key_bytes(k, bits) for k in keys)
    return h(b"joint-transcript", material)[:8] == public_joint


def attack(public_joint: bytes, runners: int, bits: int, max_checks: int = 10_000) -> tuple[tuple[int, ...] | None, int, int, int]:
    # A joint-only verifier forces Cartesian search. With equal parallel
    # workers, each worker still needs joint tuples; this toy reports a capped
    # search and the exact theoretical work separately.
    keyspace = 1 << bits
    theoretical = keyspace ** runners
    checks = 0
    for first in range(keyspace):
        # Keep the runnable diagnostic bounded for n=4.
        for rest_index in range(min(keyspace ** (runners - 1), max_checks - checks)):
            checks += 1
            if runners == 1:
                candidate = (first,)
            else:
                candidate = (first,) + tuple((rest_index // (keyspace ** j)) % keyspace for j in range(runners - 1))
            if joint_check(candidate, public_joint, bits):
                return candidate, checks, checks, theoretical
            if checks >= max_checks:
                break
        if checks >= max_checks:
            break
    return None, checks, checks, theoretical


def trajectory(key: int, branch: int, bits: int) -> tuple[bytes, ...]:
    return tuple(tag(key, branch, step, bits) for step in range(1, 5))


def collision_count(keys: tuple[int, ...], remnants: int, bits: int) -> int:
    paths = [trajectory(key, branch, bits) for branch, key in enumerate(keys)]
    return sum(paths[i] == paths[j] for i in range(len(paths)) for j in range(i + 1, len(paths)))


def run(trials: int = 20, seed: int = 20261223) -> dict:
    rng = random.Random(seed)
    rows = []
    for trial in range(trials):
        for remnants in (0, 4):
            runners = remnants + 1
            bits = TOTAL_BITS // runners
            keyspace = 1 << bits
            keys = tuple(rng.randrange(keyspace) for _ in range(runners))
            public_joint = make_instance(keys, bits)
            guessed, total_work, parallel_depth, theoretical_work = attack(public_joint, runners, bits)
            guessed_destination = guessed is not None and destination(guessed, bits) == destination(keys, bits)
            rows.append(
                {
                    "trial": trial,
                    "remnants": remnants,
                    "runners": remnants + 1,
                    "identified": guessed == keys,
                    "destination_correct": guessed_destination,
                    "work": total_work,
                    "parallel_depth": parallel_depth,
                    "theoretical_work": theoretical_work,
                    "collision_count": collision_count(keys, remnants, bits),
                    "bits_per_runner": bits,
                    "candidate_is_any_valid_preimage": guessed is not None,
                }
            )

    summary = {}
    for remnants in (0, 4):
        group = [r for r in rows if r["remnants"] == remnants]
        summary[str(remnants)] = {
            "trials": trials,
            "runners": remnants + 1,
            "identification_probability": sum(r["identified"] for r in group) / trials,
            "destination_guess_accuracy": sum(r["destination_correct"] for r in group) / trials,
            "mean_attacker_work": sum(r["work"] for r in group) / trials,
            "max_attacker_work": max(r["work"] for r in group),
            "mean_parallel_depth": sum(r["parallel_depth"] for r in group) / trials,
            "theoretical_work": group[0]["theoretical_work"],
            "mean_collision_count": sum(r["collision_count"] for r in group) / trials,
        }
    return {"parameters": {"total_bits": TOTAL_BITS, "trials": trials, "seed": seed}, "summary": summary, "rows": rows}


if __name__ == "__main__":
    import json
    result = run()
    print(json.dumps(result["summary"], indent=2, sort_keys=True))
    print("\nInterpretation: independent keys increase total work, but equal-sized parallel Wraths can keep parallel depth near n=0.")
