#!/usr/bin/env python3
"""Reproduce the Step 6 advanced-ISD literature envelope screen.

This is deliberately NOT a rate-matched ISD optimizer. It applies the published
Kachigar-Tillich *global worst-rate* full-distance exponent as a coarse envelope
and keeps the Li-Wang-Pan 2026 single-rate result separate, because that result
is only proved/evaluated at R=0.454, not at the construction's rates.
"""
from __future__ import annotations
import csv
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent

# Current Step 6 candidate rows from the immediately preceding finite-size batch.
CANDIDATES = [
    {"ell": 2, "n": 1068, "k": 2136, "t_gv": 235},
    {"ell": 3, "n": 826, "k": 2478, "t_gv": 152},
    {"ell": 4, "n": 732, "k": 2928, "t_gv": 122},
    {"ell": 6, "n": 647, "k": 3882, "t_gv": 96},
    {"ell": 8, "n": 605, "k": 4840, "t_gv": 83},
]

# Kachigar-Tillich 2017: max over all code rates at the GV/full-distance point.
KT_GLOBAL_WORST_RATE_EXPONENT = 0.05869
TARGET_BITS = 128.0

# Li, Wang, Pan 2026: one explicit GV point, not rate-matched to our family.
LI_2026_POINT = {
    "rate": 0.454,
    "relative_weight": 0.125869,
    "quantum_time_exponent": 0.057866,
    "quantum_memory_exponent": 0.026094,
}


def entropy2(x: float) -> float:
    if x <= 0.0 or x >= 1.0:
        return 0.0
    return -x * math.log2(x) - (1.0 - x) * math.log2(1.0 - x)


def inverse_entropy2(y: float) -> float:
    """Unique x in [0, 1/2] with H2(x)=y, by bisection."""
    lo, hi = 0.0, 0.5
    for _ in range(100):
        mid = (lo + hi) / 2.0
        if entropy2(mid) < y:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def ceil_multiple(x: int, modulus: int) -> int:
    return ((x + modulus - 1) // modulus) * modulus


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        raise ValueError(f"No rows for {path}")
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    current = []
    for c in CANDIDATES:
        ell, n, k = c["ell"], c["n"], c["k"]
        rate = 1.0 - 1.0 / ell
        delta = inverse_entropy2(1.0 / ell)
        current.append({
            "ell": ell,
            "q": 2**ell,
            "n": n,
            "code_length_k": k,
            "binary_kernel_rate_R": f"{rate:.9f}",
            "GV_relative_distance_delta": f"{delta:.9f}",
            "rounded_GV_weight_t": c["t_gv"],
            "KT2017_global_worst_rate_quantum_exponent": f"{KT_GLOBAL_WORST_RATE_EXPONENT:.5f}",
            "KT2017_global_envelope_work_bits": f"{KT_GLOBAL_WORST_RATE_EXPONENT*k:.3f}",
            "ideal_packed_A_bytes": math.ceil(k*k/8),
            "Li2026_point_rate_match": "NO (paper point R=0.454)",
            "Li2026_exponent_not_applied": f"{LI_2026_POINT['quantum_time_exponent']:.6f}",
            "interpretation": "global max-over-rate exponent envelope only; NOT rate-matched security",
        })

    # Nominal code lengths where the old global envelope times k reaches 128.
    threshold = math.ceil(TARGET_BITS / KT_GLOBAL_WORST_RATE_EXPONENT)
    threshold_rows = []
    for ell in [2, 3, 4, 6, 8]:
        k = ceil_multiple(threshold, ell)
        n = k // ell
        threshold_rows.append({
            "ell": ell,
            "q": 2**ell,
            "minimum_k_from_global_envelope_only": threshold,
            "legal_k_rounded_to_multiple_of_ell": k,
            "n": n,
            "nominal_KT_global_envelope_bits": f"{KT_GLOBAL_WORST_RATE_EXPONENT*k:.3f}",
            "ideal_packed_A_bytes": math.ceil(k*k/8),
            "warning": "not a security recommendation; actual fixed-rate exponent may be lower",
        })

    li_rows = [{
        "paper": "Li-Wang-Pan 2026 Theorem 4",
        "code_rate_R": LI_2026_POINT["rate"],
        "GV_relative_weight": LI_2026_POINT["relative_weight"],
        "quantum_time_exponent_per_N": LI_2026_POINT["quantum_time_exponent"],
        "quantum_memory_exponent_per_N": LI_2026_POINT["quantum_memory_exponent"],
        "our_rates": "0.5, 0.6667, 0.75, 0.8333, 0.875",
        "transferable_to_our_candidates": "NO - no rate-matched result provided",
    }]

    write_csv(OUT / "current_candidate_advanced_isd_envelope.csv", current)
    write_csv(OUT / "nominal_128bit_global_envelope_lengths.csv", threshold_rows)
    write_csv(OUT / "li_2026_rate_specific_result.csv", li_rows)

    print("Created advanced ISD screen CSVs")
    print(f"KT global-envelope 128-bit threshold: k >= {threshold}")
    for row in current:
        print(row["ell"], row["code_length_k"], row["KT2017_global_envelope_work_bits"])


if __name__ == "__main__":
    main()
