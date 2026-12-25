#!/usr/bin/env python3
"""Verify reversible Bennett pebbling for an iterated black-box function.

A bridge U_f(source,target) implements target ^= f(source), preserving source.
The recursive routine H_r computes target ^= f^(2^r)(source), uses r clean
scratch registers, and returns all scratch registers to zero.

This validates the schedule at the abstract one-step-oracle level. It does
not prove a lower bound against arbitrary circuits for a particular F_A.
"""
from __future__ import annotations
import argparse
import random
from typing import Dict, List, Tuple

Op = Tuple[str, str]


def schedule(source: str, target: str, r: int, scratch: List[str]) -> List[Op]:
    if r < 0 or len(scratch) < r:
        raise ValueError("insufficient scratch registers")
    if source == target or source in scratch[:r] or target in scratch[:r]:
        raise ValueError("register alias")
    if r == 0:
        return [(source, target)]
    mid = scratch[0]
    rest = scratch[1:]
    return (
        schedule(source, mid, r - 1, rest)
        + schedule(mid, target, r - 1, rest)
        + schedule(source, mid, r - 1, rest)
    )


def apply_bridge(regs: Dict[str, int], f, source: str, target: str, mask: int) -> None:
    regs[target] ^= f(regs[source]) & mask


def iterate(f, x: int, T: int) -> int:
    for _ in range(T):
        x = f(x)
    return x


def verify_one(f, N: int, x: int, T: int, r: int) -> tuple[bool, int]:
    names = ["X", "Z"] + [f"S{i}" for i in range(r)]
    regs = {name: 0 for name in names}
    regs["X"] = x
    ops = schedule("X", "Z", r, [f"S{i}" for i in range(r)])
    mask = N - 1
    for s, t in ops:
        apply_bridge(regs, f, s, t, mask)
    correct = regs["Z"] == iterate(f, x, T) and all(regs[f"S{i}"] == 0 for i in range(r)) and regs["X"] == x
    return correct, len(ops)


def verify_full_history(f, N: int, x: int, T: int) -> tuple[bool, int, int]:
    regs = {f"X{i}": 0 for i in range(T)}
    regs["Z"] = 0
    regs["X0"] = x
    mask = N - 1
    calls = 0
    # Compute X_1,...,X_{T-1}.
    for i in range(1, T):
        apply_bridge(regs, f, f"X{i-1}", f"X{i}", mask)
        calls += 1
    # Use the external output register as the final target.
    apply_bridge(regs, f, f"X{T-1}", "Z", mask)
    calls += 1
    # Clear the retained path states in reverse order.
    for i in range(T - 1, 0, -1):
        apply_bridge(regs, f, f"X{i-1}", f"X{i}", mask)
        calls += 1
    scratch_zero = all(regs[f"X{i}"] == 0 for i in range(1, T))
    return regs["Z"] == iterate(f, x, T) and scratch_zero and regs["X0"] == x, calls, max(0, T - 1)


def run_validation(seed: int, trials: int) -> None:
    rng = random.Random(seed)
    total = 0
    for r in range(0, 6):
        T = 1 << r
        N = 16
        for trial in range(trials):
            f_table = [rng.randrange(N) for _ in range(N)]
            f = lambda x, tab=f_table: tab[x]
            x = rng.randrange(N)
            ok, calls = verify_one(f, N, x, T, r)
            assert ok, (r, trial, x, f_table)
            assert calls == 3 ** r, (r, calls)
            total += 1
        # Also validate full history on an independent instance for each T.
        f_table = [rng.randrange(N) for _ in range(N)]
        f = lambda x, tab=f_table: tab[x]
        for x in range(N):
            ok, calls, states = verify_full_history(f, N, x, T)
            assert ok, ("full", r, x)
            assert calls == (2 * T - 1 if T else 0)
            assert states == max(0, T - 1)
            total += 1
    print(f"PASS: {total} recursive/full-history cases; seed={seed}; trials/r={trials}")


def tradeoff_rows(T: int) -> list[dict]:
    rows = []
    r = 1
    while True:
        # Restrict to exact integer l with T = l^r (m=1 Bennett family).
        l = round(T ** (1 / r))
        if l >= 2 and l ** r == T:
            pebbles_including_output = 1 + r * (l - 1)
            bridge_calls = (2 * l - 1) ** r
            rows.append({
                "T": T,
                "recursion_levels_r": r,
                "segment_factor_l": l,
                "destination_pebbles_including_output": pebbles_including_output,
                "intermediate_scratch_registers": pebbles_including_output - 1,
                "one_step_bridge_calls": bridge_calls,
                "calls_over_T": bridge_calls / T,
            })
        r += 1
        if r > 64:
            break
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=20261225)
    parser.add_argument("--trials", type=int, default=20)
    parser.add_argument("--T", type=int, default=1 << 20)
    parser.add_argument("--csv", default="step4_reversible_pebbling_tradeoff.csv")
    args = parser.parse_args()
    run_validation(args.seed, args.trials)
    rows = tradeoff_rows(args.T)
    if not rows:
        raise SystemExit("T must have a nontrivial exact integer-power decomposition")
    import csv
    with open(args.csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} trade-off rows to {args.csv}")
    print("r,l,pebbles,calls,calls/T")
    for row in rows:
        print(row["recursion_levels_r"], row["segment_factor_l"],
              row["destination_pebbles_including_output"],
              row["one_step_bridge_calls"], f"{row['calls_over_T']:.3f}", sep=",")


if __name__ == "__main__":
    main()
