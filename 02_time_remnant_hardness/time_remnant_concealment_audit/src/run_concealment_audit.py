#!/usr/bin/env python3
"""Toy audit of signal concealment in a six-route time-remnant diversion model.

This tests observable-signal leakage only. It does not implement particle dynamics,
cryptographic key generation, or a one-way function.
"""
from __future__ import annotations
import json, math, random, statistics, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "results.json"
SEED = 20261219
N_ROUTES = 6
BASELINE = 1.0 / N_ROUTES


def run_missing_signal(trials: int, rng: random.Random) -> dict:
    """Exactly five routes signal; attacker knows six routes and one is genuine."""
    correct = 0
    for _ in range(trials):
        genuine = rng.randrange(N_ROUTES)
        signalled = [r for r in range(N_ROUTES) if r != genuine]
        # Optimal attacker selects the only route with no signal.
        guess = next(r for r in range(N_ROUTES) if r not in signalled)
        correct += (guess == genuine)
    return {
        "trials": trials,
        "signals_per_execution": 5,
        "possible_routes": N_ROUTES,
        "attacker": "choose_the_only_route_without_a_signal",
        "success_rate": correct / trials,
        "baseline": BASELINE,
        "interpretation": "Missing-signal metadata reveals the genuine route perfectly."
    }


def run_ideal_cover(trials: int, rng: random.Random) -> dict:
    """All six routes signal; genuine and decoy feature distributions are identical."""
    correct = 0
    for _ in range(trials):
        genuine = rng.randrange(N_ROUTES)
        # Signals have identical metadata and identical distribution; no feature
        # correlated with the hidden genuine index is generated.
        observed = [rng.gauss(0.0, 1.0) for _ in range(N_ROUTES)]
        # A concrete signal-only attacker ranks the observed timing features.
        # Since every route is sampled from the same distribution, this ranking
        # is statistically independent of the genuine route.
        guess = max(range(N_ROUTES), key=lambda r: observed[r])
        correct += (guess == genuine)
    return {
        "trials": trials,
        "signals_per_execution": 6,
        "possible_routes": N_ROUTES,
        "attacker": "uniform_guess_after_observing_identically_distributed_signals",
        "success_rate": correct / trials,
        "baseline": BASELINE,
        "interpretation": "Ideal control: with identical observable distributions, signals carry no information about the genuine route."
    }


def repeated_fixed_route(trials: int, rounds: int, delta: float, rng: random.Random) -> float:
    """Known weak timing leakage: genuine route mean timing is delta, decoy mean is 0."""
    wins = 0
    for _ in range(trials):
        genuine = rng.randrange(N_ROUTES)
        sums = [0.0] * N_ROUTES
        for _ in range(rounds):
            for r in range(N_ROUTES):
                mean = delta if r == genuine else 0.0
                sums[r] += rng.gauss(mean, 1.0)
        guess = max(range(N_ROUTES), key=lambda r: sums[r])
        wins += (guess == genuine)
    return wins / trials


def repeated_fresh_route(trials: int, rounds: int, delta: float, rng: random.Random) -> float:
    """Genuine route is independently reselected each round; classify last run only."""
    wins = 0
    for _ in range(trials):
        genuine_by_round = [rng.randrange(N_ROUTES) for _ in range(rounds)]
        # Attacker is asked to identify the genuine route in the final fresh run.
        sums = [0.0] * N_ROUTES
        for t in range(rounds):
            for r in range(N_ROUTES):
                mean = delta if r == genuine_by_round[t] else 0.0
                sums[r] += rng.gauss(mean, 1.0)
        # Pooling observations across runs is invalid when the hidden route changes.
        # Optimal attack on the final execution uses only that execution's signals.
        final = genuine_by_round[-1]
        final_scores = [rng.gauss(delta if r == final else 0.0, 1.0) for r in range(N_ROUTES)]
        guess = max(range(N_ROUTES), key=lambda r: final_scores[r])
        wins += (guess == final)
    return wins / trials


def build_results() -> dict:
    trials = 10000
    rng = random.Random(SEED)
    missing = run_missing_signal(trials, rng)
    ideal = run_ideal_cover(trials, rng)

    leakage_trials = 5000
    rounds_list = [1, 4, 16, 64, 256]
    deltas = [0.0, 0.1, 0.25, 0.5, 1.0]
    repeated = []
    for delta in deltas:
        for rounds in rounds_list:
            fixed_rng = random.Random(SEED + int(delta * 10000) + rounds)
            fresh_rng = random.Random(SEED + 900000 + int(delta * 10000) + rounds)
            fixed = repeated_fixed_route(leakage_trials, rounds, delta, fixed_rng)
            fresh = repeated_fresh_route(leakage_trials, rounds, delta, fresh_rng)
            repeated.append({
                "delta_sigma": delta,
                "rounds": rounds,
                "fixed_genuine_route_success": fixed,
                "fresh_genuine_route_success_last_run": fresh,
                "baseline": BASELINE,
                "trials": leakage_trials
            })

    # Analytical no-signal result: posterior stays uniform under the stated model.
    analytic = {
        "prior_probability_per_route": BASELINE,
        "posterior_probability_per_route_after_identical_iid_signals": BASELINE,
        "mutual_information_bits_in_idealized_signal_model": 0.0,
        "assumptions": [
            "All six routes produce the same number of observable signals.",
            "Genuine and decoy signals are drawn from exactly the same distribution.",
            "Signals are independent conditional on route role.",
            "No external route metadata, public validity test, or cross-run stable fingerprint leaks the role."
        ]
    }
    return {
        "title": "Time-remnant signal-concealment audit",
        "seed": SEED,
        "routes": N_ROUTES,
        "random_guess_baseline": BASELINE,
        "tests": {
            "five_signals_six_routes": missing,
            "six_route_ideal_cover_control": ideal,
            "repeated_observation_leakage": repeated,
            "ideal_model_analytic_check": analytic
        },
        "limitations": [
            "This is a toy signal-observation model, not a simulation of the original particle dynamics.",
            "The ideal cover control assumes the original route is not distinguishable by any signal feature; it does not show how to build that property.",
            "The six-signal case requires a cover signal for the genuine route, supplied by a decoy, ambient channel, or equivalent signal-layer mechanism. Five one-per-remnant signals alone leave one route silent.",
            "The timing-leakage model deliberately gives genuine signals a small known mean shift; it measures how repeated observations can amplify leakage.",
            "No cryptographic hardness, one-wayness, or post-quantum security is tested."
        ]
    }


def write_report(res: dict) -> None:
    tests = res["tests"]
    lines = [
        "# Time-remnant signal-concealment audit",
        "",
        "## Scope",
        "",
        "This experiment isolates the signal layer for six routes: one genuine original trajectory and five decoy trajectories. It does not modify or reproduce the old compact-population model.",
        "",
        "## Results",
        "",
        f"- **Five signals for six known routes:** attacker success = {tests['five_signals_six_routes']['success_rate']:.4f} (baseline {BASELINE:.4f}). The missing route identifies the genuine route.",
        f"- **Six-route ideal cover control:** attacker success = {tests['six_route_ideal_cover_control']['success_rate']:.4f} (baseline {BASELINE:.4f}). This is consistent with random guessing under identical observable distributions.",
        "",
        "### Repeated observations with weak timing leakage",
        "",
        "The table reports the success rate of an attacker who knows that genuine signals have a small positive timing shift (`delta_sigma`) relative to decoys. The genuine route remains fixed across observations in the first column; in the second condition the genuine route is independently rerandomized each round, and the attacker is scored on the final execution only.",
        "",
        "| Timing shift (sigma) | Rounds | Fixed genuine route | Fresh route each round (last run) |",
        "|---:|---:|---:|---:|"
    ]
    for row in tests["repeated_observation_leakage"]:
        lines.append(f"| {row['delta_sigma']:.2f} | {row['rounds']} | {row['fixed_genuine_route_success']:.3f} | {row['fresh_genuine_route_success_last_run']:.3f} |")
    lines += [
        "",
        "## Interpretation",
        "",
        "1. With exactly five route signals and six known routes, concealment fails immediately if the attacker knows one route is the original: the silent route is exposed.",
        "2. If all six routes generate observable signals with exactly identical distributions, the signals themselves do not identify the original in this idealized model. The empirical rate should sit near 1/6.",
        "3. Small stable differences can accumulate across repeated observations when the genuine route remains fixed. Therefore matching only the average signal is not enough; timing, frequency, intensity, packet size, recurrence, and cross-run fingerprints must all be considered.",
        "4. Freshly changing the genuine route prevents pooling evidence across runs for one fixed route, but does not remove leakage within each run.",
        "",
        "## Critical limitation: the cover-signal requirement",
        "",
        "Five remnants emitting one signal each across six known routes leaves one route silent. To hide which route is genuine, the observable layer needs six apparent route signals (or otherwise conceal route occupancy). This requires an extra cover signal, duplicate/relay signal, or ambient traffic. That is a necessary design requirement revealed by the test, not something this experiment has implemented in the remnant physics.",
        "",
        "## Verdict",
        "",
        "Signal concealment is possible in the ideal statistical model, but the model only works when all candidate routes are observationally balanced. The simplest five-signal/six-route design leaks the original route through absence. Repeated measurements amplify even weak stable differences. No cryptographic one-wayness or key-recovery hardness was tested.",
        "",
        "## Reproduction",
        "",
        "Run `python src/run_concealment_audit.py`. Fixed seed: `20261219`.",
        ""
    ]
    (ROOT / "reports" / "report.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    res = build_results()
    OUT.write_text(json.dumps(res, indent=2), encoding="utf-8")
    write_report(res)
    print(json.dumps({
        "missing_signal_success": res["tests"]["five_signals_six_routes"]["success_rate"],
        "ideal_cover_success": res["tests"]["six_route_ideal_cover_control"]["success_rate"],
        "repeated_leakage_rows": len(res["tests"]["repeated_observation_leakage"]),
        "results": str(OUT)
    }, indent=2))

if __name__ == "__main__":
    main()
