#!/usr/bin/env python3
"""Executable protocol-logic pilot for nested future disclosure.

This uses SHA-256 iteration as a deliberately weak toy sequential map and
AES-GCM only to test authenticated nesting. It is NOT PaperCraft, NOT a VDF,
NOT a lattice time-lock puzzle, and makes NO cryptographic security claim.

It compares:
  1. Correct gating: only stage-0 input is public; every later VDF input is
     inside the preceding stage's authenticated ciphertext.
  2. Input leakage: all stage inputs are public, even though route payloads
     remain nested/encrypted. An attacker can precompute every stage in
     parallel before opening the chain.
  3. Input reuse: every stage reuses the same VDF input. One evaluation yields
     all stage keys (with public stage-domain labels).
"""
from __future__ import annotations
import base64
import hashlib
import json
import random
import time
from pathlib import Path
from typing import Any
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

SEED = 20261222
T = 4_000                 # toy iterations per stage; NOT a security parameter
REMNANTS = 5
STAGES = REMNANTS + 1     # include original Speedster future
KEY_BYTES = 32
NONCE_BYTES = 12


def b64(x: bytes) -> str:
    return base64.b64encode(x).decode("ascii")


def unb64(x: str) -> bytes:
    return base64.b64decode(x.encode("ascii"))


def iterated_sha256(x: bytes, t: int) -> bytes:
    y = x
    for _ in range(t):
        y = hashlib.sha256(y).digest()
    return y


def derive_aead_key(vdf_output: bytes, stage: int) -> bytes:
    # Stage-domain separation; same VDF output at different stages gives
    # different AEAD keys, but the VDF computation itself is still reusable.
    return hashlib.sha256(b"REMNANT-TLP-TOY-KDF-v1" + stage.to_bytes(4, "big") + vdf_output).digest()


def aad_for(stage: int) -> bytes:
    return b"REMNANT-TLP-TOY-STAGE" + stage.to_bytes(4, "big")


def encode_obj(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()


def build_chain(rng: random.Random, reuse_input: bool = False) -> tuple[dict, list[bytes], list[bytes]]:
    """Build from last stage backwards; only the root bundle is public."""
    xs = [rng.randbytes(32) for _ in range(STAGES)]
    if reuse_input:
        xs = [xs[0]] * STAGES
    route_seeds = [rng.randbytes(32) for _ in range(STAGES)]
    nonces = [rng.randbytes(NONCE_BYTES) for _ in range(STAGES)]
    ys = [iterated_sha256(x, T) for x in xs]
    keys = [derive_aead_key(ys[i], i) for i in range(STAGES)]

    next_blob = None
    for i in reversed(range(STAGES)):
        payload = {"future_seed": b64(route_seeds[i]), "next_stage": next_blob}
        ct = AESGCM(keys[i]).encrypt(nonces[i], encode_obj(payload), aad_for(i))
        next_blob = {
            "stage": i,
            "vdf_input": b64(xs[i]),
            "nonce": b64(nonces[i]),
            "ciphertext": b64(ct),
        }
    assert next_blob is not None
    return next_blob, xs, route_seeds


def decrypt_chain(root: dict, precomputed_outputs: dict[int, bytes] | None = None) -> dict:
    current = root
    recovered_seeds = []
    used_hash_iterations = 0
    stages_opened = 0
    while current is not None:
        i = int(current["stage"])
        x = unb64(current["vdf_input"])
        if precomputed_outputs is not None and i in precomputed_outputs:
            y = precomputed_outputs[i]
        else:
            y = iterated_sha256(x, T)
            used_hash_iterations += T
        key = derive_aead_key(y, i)
        plaintext = AESGCM(key).decrypt(
            unb64(current["nonce"]), unb64(current["ciphertext"]), aad_for(i)
        )
        payload = json.loads(plaintext)
        recovered_seeds.append(unb64(payload["future_seed"]))
        current = payload["next_stage"]
        stages_opened += 1
    return {
        "stages_opened": stages_opened,
        "recovered_future_seeds": recovered_seeds,
        "hash_iterations_during_chain_decryption": used_hash_iterations,
    }


def run_experiment() -> dict:
    rng = random.Random(SEED)
    root, xs, expected_seeds = build_chain(rng, reuse_input=False)
    t0 = time.perf_counter()
    hidden_result = decrypt_chain(root)
    hidden_seconds = time.perf_counter() - t0
    assert hidden_result["recovered_future_seeds"] == expected_seeds
    assert hidden_result["hash_iterations_during_chain_decryption"] == STAGES * T

    # Leak only the later VDF inputs (not the future seeds or AEAD plaintexts).
    # An attacker can precompute all stage VDF outputs before the chain opens.
    t0 = time.perf_counter()
    leaked_precompute = {i: iterated_sha256(xs[i], T) for i in range(STAGES)}
    leaked_precompute_seconds = time.perf_counter() - t0
    t0 = time.perf_counter()
    leaked_result = decrypt_chain(root, precomputed_outputs=leaked_precompute)
    leaked_decrypt_seconds = time.perf_counter() - t0
    assert leaked_result["recovered_future_seeds"] == expected_seeds
    assert leaked_result["hash_iterations_during_chain_decryption"] == 0

    # Reuse the exact same sequential input across all stages. Even with
    # stage-specific KDF labels, one iterated evaluation feeds all stage keys.
    reuse_root, reuse_xs, reuse_seeds = build_chain(random.Random(SEED + 1), reuse_input=True)
    unique_y = iterated_sha256(reuse_xs[0], T)
    reuse_precomputed = {i: unique_y for i in range(STAGES)}
    reuse_result = decrypt_chain(reuse_root, precomputed_outputs=reuse_precomputed)
    assert reuse_result["recovered_future_seeds"] == reuse_seeds
    assert reuse_result["hash_iterations_during_chain_decryption"] == 0

    # Integrity control: changing one ciphertext bit must fail authentication.
    tampered = json.loads(json.dumps(root))
    ct = bytearray(unb64(tampered["ciphertext"]))
    ct[0] ^= 1
    tampered["ciphertext"] = b64(bytes(ct))
    tamper_rejected = False
    try:
        decrypt_chain(tampered)
    except Exception:
        tamper_rejected = True
    assert tamper_rejected

    return {
        "title": "Nested Future Disclosure — AEAD Protocol Logic Pilot",
        "classification": "toy SHA-256 iteration + AES-GCM; not a VDF or lattice TLP",
        "parameters": {
            "remnants": REMNANTS,
            "stages_including_original": STAGES,
            "toy_iterations_per_stage": T,
            "toy_hash": "SHA-256 iterated T times",
            "envelope": "AES-256-GCM",
            "seed": SEED,
        },
        "correct_full_instance_hiding": {
            "stage_inputs_public_at_start": 1,
            "expected_sequential_hash_iterations": STAGES * T,
            "measured_hash_iterations_during_chain_decryption": hidden_result["hash_iterations_during_chain_decryption"],
            "measured_cpu_seconds": hidden_seconds,
            "all_future_seeds_recovered_in_order": hidden_result["recovered_future_seeds"] == expected_seeds,
            "interpretation": "Only stage 0 input is visible. Each later VDF input is inside the previous stage's AEAD ciphertext, so this program cannot start its iteration until the previous stage is opened."
        },
        "attack_full_inputs_leaked": {
            "stage_inputs_public_at_start": STAGES,
            "precomputation_hash_iterations_total": STAGES * T,
            "ideal_parallel_depth_with_one_worker_per_stage": T,
            "measured_precompute_cpu_seconds": leaked_precompute_seconds,
            "measured_decryption_seconds_after_precomputation": leaked_decrypt_seconds,
            "hash_iterations_during_chain_decryption": leaked_result["hash_iterations_during_chain_decryption"],
            "all_future_seeds_recovered": leaked_result["recovered_future_seeds"] == expected_seeds,
            "interpretation": "Leaking the later sequential inputs lets an attacker precompute every stage in parallel; the nested ciphertexts then open without further sequential work."
        },
        "attack_reused_input": {
            "unique_sequential_inputs": len(set(reuse_xs)),
            "sequential_hash_iterations_total": T,
            "all_future_seeds_recovered": reuse_result["recovered_future_seeds"] == reuse_seeds,
            "interpretation": "Reusing the same VDF input means one result can derive every stage key (stage IDs are public KDF salts, not protection against reuse)."
        },
        "tampering": {"modified_outer_ciphertext_rejected": tamper_rejected},
        "conclusions": [
            "The entire next TLP instance/input must be hidden, not merely the route seed or masked payload.",
            "Every stage needs a fresh unpredictable sequential-function input; stage-specific labels do not prevent reuse of the same VDF output.",
            "If those conditions hold, the toy wrapper enforces serial disclosure; actual security depends on a real TLP/VDF and a compositional proof.",
            "This toy does not establish PaperCraft compatibility, lattice security, parallel sequentiality, or quantum resistance."
        ]
    }


def main() -> None:
    result = run_experiment()
    out = Path(__file__).with_name("nested_future_chain_aead_pilot_results.json")
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "params": result["parameters"],
        "correct_chain_hash_iterations": result["correct_full_instance_hiding"]["measured_hash_iterations_during_chain_decryption"],
        "leaked_precompute_depth": result["attack_full_inputs_leaked"]["ideal_parallel_depth_with_one_worker_per_stage"],
        "reuse_hash_iterations": result["attack_reused_input"]["sequential_hash_iterations_total"],
        "tamper_rejected": result["tampering"]["modified_outer_ciphertext_rejected"]
    }, indent=2))

if __name__ == "__main__":
    main()
