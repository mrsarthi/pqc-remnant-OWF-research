"""Run exhaustive A/B/C and full-transition injectivity experiments."""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from model import exhaustive_abc, full_transition_injectivity  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--min-n", type=int, default=10)
    parser.add_argument("--max-n", type=int, default=20)
    parser.add_argument("--full-state-max-n", type=int, default=9)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "data")
    args = parser.parse_args()

    if args.min_n < 1 or args.max_n < args.min_n or args.max_n > 24:
        parser.error("require 1 <= min-n <= max-n <= 24")
    if not 0 <= args.full_state_max_n <= 9:
        parser.error("full-state-max-n must be in [0, 9] for the default reproducible run")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    abc_rows = []
    for n in range(args.min_n, args.max_n + 1):
        metrics = exhaustive_abc(n, rounds=n)
        for model in ("A", "B", "C"):
            m = metrics[model]
            abc_rows.append({
                "model": m.model,
                "n": m.n,
                "rounds": m.rounds,
                "domain_size": m.domain_size,
                "distinct_outputs": m.distinct_outputs,
                "max_preimage_multiplicity": m.max_preimage_multiplicity,
                "collision_entropy_bits": f"{m.collision_entropy_bits:.12f}",
                "collision_sum_squares": m.collision_sum_squares,
            })

    abc_path = args.output_dir / "abc_exhaustive_results.csv"
    with abc_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(abc_rows[0]))
        writer.writeheader()
        writer.writerows(abc_rows)

    full_rows = []
    for n in range(1, args.full_state_max_n + 1):
        total, distinct, max_fibre = full_transition_injectivity(n)
        full_rows.append({
            "n": n,
            "augmented_state_count": total,
            "distinct_one_step_outputs": distinct,
            "max_one_step_fibre_size": max_fibre,
            "is_injective": str(total == distinct).lower(),
        })

    full_path = args.output_dir / "full_transition_injectivity.csv"
    with full_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(full_rows[0]) if full_rows else ["n"])
        writer.writeheader()
        writer.writerows(full_rows)

    # Ordinary least-squares slopes over the selected measured n range.
    slopes = {}
    for model in ("A", "B", "C"):
        xs = [row["n"] for row in abc_rows if row["model"] == model]
        ys = [float(row["collision_entropy_bits"]) for row in abc_rows if row["model"] == model]
        xbar = sum(xs) / len(xs)
        ybar = sum(ys) / len(ys)
        numerator = sum((x - xbar) * (y - ybar) for x, y in zip(xs, ys))
        denominator = sum((x - xbar) ** 2 for x in xs)
        slopes[model] = {
            "least_squares_slope_bits_per_n": numerator / denominator,
            "least_squares_intercept_bits": ybar - numerator / denominator * xbar,
        }

    summary = {
        "experiment": "state-dependent-topology A/B/C toy model",
        "range": {"min_n": args.min_n, "max_n": args.max_n, "rounds": "T=n"},
        "domain": "all x in {0,1}^n, exhaustive enumeration",
        "initial_topology": "g_0=0^n",
        "models": {
            "A": "fixed topology g=0; output x_T",
            "B": "dynamic topology; output (x_T,g_T)",
            "C": "dynamic topology; output x_T only, erasing g_T",
        },
        "collision_entropy_slopes": slopes,
        "warning": "Collision entropy is an output-distribution statistic, not an inversion-time or cryptographic-hardness measurement.",
        "files": [abc_path.name, full_path.name],
    }
    (args.output_dir / "run_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    print(f"Wrote {abc_path}")
    print(f"Wrote {full_path}")
    print(f"Wrote {args.output_dir / 'run_summary.json'}")
    print(json.dumps(slopes, indent=2))


if __name__ == "__main__":
    main()
