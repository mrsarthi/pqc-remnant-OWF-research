#!/usr/bin/env python3
"""Exact toy audit of stationary-port embeddings into monotone cascades.

Target:
    F_A(x) = -A G^{-1}(x) mod q, q=2**ell,
    x in Z_q^n, k=n*ell, A uniform in Z_q^(n x k).

The script:
  1. exhaustively builds the state transition table for the stated toy sizes;
  2. computes the bit-dependency digraph for F_A^T;
  3. measures strongly connected components (SCCs);
  4. tests random linear and random efficient nonlinear reversible encodings
     E, evaluating E o F_A^T o E^{-1};
  5. writes the structural monotone-grid lemma and its limitations.

This is not a quantum circuit simulator, not an attack, and not a lower-bound
proof. It only tests a necessary structural condition for a direct cascade
embedding with a one-to-one fixed-size state interface.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import numpy as np


def state_table(n: int, ell: int, A: np.ndarray) -> np.ndarray:
    q = 1 << ell
    k = n * ell
    N = 1 << k
    idx = np.arange(N, dtype=np.int64)
    states = np.stack([((idx >> (i * ell)) & (q - 1)) for i in range(n)], axis=1)
    shifts = np.arange(ell, dtype=np.int64)
    bits = np.stack([((states[:, i, None] >> shifts[None, :]) & 1)
                     for i in range(n)], axis=1).reshape(N, k)
    out = (-bits @ A.T) % q
    out_bits = np.stack([((out[:, i, None] >> shifts[None, :]) & 1)
                         for i in range(n)], axis=1).reshape(N, k)
    powers = (1 << np.arange(k, dtype=np.int64))[None, :]
    return (out_bits * powers).sum(axis=1).astype(np.int64)


def compose_table(f: np.ndarray, T: int) -> np.ndarray:
    out = np.arange(len(f), dtype=np.int64)
    for _ in range(T):
        out = f[out]
    return out


def dependency_matrix(f_table: np.ndarray, k: int) -> np.ndarray:
    """D[j,i]=1 iff output bit i changes for some input differing at j."""
    N = len(f_table)
    out_bits = ((f_table[:, None] >> np.arange(k)[None, :]) & 1).astype(np.uint8)
    idx = np.arange(N, dtype=np.int64)
    D = np.zeros((k, k), dtype=bool)
    for j in range(k):
        D[j] = np.any(out_bits != out_bits[idx ^ (1 << j)], axis=0)
    return D


def scc_stats(D: np.ndarray) -> dict:
    k = D.shape[0]
    reach = D.copy()
    np.fill_diagonal(reach, True)
    for r in range(k):
        reach |= reach[:, r, None] & reach[r, None, :]
    mutual = reach & reach.T
    seen: set[int] = set()
    sizes = []
    for i in range(k):
        if i not in seen:
            comp = {j for j in range(k) if mutual[i, j]}
            seen |= comp
            sizes.append(len(comp))
    sizes.sort(reverse=True)
    reciprocal_pairs = int(np.triu(D & D.T, 1).sum())
    return {
        "dependency_density": float(D.mean()),
        "scc_sizes_desc": sizes,
        "largest_scc": sizes[0] if sizes else 0,
        "strongly_connected": bool(sizes and sizes[0] == k),
        "has_nontrivial_scc": bool(sizes and sizes[0] > 1),
        "complete_dependency_matrix": bool(D.all()),
        "reciprocal_directed_pairs": reciprocal_pairs,
        "edge_count": int(D.sum()),
    }


def random_invertible(k: int, rng: np.random.Generator) -> np.ndarray:
    M = np.eye(k, dtype=np.uint8)
    for _ in range(6 * k):
        a, b = rng.choice(k, 2, replace=False)
        if rng.random() < 0.2:
            M[[a, b]] = M[[b, a]]
        else:
            M[a] ^= M[b]
    return M


def inverse_gf2(M: np.ndarray) -> np.ndarray:
    k = M.shape[0]
    aug = np.concatenate([M.copy(), np.eye(k, dtype=np.uint8)], axis=1)
    row = 0
    for col in range(k):
        piv = next((r for r in range(row, k) if aug[r, col]), None)
        if piv is None:
            raise ValueError("singular matrix")
        aug[[row, piv]] = aug[[piv, row]]
        for r in range(k):
            if r != row and aug[r, col]:
                aug[r] ^= aug[row]
        row += 1
    return aug[:, k:]


def apply_linear(values: np.ndarray, M: np.ndarray) -> np.ndarray:
    k = M.shape[0]
    bits = ((values[:, None] >> np.arange(k)[None, :]) & 1).astype(np.uint8)
    y = (bits @ M.T) & 1
    return (y.astype(np.int64) * (1 << np.arange(k, dtype=np.int64))[None, :]).sum(axis=1)


def random_reversible_permutation(k: int, rng: np.random.Generator,
                                  gate_count: int = 100) -> np.ndarray:
    """Efficient nonlinear reversible E built from NOT/CNOT/Toffoli/Fredkin."""
    N = 1 << k
    x = np.arange(N, dtype=np.int64)
    for _ in range(gate_count):
        kind = rng.choice(["NOT", "CNOT", "TOFFOLI", "FREDKIN"],
                          p=[0.10, 0.30, 0.45, 0.15])
        if kind == "NOT":
            t = int(rng.integers(k))
            x ^= (1 << t)
        elif kind == "CNOT":
            c, t = rng.choice(k, 2, replace=False)
            mask = ((x >> c) & 1).astype(bool)
            x[mask] ^= (1 << t)
        elif kind == "TOFFOLI":
            c1, c2, t = rng.choice(k, 3, replace=False)
            mask = ((((x >> c1) & 1) & ((x >> c2) & 1))).astype(bool)
            x[mask] ^= (1 << t)
        else:
            c, a, b = rng.choice(k, 3, replace=False)
            mask = (((x >> c) & 1).astype(bool) &
                    ((((x >> a) ^ (x >> b)) & 1).astype(bool)))
            x[mask] ^= (1 << a) | (1 << b)
    if len(np.unique(x)) != N:
        raise AssertionError("constructed encoding is not a permutation")
    return x


def run_dependency_campaign(n: int, ell: int, instances: int, max_T: int,
                            seed_base: int) -> dict:
    q = 1 << ell
    k = n * ell
    if k > 16:
        raise ValueError("exhaustive test is capped at k<=16")
    rng_rows = {t: [] for t in range(1, max_T + 1)}
    for inst in range(instances):
        seed = seed_base + inst
        rng = np.random.default_rng(seed)
        A = rng.integers(0, q, size=(n, k), dtype=np.int64)
        f = state_table(n, ell, A)
        for T in range(1, max_T + 1):
            D = dependency_matrix(compose_table(f, T), k)
            stats = scc_stats(D)
            stats["seed"] = seed
            rng_rows[T].append(stats)
    summary = {}
    for T, rows in rng_rows.items():
        summary[str(T)] = {
            "instances": len(rows),
            "mean_dependency_density": float(np.mean([r["dependency_density"] for r in rows])),
            "min_dependency_density": float(np.min([r["dependency_density"] for r in rows])),
            "max_dependency_density": float(np.max([r["dependency_density"] for r in rows])),
            "instances_strongly_connected": int(sum(r["strongly_connected"] for r in rows)),
            "instances_with_nontrivial_scc": int(sum(r["has_nontrivial_scc"] for r in rows)),
            "instances_with_complete_dependency": int(sum(r["complete_dependency_matrix"] for r in rows)),
            "mean_largest_scc": float(np.mean([r["largest_scc"] for r in rows])),
            "min_largest_scc": int(min(r["largest_scc"] for r in rows)),
            "mean_reciprocal_pairs": float(np.mean([r["reciprocal_directed_pairs"] for r in rows])),
        }
    return {"parameters": {"n": n, "ell": ell, "q": q, "k": k,
                            "instances": instances, "max_T": max_T,
                            "seed_base": seed_base,
                            "A_distribution": "uniform independent entries in Z_q"},
            "summary": summary, "raw": {str(t): v for t, v in rng_rows.items()}}


def run_linear_encoding_campaign(n: int, ell: int, instances: int,
                                  encodings: int, T: int, seed_base: int) -> dict:
    q = 1 << ell
    k = n * ell
    if k > 12:
        raise ValueError("linear encoding exhaustive test capped at k<=12")
    rng = np.random.default_rng(seed_base)
    all_stats = []
    for inst in range(instances):
        A = rng.integers(0, q, size=(n, k), dtype=np.int64)
        f = state_table(n, ell, A)
        fT = compose_table(f, T)
        idx = np.arange(1 << k, dtype=np.int64)
        for enc in range(encodings):
            P = random_invertible(k, rng)
            Pinv = inverse_gf2(P)
            # E o F^T o E^{-1}, with E=P over GF(2).
            pre = apply_linear(idx, Pinv)
            post = apply_linear(fT[pre], P)
            stats = scc_stats(dependency_matrix(post, k))
            stats.update({"instance": inst, "encoding": enc})
            all_stats.append(stats)
    return {"parameters": {"n": n, "ell": ell, "q": q, "k": k,
                            "T": T, "instances": instances,
                            "encodings_per_instance": encodings,
                            "seed_base": seed_base,
                            "encoding_family": "random invertible GF(2) state relabelings"},
            "summary": {
                "total_encodings": len(all_stats),
                "mean_density": float(np.mean([r["dependency_density"] for r in all_stats])),
                "min_density": float(min(r["dependency_density"] for r in all_stats)),
                "max_density": float(max(r["dependency_density"] for r in all_stats)),
                "strongly_connected_encodings": int(sum(r["strongly_connected"] for r in all_stats)),
                "complete_dependency_encodings": int(sum(r["complete_dependency_matrix"] for r in all_stats)),
                "minimum_largest_scc": int(min(r["largest_scc"] for r in all_stats)),
            }, "raw": all_stats}


def run_nonlinear_encoding_campaign(n: int, ell: int, instances: int,
                                    encodings: int, gate_count: int,
                                    seed_base: int) -> dict:
    q = 1 << ell
    k = n * ell
    if k > 8:
        raise ValueError("nonlinear permutation test capped at k<=8")
    rng_master = np.random.default_rng(seed_base)
    rows = []
    for inst in range(instances):
        A = rng_master.integers(0, q, size=(n, k), dtype=np.int64)
        f = state_table(n, ell, A)
        for T in (1, 2, 3):
            fT = compose_table(f, T)
            identity_stats = scc_stats(dependency_matrix(fT, k))
            rows.append({"instance": inst, "T": T, "encoding": "identity",
                         **identity_stats})
            for e in range(encodings):
                rng = np.random.default_rng(seed_base + 100000 * inst + 1000 * T + e)
                E = random_reversible_permutation(k, rng, gate_count)
                Einv = np.empty_like(E)
                Einv[E] = np.arange(1 << k, dtype=np.int64)
                encoded = E[fT[Einv]]  # E o F^T o E^{-1}
                stats = scc_stats(dependency_matrix(encoded, k))
                rows.append({"instance": inst, "T": T, "encoding": e,
                             "encoding_gates": gate_count,
                             "encoding_family": "random NOT/CNOT/Toffoli/Fredkin circuit",
                             **stats})
    grouped = {}
    for T in (1, 2, 3):
        vals = [r for r in rows if r["T"] == T]
        grouped[str(T)] = {
            "samples_including_identity": len(vals),
            "mean_density": float(np.mean([r["dependency_density"] for r in vals])),
            "min_density": float(min(r["dependency_density"] for r in vals)),
            "max_density": float(max(r["dependency_density"] for r in vals)),
            "strongly_connected": int(sum(r["strongly_connected"] for r in vals)),
            "complete_dependency_matrices": int(sum(r["complete_dependency_matrix"] for r in vals)),
            "minimum_largest_scc": int(min(r["largest_scc"] for r in vals)),
        }
    return {"parameters": {"n": n, "ell": ell, "q": q, "k": k,
                            "instances": instances, "nonlinear_encodings_per_instance_T": encodings,
                            "encoding_gate_count": gate_count, "seed_base": seed_base,
                            "encoding_family": "random reversible NOT/CNOT/Toffoli/Fredkin circuits"},
            "summary": grouped, "raw": rows}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("fixed_grid_cascade_boundary_results.json"))
    args = parser.parse_args()
    result = {
        "title": "Fixed-grid cascade boundary audit",
        "classification": "exact toy dependency diagnostics plus a monotone-port impossibility lemma; not a quantum lower bound",
        "dependency_campaigns": [
            run_dependency_campaign(4, 2, 20, 4, 2600),
            run_dependency_campaign(4, 3, 20, 4, 81200),
            run_dependency_campaign(7, 2, 10, 4, 81300),
            run_dependency_campaign(8, 2, 6, 4, 81400),
        ],
        "linear_encoding_campaigns": [
            run_linear_encoding_campaign(4, 2, 4, 12, 4, 919),
            run_linear_encoding_campaign(5, 2, 3, 8, 4, 929),
        ],
        "nonlinear_encoding_campaign": run_nonlinear_encoding_campaign(4, 2, 4, 20, 100, 8500),
        "lemma": {
            "stationary_interface": "For input/output state ports at the same distinct grid positions P, each dependency edge i->j forces p_i<=p_j coordinatewise. Any directed cycle involving two or more distinct bits forces their positions equal. Therefore a direct stationary one-to-one port embedding requires an acyclic dependency digraph.",
            "moving_interface_warning": "Strong connectivity of the one-step dependency digraph alone does NOT imply that every output port after one step dominates every input port; paths in that digraph concatenate across transitions, not within a single transition.",
            "block_movement": "For a block of L transitions, if the exact dependency matrix of F_A^L is complete (every output bit depends on every input bit), then every output port q in P_(t+L) must dominate every input port p in P_t. Let M_t be the coordinatewise maximum of P_t. Every q>=M_t; since the output ports are distinct and k>1, the coordinatewise maximum must strictly increase in at least one cross-section coordinate over that L-step block.",
            "iteration_budget": "If complete dependency holds for the same fixed block length L on each successive block, then after T transitions the sum of cross-section coordinate extents grows by Omega(T/L). For the 2D proposition this means the grid height is Omega(T/L), so the theorem's O(n log c) bound does not produce o(T) when L is constant. The dD analogue in arXiv:2612.27007 is stated as an exercise; the corresponding product-dimension consequence is conditional on that extension.",
            "scope": "The stationary-port result uses any nontrivial dependency cycle. The moving-interface result requires complete dependency of the L-step composed map, not merely strong connectivity of the one-step dependency graph. Neither result rules out redundant encodings with more than k physical bits, non-cascade circuits, or general quantum preprocessing."
        },
        "limitations": [
            "Dependency graphs are exact for the tested finite toy domains only.",
            "Random matrix samples do not establish asymptotic probability bounds.",
            "Linear and nonlinear reversible encodings are samples, not exhaustive searches over all efficiently computable bijections.",
            "The nonlinear encodings are random 100-gate circuits and are not optimized to minimize dependency.",
            "No quantum lower bound or full quantum circuit synthesis is claimed.",
            "The d-dimensional result in arXiv:2612.27007 is presented as an exercise, not as a proved theorem in the paper."
        ]
    }
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(args.out),
        "dependency": [x["summary"] for x in result["dependency_campaigns"]],
        "linear_encodings": [x["summary"] for x in result["linear_encoding_campaigns"]],
        "nonlinear_encodings": result["nonlinear_encoding_campaign"]["summary"],
    }, indent=2))

if __name__ == "__main__":
    main()
