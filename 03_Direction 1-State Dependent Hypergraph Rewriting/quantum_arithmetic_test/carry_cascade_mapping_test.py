#!/usr/bin/env python3
"""Verify the ripple-adder carry chain as a 1D MultiC1 cascade.

This script checks the exact Boolean recurrence used in the reversible
ripple-carry adder and emits the parameter mapping to Theorem 1.2.1 of
Bene Watts, Chen, Helton (arXiv:2612.27007).

It does NOT implement their CS-decomposition parallelization circuit. The
log-depth statement is a theorem applicability result after matching the
carry-chain topology, not a measured circuit depth from this script.
"""
from __future__ import annotations
import json, random
from pathlib import Path


def carries_from_cascade(a: int, b: int, ell: int) -> list[int]:
    mask = (1 << ell) - 1
    p = [((a >> i) & 1) ^ ((b >> i) & 1) for i in range(ell)]
    g = [((a >> i) & 1) & ((b >> i) & 1) for i in range(ell)]

    # The first carry c_1 is g_0. Later targets are preloaded with g_i,
    # then updated by one Toffoli: c_{i+1} ^= p_i * c_i.
    c = [0] * ell
    c[1] = g[0]
    cascade_gates = []
    for i in range(1, ell - 1):
        c[i + 1] = g[i] ^ (p[i] & c[i])
        cascade_gates.append({
            "stage": i - 1,
            "controls": [f"c[{i}] (previous target)", f"p[{i}] (fresh side input)"],
            "target": f"c[{i+1}]",
            "gate": "Toffoli / 2-MultiC1-X",
        })

    # Independent textbook carry recurrence for cross-check.
    ref = [0] * ell
    for i in range(ell - 1):
        ref[i + 1] = g[i] ^ (p[i] & ref[i])
    if c != ref:
        raise AssertionError((a, b, ell, c, ref))

    # Verify sum bits from p and carry equal modular addition.
    s = [p[i] ^ c[i] for i in range(ell)]
    got = sum(bit << i for i, bit in enumerate(s))
    expected = (a + b) & mask
    if got != expected:
        raise AssertionError((a, b, ell, got, expected))

    m = max(0, ell - 2)
    return {
        "ell": ell,
        "a": a,
        "b": b,
        "propagate_bits": p,
        "generate_bits": g,
        "carry_bits_c1_to_c_ell_minus_1": c[1:],
        "sum": got,
        "expected_mod_2ell": expected,
        "cascade_gate_count": m,
        "cascade_gates": cascade_gates,
    }


def run(seed: int = 20261224, max_ell: int = 32, exhaustive_limit: int = 8,
        random_pairs: int = 1000) -> dict:
    rows=[]
    for ell in range(2, max_ell + 1):
        checked=0
        if ell <= exhaustive_limit:
            pairs=((a,b) for a in range(1 << ell) for b in range(1 << ell))
            mode="exhaustive"
        else:
            rr=random.Random(seed + ell)
            pairs=((rr.randrange(1 << ell), rr.randrange(1 << ell))
                   for _ in range(random_pairs))
            mode="random"
        example=None
        for a,b in pairs:
            r=carries_from_cascade(a,b,ell)
            if example is None: example=r
            checked += 1
        m=max(0,ell-2)
        rows.append({
            "ell": ell,
            "pairs_checked": checked,
            "verification": mode,
            "cascade_gate_count_m": m,
            "theorem_tau_j": 1 if m else 0,
            "theorem_tau_max": 1 if m else 0,
            "total_cascade_wires_2m_plus_1": 2*m+1 if m else 0,
            "example": example,
        })
    return {
        "title": "Ripple carry chain -> 1D multicontrolled cascade mapping",
        "classification": "exact recurrence mapping plus basis-level verification; theorem application is structural, not a generated parallelized circuit",
        "source_theorem": {
            "paper": "Bene Watts, Chen, Helton, Parallelizing cascades of multicontrolled single qubit unitaries; implications for 2D cascades (2026)",
            "url": "https://arxiv.org/abs/2612.27007",
            "theorem": "Theorem 1.2.1, item 1",
            "parameter_mapping": "m=ell-2 gates; every gate is 2-MultiC1 so tau_j=1; tau_max=1; m_{>1}=0; total wires n=2m+1",
            "consequence": "Exact QNC depth O(log(tau_max+1)+log m)=O(log ell), using at most m-1=ell-3 ancillas for ell>=4.",
            "important_scope": "Applies to the carry-propagation chain inside each modular addition, not automatically to the full dot-product oracle or to F_A^T across T iterations."
        },
        "carry_recurrence": "c_1=g_0; for i=1,...,ell-2: c_{i+1}=g_i XOR (p_i AND c_i).",
        "gate_form": "Preload each target c_{i+1} with g_i using parallel CNOTs; then Toffoli(p_i,c_i -> c_{i+1}). The output c_{i+1} becomes a control of the next Toffoli.",
        "rows": rows,
        "limitations": [
            "The script does not implement the paper's cosine-sine-decomposition parallelization circuit.",
            "The theorem applies to the carry chain because it is a 1D cascade; it does not prove that the full F_A iteration chain is a cascade.",
            "For ell=2 or 3 the carry chain is trivial or too short for the asymptotic theorem to matter.",
            "Basis-level checks validate the Boolean recurrence, not a fault-tolerant gate compilation or an asymptotic lower bound."
        ]
    }

if __name__ == "__main__":
    result=run()
    out=Path(__file__).with_name("carry_cascade_mapping_results.json")
    out.write_text(json.dumps(result, indent=2))
    summary=[{k:r[k] for k in ("ell","pairs_checked","verification","cascade_gate_count_m","total_cascade_wires_2m_plus_1")} for r in result["rows"]]
    print(json.dumps({"theorem_mapping":result["source_theorem"],"summary":summary},indent=2))
