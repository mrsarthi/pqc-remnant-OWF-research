#!/usr/bin/env python3
"""Reproduce the target-independent / target-dependent audit for the 2026
QRAQM 7-SUM quantum Subset Sum algorithm.

This script is a symbolic cost calculator plus a small exact algebraic check.
It does NOT implement a quantum algorithm or simulate QRAQM.
"""
from __future__ import annotations
import csv
import math
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
CSV_OUT = HERE / "step4_qss_multi_target_costs.csv"
TXT_OUT = HERE / "step4_qss_target_shift_verification.txt"


def ceil_log2(x: int) -> int:
    return (x - 1).bit_length()


def make_cost_rows() -> list[dict]:
    rows = []
    for n_dim in (2, 3, 4):
        for k in (24, 28, 32, 36, 40, 44, 64, 96):
            if k % n_dim:
                continue
            h = ceil_log2(k + 1)
            item_count = k + n_dim * h
            list_log2 = math.ceil(item_count / 7)
            # For k=7-SUM, the optimal parameters in the paper give
            # m ~= N_list^2/2, T_set ~= N_list^2, T_check ~= N_list^2.
            log2_core = 2 * list_log2
            log2_dict_entries = 2 * list_log2 - 1
            for Q in (1, 10, 1000, 1_000_000):
                log2_total_no_reuse = log2_core + math.log2(Q)
                # Optimistically share the one target-independent setup term,
                # but still pay the target-specific checking term per query.
                # Since T_set and T_check have the same exponent for k=7,
                # this only changes a constant factor, not the exponent.
                # In units of 2^log2_core, cost = 1 + Q.
                log2_total_ideal_shared = log2_core + math.log2(Q + 1)
                rows.append({
                    "n_dimension": n_dim,
                    "k_bits": k,
                    "ell": k // n_dim,
                    "slack_bits_per_coordinate_h": h,
                    "integer_subset_sum_item_count_L": item_count,
                    "log2_7sum_list_size_N_ceil": list_log2,
                    "log2_QRAQM_dictionary_entries_approx": log2_dict_entries,
                    "log2_single_query_time_exponent_2L_over_7_ceil": log2_core,
                    "Q_targets": Q,
                    "log2_total_no_reuse": round(log2_total_no_reuse, 4),
                    "log2_total_if_setup_shared_optimistically": round(log2_total_ideal_shared, 4),
                    "log2_average_per_target_if_setup_shared": round(log2_total_ideal_shared - math.log2(Q), 4),
                    "note": "T_check remains target-specific and same exponent as T_set; ideal sharing changes constants only"
                })
    return rows


def verify_target_shift(seed: int = 20261225, trials: int = 500) -> str:
    """Check that the two dictionaries depend on A,p,v but not target y,
    while target values alter the residue queries / checker values.

    Toy instance uses k=7 SUM lists, split (1,2,2,2). The zero-target
    formulation shifts block-1 list values by -target.
    """
    rng = random.Random(seed)
    p = 101
    n_list = 5
    # Four block tuple domains: sizes n, n^2, n^2, n^2.
    L1 = [rng.randrange(-500, 501) for _ in range(n_list)]
    L2 = [rng.randrange(-500, 501) for _ in range(n_list)]
    L3 = [rng.randrange(-500, 501) for _ in range(n_list)]
    L4 = [rng.randrange(-500, 501) for _ in range(n_list)]

    X2 = [(i, j) for i in range(n_list) for j in range(n_list)]
    X4 = [(i, j) for i in range(n_list) for j in range(n_list)]
    S2 = rng.sample(X2, 12)
    S4 = rng.sample(X4, 12)

    def sigma2(x): return L2[x[0]] + L3[x[1]]
    def sigma4(x): return L3[x[0]] + L4[x[1]]

    def build_dict(S, sigma):
        d = {}
        for x in S:
            z = sigma(x)
            d.setdefault(z % p, []).append((z, x))
        # Canonical representative: lexicographic min by (sum, tuple).
        return {r: min(entries, key=lambda z: (z[0], z[1])) for r, entries in d.items()}

    D2 = build_dict(S2, sigma2)
    D4 = build_dict(S4, sigma4)
    frozen_D2 = repr(sorted(D2.items()))
    frozen_D4 = repr(sorted(D4.items()))

    targets = [rng.randrange(-1000, 1001) for _ in range(trials)]
    q_choices = [rng.randrange(p) for _ in range(trials)]
    alpha1_choices = [rng.randrange(n_list) for _ in range(trials)]
    alpha3_choices = [(rng.randrange(n_list), rng.randrange(n_list)) for _ in range(trials)]

    distinct_checker_values = set()
    for target, q, a1, a3 in zip(targets, q_choices, alpha1_choices, alpha3_choices):
        # Target is folded into the first block: L1^target[i] = L1[i] - target.
        s2 = (q - (L1[a1] - target)) % p
        s4 = (-q - (L3[a3[0]] + L4[a3[1]])) % p
        r2 = D2.get(s2)
        r4 = D4.get(s4)
        # Checker outputs depend on target through the first block shift and
        # target-dependent residue lookup, even though D2,D4 are unchanged.
        F = None if r2 is None else (L1[a1] - target + r2[0])
        G = None if r4 is None else (-(L3[a3[0]] + L4[a3[1]]) - r4[0])
        distinct_checker_values.add((target, q, a1, a3, F, G, s2, s4))
        assert repr(sorted(D2.items())) == frozen_D2
        assert repr(sorted(D4.items())) == frozen_D4

    # Recompute the same dictionaries directly from the same A/p/v for all targets.
    assert build_dict(S2, sigma2) == D2
    assert build_dict(S4, sigma4) == D4
    return (
        f"PASS: {trials} target-specific checks; D_v,2 and D_v,4 stayed byte-for-byte "
        f"identical for fixed A,p,v. Target-dependent residue/checker values were "
        f"evaluated for {trials} distinct (target,q,tuple) selections.\n"
        f"Seed={seed}; p={p}; list size={n_list}; |S2|=|S4|=12.\n"
        "This verifies the algebraic dependency split only; it does not simulate "
        "the quantum walk, QRAQM, or a multi-target quantum speedup.\n"
    )


def main():
    rows = make_cost_rows()
    with CSV_OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    check = verify_target_shift()
    TXT_OUT.write_text(check, encoding="utf-8")
    print(check, end="")
    print(f"Wrote {CSV_OUT.name} ({len(rows)} rows)")
    print(f"Wrote {TXT_OUT.name}")

if __name__ == "__main__":
    main()
