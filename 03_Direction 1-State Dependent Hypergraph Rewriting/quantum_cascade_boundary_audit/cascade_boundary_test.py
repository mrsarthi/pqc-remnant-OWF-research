#!/usr/bin/env python3
"""Exhaustive dependency and basis-change diagnostics for the lattice map.

Target (bit-encoded):
    F_A(x) = -A G^{-1}(x) mod q, q=2^ell,
where A is uniform in Z_q^{n x k}, k=n*ell.

This is an exact finite-domain structural diagnostic, not a quantum
circuit simulator, not a circuit-depth lower bound, and not a proof of
asymptotic sequentiality.

The script tests whether short iterates have complete bit-dependency
matrices, and whether random invertible GF(2) changes of state coordinates
remove that property.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import numpy as np


def encode_x_to_bits(x: np.ndarray, ell: int) -> np.ndarray:
    shifts = np.arange(ell, dtype=np.int64)
    return np.stack([((x[:, i, None] >> shifts[None, :]) & 1)
                     for i in range(x.shape[1])], axis=1).reshape(x.shape[0], -1)


def bits_to_int(bits: np.ndarray) -> np.ndarray:
    k = bits.shape[1]
    powers = (1 << np.arange(k, dtype=np.int64))[None, :]
    return (bits.astype(np.int64) * powers).sum(axis=1).astype(np.int64)


def apply_gf2_matrix(values: np.ndarray, matrix: np.ndarray) -> np.ndarray:
    k = matrix.shape[0]
    bitmat = ((values[:, None] >> np.arange(k)[None, :]) & 1).astype(np.uint8)
    out = (bitmat @ matrix.T) & 1
    return bits_to_int(out)


def invert_gf2(matrix: np.ndarray) -> np.ndarray:
    k = matrix.shape[0]
    aug = np.concatenate([matrix.copy(), np.eye(k, dtype=np.uint8)], axis=1)
    row = 0
    for col in range(k):
        pivot = next((r for r in range(row, k) if aug[r, col]), None)
        if pivot is None:
            raise ValueError("matrix is singular")
        aug[[row, pivot]] = aug[[pivot, row]]
        for r in range(k):
            if r != row and aug[r, col]:
                aug[r] ^= aug[row]
        row += 1
    return aug[:, k:]


def random_invertible(k: int, rng: np.random.Generator) -> np.ndarray:
    matrix = np.eye(k, dtype=np.uint8)
    for _ in range(6 * k):
        a, b = rng.choice(k, 2, replace=False)
        if rng.random() < 0.2:
            matrix[[a, b]] = matrix[[b, a]]
        else:
            matrix[a] ^= matrix[b]
    return matrix


def make_all_states(n: int, ell: int) -> tuple[np.ndarray, np.ndarray]:
    q = 1 << ell
    k = n * ell
    indices = np.arange(1 << k, dtype=np.int64)
    states = np.stack([((indices >> (i * ell)) & (q - 1)) for i in range(n)], axis=1)
    return indices, states


def step(states: np.ndarray, A: np.ndarray, ell: int) -> np.ndarray:
    bits = encode_x_to_bits(states, ell)
    return (-bits @ A.T) % (1 << ell)


def dependency_matrix(output_bits: np.ndarray) -> np.ndarray:
    """D[j,i]=1 iff output bit i changes for some input differing only at j."""
    N, k = output_bits.shape
    indices = np.arange(N, dtype=np.int64)
    deps = np.zeros((k, k), dtype=bool)
    for input_bit in range(k):
        deps[input_bit, :] = np.any(
            output_bits != output_bits[indices ^ (1 << input_bit)], axis=0
        )
    return deps


def run_dependency_campaign(n: int, ell: int, instances: int, max_t: int,
                            seed_base: int) -> dict:
    q = 1 << ell
    k = n * ell
    if k > 16:
        raise ValueError("This exhaustive script is capped at k<=16")
    indices, initial_states = make_all_states(n, ell)
    rows = {t: [] for t in range(1, max_t + 1)}
    for instance in range(instances):
        seed = seed_base + instance
        rng = np.random.default_rng(seed)
        A = rng.integers(0, q, size=(n, k), dtype=np.int64)
        states = initial_states.copy()
        for t in range(1, max_t + 1):
            states = step(states, A, ell)
            output_bits = encode_x_to_bits(states, ell)
            D = dependency_matrix(output_bits)
            rows[t].append({
                "seed": seed,
                "density": float(D.mean()),
                "fully_dependent_outputs": int(D.all(axis=0).sum()),
                "all_outputs_depend_on_all_inputs": bool(D.all()),
            })
    summary = {}
    for t, samples in rows.items():
        summary[str(t)] = {
            "instances": len(samples),
            "mean_dependency_density": float(np.mean([s["density"] for s in samples])),
            "min_dependency_density": float(np.min([s["density"] for s in samples])),
            "max_dependency_density": float(np.max([s["density"] for s in samples])),
            "instances_with_full_dependency_matrix": int(sum(
                s["all_outputs_depend_on_all_inputs"] for s in samples)),
            "mean_outputs_fully_dependent": float(np.mean([
                s["fully_dependent_outputs"] for s in samples])),
        }
    return {
        "parameters": {"n": n, "ell": ell, "q": q, "k": k,
                       "instances": instances, "max_t": max_t,
                       "seed_base": seed_base},
        "summary": summary,
        "raw": {str(t): samples for t, samples in rows.items()},
    }


def run_linear_conjugacy_campaign(n: int, ell: int, instances: int,
                                  encodings_per_instance: int, T: int,
                                  seed_base: int) -> dict:
    q = 1 << ell
    k = n * ell
    if k > 12:
        raise ValueError("Linear-conjugacy exhaustive test is capped at k<=12")
    indices, initial_states = make_all_states(n, ell)
    rng = np.random.default_rng(seed_base)
    samples = []
    for instance in range(instances):
        A = rng.integers(0, q, size=(n, k), dtype=np.int64)
        # Build exact lookup for F_A^T on every state.
        states = initial_states.copy()
        for _ in range(T):
            states = step(states, A, ell)
        fT_bits = encode_x_to_bits(states, ell)
        fT_int = bits_to_int(fT_bits)
        for encoding in range(encodings_per_instance):
            P = random_invertible(k, rng)
            P_inv = invert_gf2(P)
            # Conjugated map: P o F_A^T o P^{-1}.
            transformed_inputs = apply_gf2_matrix(indices, P_inv)
            transformed_outputs = fT_int[transformed_inputs]
            # Convert to bits using the integer state-space encoding.
            transformed_bits = ((transformed_outputs[:, None] >>
                                 np.arange(k)[None, :]) & 1).astype(np.uint8)
            D = dependency_matrix(transformed_bits)
            samples.append({
                "instance": instance,
                "encoding": encoding,
                "density": float(D.mean()),
                "all_outputs_depend_on_all_inputs": bool(D.all()),
            })
    return {
        "parameters": {"n": n, "ell": ell, "q": q, "k": k,
                       "T": T, "instances": instances,
                       "encodings_per_instance": encodings_per_instance,
                       "seed_base": seed_base,
                       "encoding_family": "random invertible GL(k,2) matrices generated by elementary row operations"},
        "summary": {
            "total_encodings": len(samples),
            "mean_density": float(np.mean([s["density"] for s in samples])),
            "min_density": float(np.min([s["density"] for s in samples])),
            "max_density": float(np.max([s["density"] for s in samples])),
            "fully_dense_encodings": int(sum(s["all_outputs_depend_on_all_inputs"] for s in samples)),
        },
        "raw": samples,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("cascade_boundary_results.json"))
    args = parser.parse_args()
    result = {
        "title": "Fixed-cross-section cascade boundary audit",
        "classification": "exact exhaustive toy diagnostics plus a structural monotonicity lemma; not a quantum lower bound",
        "dependency_campaigns": [
            run_dependency_campaign(4, 3, 20, 4, 81200),  # k=12
            run_dependency_campaign(7, 2, 10, 4, 81300),  # k=14
            run_dependency_campaign(8, 2, 6, 4, 81400),   # k=16
        ],
        "linear_conjugacy_campaigns": [
            run_linear_conjugacy_campaign(4, 2, 4, 12, 4, 919),
            run_linear_conjugacy_campaign(5, 2, 3, 8, 4, 929),
        ],
        "lemma": {
            "statement": "In a d-dimensional cascade, every causal path is coordinatewise nondecreasing. If the same finite set P of distinct state-wire positions is used as both input and output interface for each round, and every output bit depends on every input bit, no such stationary interface exists.",
            "proof_sketch": [
                "A dependency from input port p to output port q requires a directed path, hence p <= q coordinatewise in the internal grid coordinates.",
                "Full dependency would require p <= q for every p,q in P.",
                "Since P is finite and contains distinct positions, choose distinct p,q. The reverse dependency also requires q <= p, forcing p=q, a contradiction."
            ],
            "scope": "Rules out a direct stationary-port embedding of a fully dependent transition into the published monotone cascade grid. It does not rule out changing state encodings, larger nonstationary representations, non-cascade quantum circuits, or other preprocessing attacks."
        },
        "limitations": [
            "All function tables are exhaustively enumerated only for the stated toy dimensions.",
            "Random matrix samples do not establish that full dependency holds asymptotically or for every matrix.",
            "Random GL(k,2) encodings are a sample, not an exhaustive search over all invertible encodings.",
            "The d-dimensional extension in arXiv:2612.27007 is stated as an exercise, not as a separately proved theorem in the paper.",
            "No optimized quantum circuit or fault-tolerant resource estimate was generated."
        ]
    }
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(args.out),
        "dependency_campaigns": [x["summary"] for x in result["dependency_campaigns"]],
        "linear_conjugacy": [x["summary"] for x in result["linear_conjugacy_campaigns"]],
    }, indent=2))

if __name__ == "__main__":
    main()
