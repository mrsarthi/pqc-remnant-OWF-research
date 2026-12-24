#!/usr/bin/env python3
"""C-TLP-inspired multi-Remnant chain pilot.

IMPORTANT SCOPE:
This is a protocol-logic simulation, NOT an implementation of the
Agrawal-Malavolta-Zhang lattice TLP, PaperCraft, or a secure VDF.

The idealized one-bit TLP is modelled by T iterations of SHA-256 on a
random 256-bit challenge seed. Each stage's key consists of 256 such
independent delayed bits. AES-256-GCM then encrypts the next stage's
challenge-seed vector. This lets us test the dependency graph:
  - all challenges exposed -> stages can be solved in parallel;
  - next challenge hidden under the previous stage key -> serial unlock;
  - challenge reuse or predictable challenges -> precomputation shortcut.

The measured SHA-256 timings are only implementation timings for this toy.
They say nothing about lattice security or real-world sequentiality.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import secrets
import sys
import time
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
except ImportError as exc:  # pragma: no cover
    raise SystemExit(
        "Missing dependency: cryptography. Install with: python -m pip install cryptography"
    ) from exc


DOMAIN_STEP = b"REMNANT-TLP-PILOT/STEP/v1"
DOMAIN_KEY = b"REMNANT-TLP-PILOT/STAGE-KEY/v1"
NONCE_BYTES = 12
SEED_BYTES = 32
KEY_BYTES = 32


def delayed_bit(seed: bytes, iterations: int) -> int:
    """Toy sequential bit: repeat a domain-separated SHA-256 chain."""
    if len(seed) != SEED_BYTES:
        raise ValueError(f"challenge seed must be {SEED_BYTES} bytes")
    if iterations < 1:
        raise ValueError("iterations must be >= 1")
    state = seed
    for _ in range(iterations):
        state = hashlib.sha256(DOMAIN_STEP + state).digest()
    return state[0] & 1


def derive_stage_key(seed_vector: list[bytes], iterations: int) -> tuple[bytes, int]:
    """Evaluate independent one-bit toy puzzles in parallel conceptually."""
    if len(seed_vector) != 256:
        raise ValueError("this pilot models a 256-bit stage key using 256 one-bit puzzles")
    bits = bytearray(32)
    for i, seed in enumerate(seed_vector):
        bit = delayed_bit(seed, iterations)
        bits[i // 8] |= bit << (7 - (i % 8))
    # Domain-separated key derivation from all delayed bits.
    key = hashlib.sha256(DOMAIN_KEY + bytes(bits)).digest()
    return key, 256 * iterations


def serialize_seed_vector(seeds: list[bytes]) -> bytes:
    if len(seeds) != 256 or any(len(s) != SEED_BYTES for s in seeds):
        raise ValueError("seed vector must contain 256 32-byte seeds")
    return b"".join(seeds)


def parse_seed_vector(buf: bytes) -> list[bytes]:
    expected = 256 * SEED_BYTES
    if len(buf) != expected:
        raise ValueError(f"expected {expected} bytes for next seed vector, got {len(buf)}")
    return [buf[i:i + SEED_BYTES] for i in range(0, expected, SEED_BYTES)]


def stage_aad(chain_id: bytes, stage: int) -> bytes:
    return b"REMNANT-TLP-PILOT/AAD/v1" + chain_id + stage.to_bytes(4, "big")


@dataclass
class ChainPackage:
    chain_id: bytes
    iterations: int
    initial_seed_vector: list[bytes]
    ciphertexts: list[bytes]
    stage_count: int
    future_messages: list[bytes]  # retained only by the generator for validation
    hidden_seed_vectors: list[list[bytes]]  # generator-side ground truth


def deterministic_next_seed_vector(seed_vector: list[bytes], next_stage: int) -> list[bytes]:
    """Intentionally unsafe option used to demonstrate precomputation leakage."""
    base = hashlib.sha256(b"PREDICTABLE-NEXT" + serialize_seed_vector(seed_vector)
                          + next_stage.to_bytes(4, "big")).digest()
    return [hashlib.sha256(base + i.to_bytes(4, "big")).digest() for i in range(256)]


def build_chain(stage_count: int, iterations: int, *, reuse_challenges: bool = False,
                predictable_next: bool = False) -> ChainPackage:
    if stage_count < 1:
        raise ValueError("stage_count must be >= 1")
    chain_id = secrets.token_bytes(16)

    seed_vectors: list[list[bytes]] = []
    if reuse_challenges:
        shared = [secrets.token_bytes(SEED_BYTES) for _ in range(256)]
        seed_vectors = [shared for _ in range(stage_count)]
    else:
        seed_vectors = [[secrets.token_bytes(SEED_BYTES) for _ in range(256)]
                        for _ in range(stage_count)]

    if predictable_next:
        seed_vectors = [seed_vectors[0]]
        for stage in range(1, stage_count):
            seed_vectors.append(deterministic_next_seed_vector(seed_vectors[-1], stage + 1))

    future_messages = [secrets.token_bytes(32) for _ in range(stage_count)]
    ciphertexts: list[bytes] = []

    # All stage records C_j are public.  Only Z_1's challenge seeds are public;
    # Z_(j+1)'s seed vector is encrypted inside C_j.
    for j in range(stage_count):
        key, _ = derive_stage_key(seed_vectors[j], iterations)
        payload = bytearray()
        payload += b"RTP1"
        payload += j.to_bytes(4, "big")
        payload += future_messages[j]
        if j + 1 < stage_count:
            payload += b"\x01"  # next stage exists
            payload += serialize_seed_vector(seed_vectors[j + 1])
        else:
            payload += b"\x00"  # terminal stage
        nonce = secrets.token_bytes(NONCE_BYTES)
        ciphertext = AESGCM(key).encrypt(nonce, bytes(payload), stage_aad(chain_id, j))
        ciphertexts.append(nonce + ciphertext)

    return ChainPackage(
        chain_id=chain_id,
        iterations=iterations,
        initial_seed_vector=seed_vectors[0],
        ciphertexts=ciphertexts,
        stage_count=stage_count,
        future_messages=future_messages,
        hidden_seed_vectors=seed_vectors,
    )


def solve_chain(package: ChainPackage) -> dict[str, Any]:
    current_seeds = package.initial_seed_vector
    recovered_messages: list[str] = []
    total_hash_work = 0
    stage_timings: list[float] = []

    for j, ciphertext in enumerate(package.ciphertexts):
        start = time.perf_counter()
        key, work = derive_stage_key(current_seeds, package.iterations)
        total_hash_work += work
        nonce, body = ciphertext[:NONCE_BYTES], ciphertext[NONCE_BYTES:]
        plaintext = AESGCM(key).decrypt(nonce, body, stage_aad(package.chain_id, j))
        elapsed = time.perf_counter() - start
        stage_timings.append(elapsed)

        if len(plaintext) < 4 + 4 + 32 + 1 or plaintext[:4] != b"RTP1":
            raise ValueError(f"malformed stage payload {j}")
        stage_no = int.from_bytes(plaintext[4:8], "big")
        if stage_no != j:
            raise ValueError(f"stage index mismatch: expected {j}, got {stage_no}")
        message = plaintext[8:40]
        has_next = plaintext[40]
        recovered_messages.append(message.hex())
        if has_next:
            current_seeds = parse_seed_vector(plaintext[41:])
        elif j != package.stage_count - 1:
            raise ValueError("chain terminated before final stage")
        elif len(plaintext) != 41:
            raise ValueError("unexpected bytes in terminal stage")

    expected = [m.hex() for m in package.future_messages]
    if recovered_messages != expected:
        raise AssertionError("recovered future messages do not match generator values")

    return {
        "stages_recovered": len(recovered_messages),
        "all_future_messages_match": True,
        "total_toy_hash_evaluations": total_hash_work,
        "theoretical_sequential_depth": package.stage_count * package.iterations,
        "theoretical_total_work_if_one_chain_per_key_bit": package.stage_count * 256 * package.iterations,
        "stage_wall_seconds": stage_timings,
        "total_wall_seconds": sum(stage_timings),
    }


def attack_with_all_seeds_public(package: ChainPackage) -> dict[str, Any]:
    """Control: if all seed vectors leak, all stages can be evaluated in parallel."""
    start = time.perf_counter()
    keys = [derive_stage_key(v, package.iterations)[0]
            for v in package.hidden_seed_vectors]
    elapsed = time.perf_counter() - start
    # A parallel attacker with enough workers has depth T, not stages*T.
    return {
        "stages": package.stage_count,
        "keys_recovered": len(keys),
        "parallel_depth_units": package.iterations,
        "total_work_units": package.stage_count * 256 * package.iterations,
        "single_process_wall_seconds": elapsed,
        "interpretation": "All independent challenges are available at once; enough parallel workers reduce depth to one stage delay.",
    }


def attack_reused_challenge(package: ChainPackage) -> dict[str, Any]:
    """Control: if every stage reuses the same seed vector, one key opens all."""
    keys = [derive_stage_key(v, package.iterations)[0]
            for v in package.hidden_seed_vectors]
    all_same = all(k == keys[0] for k in keys)
    return {
        "all_stage_keys_identical": all_same,
        "sequential_depth_units": package.iterations if all_same else None,
        "interpretation": "Challenge reuse collapses the whole chain to one delayed evaluation.",
    }


def tamper_test(package: ChainPackage) -> bool:
    mutated = bytearray(package.ciphertexts[0])
    mutated[-1] ^= 1
    nonce, body = bytes(mutated[:NONCE_BYTES]), bytes(mutated[NONCE_BYTES:])
    key, _ = derive_stage_key(package.initial_seed_vector, package.iterations)
    try:
        AESGCM(key).decrypt(nonce, body, stage_aad(package.chain_id, 0))
    except Exception:
        return True
    return False


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stages", type=int, default=5)
    parser.add_argument("--iterations", type=int, default=1000)
    parser.add_argument("--out", type=Path, default=Path("results.json"))
    args = parser.parse_args()

    normal = build_chain(args.stages, args.iterations)
    solved = solve_chain(normal)
    parallel = attack_with_all_seeds_public(normal)
    tamper_rejected = tamper_test(normal)

    reused = build_chain(args.stages, args.iterations, reuse_challenges=True)
    reused_attack = attack_reused_challenge(reused)

    predictable = build_chain(args.stages, args.iterations, predictable_next=True)
    predictable_attack = attack_with_all_seeds_public(predictable)

    results = {
        "experiment": "C-TLP-inspired lattice-chain protocol logic pilot",
        "scope": "Hash-chain stand-in for a one-bit TLP; not PaperCraft or a lattice TLP implementation.",
        "environment": {
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "stage_count": args.stages,
            "iterations_per_one_bit_challenge": args.iterations,
            "parallel_key_bits": 256,
            "cipher": "AES-256-GCM",
            "sequential_function_surrogate": "SHA-256 iteration",
        },
        "protected_chain": solved,
        "all_challenges_public_control": parallel,
        "reused_challenge_control": reused_attack,
        "predictable_next_challenge_control": predictable_attack,
        "authenticated_tampering_rejected": tamper_rejected,
        "limitations": [
            "SHA-256 iteration is only a toy sequential-function stand-in; it is not the lattice SIS-Seq candidate.",
            "No PaperCraft proof system, lattice TLP, reusable garbling, FHE, or lattice parameter set is implemented.",
            "The simulation models one 256-bit stage key as 256 independent one-bit delayed challenges evaluated in parallel.",
            "Wall-clock timings are local Python measurements and are not a cryptographic delay guarantee.",
            "The experiment tests the dependency structure, not multi-instance security or a formal reduction.",
            "This does not test the Speedster's identity concealment, route observability, or physical interception problem.",
        ],
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "protected_chain": solved,
        "all_challenges_public_control": parallel,
        "reused_challenge_control": reused_attack,
        "predictable_next_challenge_control": predictable_attack,
        "authenticated_tampering_rejected": tamper_rejected,
        "output": str(args.out),
    }, indent=2))


if __name__ == "__main__":
    main()
