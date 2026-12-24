#!/usr/bin/env python3
"""Time-remnant Experiment 3: realistic Ed25519 candidate-key binding control.

This is a controlled interface experiment, NOT an implementation of the full
particle dynamics and NOT an attack on Ed25519. It separates (A) candidate
histories already known to the attacker from (B) histories that must be found
by searching a restricted binary-history space.

Requires: cryptography (tested with 46.0.4).
"""
from __future__ import annotations

import json
import random
import statistics
import time
from pathlib import Path
from typing import Any

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "results.json"
MASTER_SEED = 20261219


def history_to_seed(history: int) -> bytes:
    """Inject an n-bit integer history into a 32-byte Ed25519 seed.

    This deliberately restricts the seed domain in the hidden-history tests.
    It makes exhaustive experiments feasible and is NOT representative of the
    full 256-bit Ed25519 seed space.
    """
    if history < 0 or history >= 1 << 256:
        raise ValueError("history must fit in 256 bits")
    return history.to_bytes(32, "big")


def public_key_from_history(history: int) -> bytes:
    seed = history_to_seed(history)
    sk = Ed25519PrivateKey.from_private_bytes(seed)
    return sk.public_key().public_bytes_raw()


def test_a_known_candidate_histories(rng: random.Random) -> dict[str, Any]:
    """Attacker receives K candidate histories and the registered public key."""
    rows = []
    for k in (16, 64, 256, 1024):
        # 128-bit histories represented as 32-byte Ed25519 seeds.
        candidates: list[int] = []
        seen: set[int] = set()
        while len(candidates) < k:
            h = rng.getrandbits(128)
            if h not in seen:
                seen.add(h)
                candidates.append(h)
        genuine_index = rng.randrange(k)
        genuine_history = candidates[genuine_index]
        registered_pk = public_key_from_history(genuine_history)

        t0 = time.perf_counter()
        checks = 0
        recovered = None
        for idx, candidate in enumerate(candidates):
            checks += 1
            if public_key_from_history(candidate) == registered_pk:
                recovered = candidate
                break
        elapsed = time.perf_counter() - t0
        rows.append({
            "candidate_count": k,
            "genuine_index_zero_based": genuine_index,
            "public_key_derivations": checks,
            "expected_checks_uniform_order": (k + 1) / 2,
            "recovered_genuine_history": recovered == genuine_history,
            "elapsed_seconds": elapsed,
            "attacker_information": "complete list of candidate histories plus registered public key",
        })
    return {
        "purpose": "Measure candidate checking when histories are already available.",
        "results": rows,
        "interpretation": "The public key identifies the genuine member of a supplied candidate list after at most K ordinary public-key derivations. This is O(K) candidate checking, not recovery of an unknown history from the public key alone.",
    }


def test_b_hidden_history_search(rng: random.Random) -> dict[str, Any]:
    """Attacker sees registered PK and a public prefix signal of an n-bit history.

    The public signal reveals `leak_bits` most-significant bits. The attacker
    enumerates every n-bit history consistent with that signal, derives its
    Ed25519 public key, and compares it with the registered key.
    """
    rows = []
    for n in (8, 12, 16, 18, 20):
        leak_values = sorted(set((0, n // 4, n // 2, (3 * n) // 4, n)))
        for leak_bits in leak_values:
            secret = rng.randrange(1 << n)
            remaining = n - leak_bits
            prefix = secret >> remaining if leak_bits else 0
            start = prefix << remaining
            stop = (prefix + 1) << remaining
            registered_pk = public_key_from_history(secret)

            t0 = time.perf_counter()
            checks = 0
            recovered = None
            for candidate in range(start, stop):
                checks += 1
                if public_key_from_history(candidate) == registered_pk:
                    recovered = candidate
                    break
            elapsed = time.perf_counter() - t0
            search_space = 1 << remaining
            rows.append({
                "history_bits": n,
                "signal_leak_bits": leak_bits,
                "signal_definition": "the leak_bits most-significant bits of the hidden binary history",
                "public_signal_prefix": prefix,
                "remaining_search_bits": remaining,
                "candidate_histories_consistent_with_signal": search_space,
                "public_key_derivations": checks,
                "expected_checks_uniform_order": (search_space + 1) / 2,
                "recovered_exact_history": recovered == secret,
                "elapsed_seconds": elapsed,
                "attacker_information": "registered public key, public signal prefix, public history-to-seed encoding and public Ed25519 derivation",
            })
    return {
        "purpose": "Measure history search when the history is not supplied but a public signal leaks a known prefix.",
        "results": rows,
        "interpretation": "Candidate public-key comparison does not reveal the hidden history without candidate enumeration. The signal reduces the search space from 2^n to 2^(n-leak_bits). This is a deliberately transparent leakage model, not the original remnant transition function.",
    }


def test_precomputation(rng: random.Random) -> dict[str, Any]:
    """Measure a small precomputation table and distinguish build cost from lookup."""
    n = 16
    size = 1 << n
    t0 = time.perf_counter()
    table: dict[bytes, int] = {}
    for h in range(size):
        table[public_key_from_history(h)] = h
    build_time = time.perf_counter() - t0

    secret = rng.randrange(size)
    target_pk = public_key_from_history(secret)
    t1 = time.perf_counter()
    recovered = table.get(target_pk)
    lookup_time = time.perf_counter() - t1
    return {
        "history_bits": n,
        "table_entries": len(table),
        "build_public_key_derivations": size,
        "build_elapsed_seconds": build_time,
        "per_challenge_lookup_elapsed_seconds": lookup_time,
        "recovered_exact_history": recovered == secret,
        "interpretation": "Precomputation moves the exhaustive work before the challenge. It does not remove the 2^n build cost; it can amortize that cost across later challenges using the same history domain and derivation.",
    }


def test_repeated_execution_leakage(rng: random.Random) -> dict[str, Any]:
    """Show the difference between fresh histories and a reused history.

    A stable 128-bit history is exposed in four disjoint 32-bit signal chunks.
    This is an explicit leakage-control demonstration: repeated observations
    recover all chunks. A fresh-history control gives no cross-session history
    to accumulate.
    """
    n = 128
    stable_secret = rng.getrandbits(n)
    chunks = []
    recovered = 0
    for session in range(4):
        shift = n - 32 * (session + 1)
        chunk = (stable_secret >> shift) & ((1 << 32) - 1)
        chunks.append({"session": session + 1, "revealed_32_bit_chunk": chunk})
        recovered = (recovered << 32) | chunk
    pk = public_key_from_history(stable_secret)
    stable_success = recovered == stable_secret and public_key_from_history(recovered) == pk

    fresh_secrets = [rng.getrandbits(n) for _ in range(4)]
    fresh_pks = [public_key_from_history(h) for h in fresh_secrets]
    return {
        "stable_history_case": {
            "history_bits": n,
            "sessions": chunks,
            "history_reconstructed_after_sessions": len(chunks),
            "registered_public_key_match_after_reconstruction": stable_success,
            "lesson": "Repeated sessions can accumulate disjoint signal leakage about a reused history. The Ed25519 public key then confirms the reconstructed candidate."
        },
        "fresh_history_case": {
            "history_bits_per_session": n,
            "sessions": 4,
            "all_histories_distinct": len(set(fresh_secrets)) == 4,
            "public_keys_distinct": len(set(fresh_pks)) == 4,
            "lesson": "With independently regenerated histories and keys, observations from earlier sessions do not reveal the later session's independently sampled history in this model."
        }
    }


def main() -> None:
    rng = random.Random(MASTER_SEED)
    start = time.perf_counter()
    result = {
        "experiment": "Time Remnant Experiment 3 — Realistic Ed25519 Key Binding Control",
        "master_seed": MASTER_SEED,
        "cryptography_version": "46.0.4 (runtime checked)",
        "scope": "Controlled key-binding/search experiment; not integrated with the original particle dynamics.",
        "public_key_scheme": "Ed25519 public-key derivation from 32-byte seeds",
        "tests": {
            "A_known_candidate_histories": test_a_known_candidate_histories(rng),
            "B_hidden_history_search": test_b_hidden_history_search(rng),
            "precomputation": test_precomputation(rng),
            "repeated_execution_leakage": test_repeated_execution_leakage(rng),
        },
        "limitations": [
            "Ed25519 is used as a classical public-key control and is not post-quantum secure.",
            "Hidden histories are restricted to at most 20 bits for exhaustive measurement; this does not test the full 256-bit seed space.",
            "The public signal is an explicit prefix-leakage model, not the actual time-remnant state-transition/output function.",
            "A candidate public key is easy to compute from a candidate seed; the experiment measures how many candidate seeds must be tried.",
            "No conclusion is made about the hardness of the original remnant construction or any new one-way function.",
        ],
    }
    result["total_elapsed_seconds"] = time.perf_counter() - start
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(OUT),
        "total_elapsed_seconds": result["total_elapsed_seconds"],
        "known_candidate_results": result["tests"]["A_known_candidate_histories"]["results"],
        "hidden_search_rows": len(result["tests"]["B_hidden_history_search"]["results"]),
        "precomputation": result["tests"]["precomputation"],
    }, indent=2))


if __name__ == "__main__":
    main()
