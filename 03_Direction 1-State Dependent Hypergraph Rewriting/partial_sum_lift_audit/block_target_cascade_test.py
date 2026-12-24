#!/usr/bin/env python3
"""Verify a four-qubit-target block-cascade representation of binary addition.

For each bit i, the target block is (s_i, t_i, u_i, v_i), where s_i,t_i
are preserved input bits and u_i,v_i are fresh sum/carry output bits.
The block is controlled by the previous carry c_i and performs

    u_i ^= (s_i XOR t_i XOR c_i)
    v_i ^= (s_i*t_i XOR ((s_i XOR t_i)*c_i)).

For fixed c_i this is a reversible permutation on the four-qubit target
block. The previous block's v_i becomes the next block's one-bit control.
Thus bits 1..ell-1 form a control cascade with k=4 target qubits per
stage. This verifies the representation, not the efficiency of its
parallelization theorem.
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
from typing import Dict, Tuple


def block_gate(s: int, t: int, u: int, v: int, control: int) -> Tuple[int, int, int, int]:
    """Apply one controlled 4-qubit target-block gate; it is self-inverse."""
    p = s ^ t
    g = s & t
    return s, t, u ^ p ^ control, v ^ g ^ (p & control)


def check_block_permutations() -> Dict[str, int]:
    checked = 0
    collisions = 0
    inverse_failures = 0
    for control in (0, 1):
        outputs = set()
        for s in (0, 1):
            for t in (0, 1):
                for u in (0, 1):
                    for v in (0, 1):
                        checked += 1
                        out = block_gate(s, t, u, v, control)
                        if out in outputs:
                            collisions += 1
                        outputs.add(out)
                        if block_gate(*out, control) != (s, t, u, v):
                            inverse_failures += 1
        if len(outputs) != 16:
            collisions += 1
    return {
        "block_basis_cases_checked": checked,
        "block_permutation_collisions": collisions,
        "block_inverse_failures": inverse_failures,
    }


def clean_block_cascade_add(x: int, y: int, ell: int) -> Tuple[int, bool]:
    """Compute x+y mod 2**ell, copy output, then uncompute the block cascade."""
    u = [0] * ell
    v = [0] * ell
    xb = [(x >> i) & 1 for i in range(ell)]
    yb = [(y >> i) & 1 for i in range(ell)]

    # Base block uses c_0=0; its carry v[0] starts the cascade.
    xb[0], yb[0], u[0], v[0] = block_gate(xb[0], yb[0], u[0], v[0], 0)
    for i in range(1, ell):
        c_i = v[i - 1]
        xb[i], yb[i], u[i], v[i] = block_gate(xb[i], yb[i], u[i], v[i], c_i)

    out = sum(bit << i for i, bit in enumerate(u))

    # Reverse the controlled blocks in reverse order, then the base block.
    for i in range(ell - 1, 0, -1):
        c_i = v[i - 1]
        xb[i], yb[i], u[i], v[i] = block_gate(xb[i], yb[i], u[i], v[i], c_i)
    xb[0], yb[0], u[0], v[0] = block_gate(xb[0], yb[0], u[0], v[0], 0)

    clean = all(bit == 0 for bit in u + v)
    inputs_preserved = xb == [(x >> i) & 1 for i in range(ell)] and yb == [
        (y >> i) & 1 for i in range(ell)
    ]
    return out, clean and inputs_preserved


def run_width(ell: int, exhaustive: bool, random_cases: int, rng: random.Random) -> Dict[str, int | bool]:
    q = 1 << ell
    failures = 0
    cases = 0
    if exhaustive:
        inputs = ((x, y) for x in range(q) for y in range(q))
    else:
        inputs = ((rng.randrange(q), rng.randrange(q)) for _ in range(random_cases))
    for x, y in inputs:
        cases += 1
        got, clean = clean_block_cascade_add(x, y, ell)
        if got != ((x + y) % q) or not clean:
            failures += 1
    return {
        "ell": ell,
        "exhaustive": exhaustive,
        "cases_checked": cases,
        "failures": failures,
        "target_block_qubits": 4,
        "controlled_stages": max(0, ell - 1),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--exhaustive-max-ell", type=int, default=8)
    ap.add_argument("--random-widths", default="9,16,32,64")
    ap.add_argument("--random-cases", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=20261224)
    ap.add_argument("--out", default="block_target_cascade_results.json")
    args = ap.parse_args()
    if args.exhaustive_max_ell < 1:
        raise SystemExit("--exhaustive-max-ell must be >= 1")
    widths = list(range(1, args.exhaustive_max_ell + 1))
    if args.random_widths.strip():
        widths.extend(int(v.strip()) for v in args.random_widths.split(",") if v.strip())
    if any(w < 1 for w in widths):
        raise SystemExit("all widths must be >= 1")

    rng = random.Random(args.seed)
    block_stats = check_block_permutations()
    results = [
        run_width(w, w <= args.exhaustive_max_ell, args.random_cases, rng)
        for w in widths
    ]
    payload = {
        "test": "four_qubit_target_block_cascade_adder",
        "seed": args.seed,
        **block_stats,
        "total_addition_cases_checked": sum(int(r["cases_checked"]) for r in results),
        "total_addition_failures": sum(int(r["failures"]) for r in results),
        "interpretation": (
            "Finite basis-state verification of a clean reversible controlled four-qubit "
            "block cascade for addition. This does not synthesize or benchmark the 2025 "
            "quantum-precomputation circuit."
        ),
        "cascade_shape": {
            "stage_target_block": "(s_i,t_i,u_i,v_i), 4 qubits",
            "single_control": "previous carry v_(i-1)",
            "block_action": "u_i ^= s_i XOR t_i XOR c_i; v_i ^= s_i*t_i XOR ((s_i XOR t_i)*c_i)",
            "target_block_is_unitary": True,
            "stages": "i=1,...,ell-1; base block i=0 has c_0=0",
        },
        "results": results,
    }
    out = Path(args.out)
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: payload[k] for k in (
        "block_basis_cases_checked", "block_permutation_collisions", "block_inverse_failures",
        "total_addition_cases_checked", "total_addition_failures", "cascade_shape"
    )}, indent=2))
    print(f"Wrote {out.resolve()}")


if __name__ == "__main__":
    main()
