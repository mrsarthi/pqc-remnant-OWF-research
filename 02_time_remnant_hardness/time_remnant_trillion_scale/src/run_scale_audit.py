#!/usr/bin/env python3
"""Exact scaling audit for the ideal six-route concealment model.

Model: one genuine route plus D decoy routes. There are q pursuers.
Assumption A (distinct assignments): pursuers cover q distinct routes chosen
uniformly without replacement. P(escape) = max(0, 1 - q/(D+1)).
Assumption B (independent choices): each pursuer independently chooses one
of D+1 routes uniformly with replacement. P(escape) = (1 - 1/(D+1))**q.
Repeated sessions assume the same genuine route remains exposed to fresh,
independent random pursuit sets each session; this is an illustrative model,
not a cryptographic attack model.
"""
from __future__ import annotations
import json, math, random, statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def p_escape_distinct(decoys: int, pursuers: int) -> float:
    n = decoys + 1
    if pursuers >= n:
        return 0.0
    return (n - pursuers) / n


def p_escape_independent(decoys: int, pursuers: int) -> float:
    n = decoys + 1
    return (1.0 - 1.0 / n) ** pursuers


def fmt_pct(p: float) -> str:
    return f"{p * 100:.12g}%"


def monte_carlo_check(decoys: int, pursuers: int, trials: int = 200_000, seed: int = 20261219):
    """Validate distinct-route formula on a small model only."""
    rng = random.Random(seed)
    n = decoys + 1
    if pursuers > n:
        raise ValueError("pursuers cannot exceed routes for distinct assignment")
    safe = 0
    for _ in range(trials):
        # The genuine route is index 0; random.sample represents q distinct routes.
        selected = set(rng.sample(range(n), pursuers))
        safe += 0 not in selected
    observed = safe / trials
    expected = p_escape_distinct(decoys, pursuers)
    se = math.sqrt(expected * (1 - expected) / trials)
    return {"trials": trials, "seed": seed, "observed_escape_probability": observed,
            "exact_probability": expected, "standard_error": se}


def main():
    decoys = [5, 10**3, 10**6, 10**9, 10**12]
    pursuer_counts = [1, 5, 10**3, 10**6, 10**9, 5 * 10**11, 10**12]
    rows = []
    for d in decoys:
        for q in pursuer_counts:
            if q <= d + 1:
                p_dist = p_escape_distinct(d, q)
                p_ind = p_escape_independent(d, q)
                rows.append({
                    "decoys": d, "total_routes": d + 1, "pursuers": q,
                    "distinct_assignment_escape_probability": p_dist,
                    "distinct_assignment_escape_percent": fmt_pct(p_dist),
                    "distinct_assignment_capture_probability": 1 - p_dist,
                    "independent_choices_escape_probability": p_ind,
                    "independent_choices_escape_percent": fmt_pct(p_ind),
                })
    repeated = []
    d = 10**12
    n = d + 1
    q_values = [5, 10**6, 10**9]
    sessions = [1, 10**3, 10**6, 10**9, 2 * 10**11]
    for q in q_values:
        one = p_escape_distinct(d, q)
        for m in sessions:
            # If each session exposes the same genuine route to a new independent set of q pursuits.
            p = one ** m
            repeated.append({"decoys": d, "pursuers_per_session": q, "sessions": m,
                             "escape_all_sessions_probability": p,
                             "escape_all_sessions_percent": fmt_pct(p)})
    # A finite sanity check, which validates the combinatorial model at small size.
    mc = monte_carlo_check(decoys=5, pursuers=5)
    result = {
        "model": {
            "one_genuine_route": True,
            "decoys_list": decoys,
            "pursuer_counts": pursuer_counts,
            "distinct_assignments": "q distinct routes chosen uniformly without replacement; P_escape=max(0,1-q/(D+1))",
            "independent_choices": "each pursuer independently picks one of D+1 routes uniformly with replacement; P_escape=(1-1/(D+1))^q",
            "repeated_sessions": "same genuine route exposed in each session to a fresh independent set of q distinct random pursuits",
            "limitations": [
                "This is an exact probability calculation under ideal uniform concealment, not a simulation of 10^12 materialized particles.",
                "It assumes the pursuers choose routes uniformly and have no side information or efficient way to enumerate all candidates.",
                "It does not establish that the remnant dynamics can generate that many distinct, indistinguishable routes.",
                "A computational attacker may examine candidates without a physical pursuer per candidate; q must then represent computationally tested candidates, not merely physical pursuers."
            ]
        },
        "scaling_rows": rows,
        "repeated_session_rows": repeated,
        "small_model_monte_carlo_validation": mc
    }
    out = ROOT / "data" / "results.json"
    out.write_text(json.dumps(result, indent=2) + "\n")

    report = []
    report.append("# Trillion-Remnant Concealment Scaling Audit\n")
    report.append("## Model\n")
    report.append("Assume one genuine route and D decoy routes, for N=D+1 total apparently identical routes. Under perfect concealment, the genuine route is uniformly hidden.\n")
    report.append("For q distinct pursuers assigned uniformly without replacement:\n")
    report.append("\\[P(\\text{escape})=1-\\frac{q}{D+1},\\quad 0\\le q\\le D+1.\\]\n")
    report.append("For independent choices with replacement:\n")
    report.append("\\[P(\\text{escape})=\\left(1-\\frac{1}{D+1}\\right)^q.\\]\n")
    report.append("## Main result: one trillion decoys\n")
    report.append("With D=1,000,000,000,000 decoys, N=1,000,000,000,001 total routes:\n")
    report.append("| Pursuers q | Escape probability (distinct routes) | Capture probability |\n|---:|---:|---:|")
    for q in [5, 10**6, 10**9, 5*10**11, 10**12]:
        p = p_escape_distinct(10**12, q)
        report.append(f"| {q:,} | {p*100:.12f}% | {(1-p)*100:.12f}% |")
    report.append("\nFor five pursuers, the exact escape probability is `1 - 5/1,000,000,000,001`, or approximately `99.9999999995%`. The capture probability is approximately `5×10⁻¹²` (about one in 200 billion).\n")
    report.append("## Repeated exposure\n")
    report.append("If the same genuine route remains in use and each session brings a fresh independent set of q distinct random pursuits, the probability it escapes every session is `(1-q/N)^m`. This drops as sessions accumulate. For five pursuers per session, after 200 billion sessions, the survival probability is about 36.8%.\n")
    report.append("## Critical interpretation\n")
    report.append("These striking numbers come entirely from the assumptions of perfect concealment and random pursuit. They do not show that the current particle construction can produce a trillion independently useful routes, that the routes are statistically indistinguishable, or that a computational attacker cannot exploit their structure. If the attacker can inspect candidates computationally, q is the number of candidates tested, not the number of physical pursuers. If the attacker can identify the genuine route from any signal or public rule, the escape probability can fall to zero regardless of D.\n")
    report.append("## Validation\n")
    report.append(f"A Monte Carlo sanity check on the small D=5, q=5 model used {mc['trials']:,} trials with seed {mc['seed']}; observed escape was {mc['observed_escape_probability']:.6f}, versus exact {mc['exact_probability']:.6f} (standard error {mc['standard_error']:.6f}). Large-scale values were calculated exactly from the formulas; 10^12 candidates were not materialized.\n")
    (ROOT / "reports" / "report.md").write_text("\n".join(report))
    print(json.dumps({"headline": rows[[r['decoys'] for r in rows].index(10**12)],
                      "small_model_monte_carlo_validation": mc,
                      "selected_trillion_rows": [r for r in rows if r['decoys']==10**12 and r['pursuers'] in [5,10**6,10**9,5*10**11,10**12]],
                      "repeated_sessions_five_pursuers": [r for r in repeated if r['pursuers_per_session']==5]}, indent=2))

if __name__ == '__main__':
    main()
