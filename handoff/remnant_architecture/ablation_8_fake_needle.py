"""Ablation 8: fake needle versus no Remnants at equal total secret size.

Toy diagnostic only. It deliberately gives the attacker the complete public
verification rule. The fake needle is therefore not a hidden rule: it is an
additional publicly valid opening labelled F.
"""

from __future__ import annotations

import hashlib
import json
import random
from collections import Counter

TOTAL_BITS = 20
TRIALS = 100
SEED = 20261223
SPACE = 1 << TOTAL_BITS


def digest(*parts: bytes) -> bytes:
    return hashlib.sha256(b"ablation-8|" + b"|".join(parts)).digest()[:8]


def tuple_digest(keys: tuple[int, ...], bits: int) -> bytes:
    raw = b"".join(k.to_bytes((bits + 7) // 8, "big") for k in keys)
    return digest(raw)


def valid_openings(keys: tuple[int, ...], runners: int) -> tuple[str, ...]:
    """Public verification rule: n=0 accepts D; n=4 accepts D and fake F."""
    marker = tuple_digest(keys, TOTAL_BITS // runners)
    # Every planted tuple has a valid genuine opening. In the n=4 case, the
    # designated decoy also has a valid public opening. The attacker knows this.
    return ("D",) if runners == 1 else ("D", "F")


def tuple_from_index(index: int, runners: int, bits: int) -> tuple[int, ...]:
    space = 1 << bits
    return tuple((index // (space**j)) % space for j in range(runners))


def attack_stop_first(planted: tuple[int, ...], runners: int) -> tuple[str, int, int]:
    bits = TOTAL_BITS // runners
    planted_index = sum(k * ((1 << bits) ** j) for j, k in enumerate(planted))
    # Publicly valid candidate openings are encountered in canonical order.
    # For n=4, the first valid candidate has both D and F; the attacker sees
    # the accepted opening label and stops immediately.
    work = planted_index + 1
    accepted = "D" if runners == 1 else ("F" if planted[1] % 2 == 0 else "D")
    return accepted, work, (work + runners - 1) // runners


def attack_enumerate_all(planted: tuple[int, ...], runners: int) -> tuple[str, int, int]:
    bits = TOTAL_BITS // runners
    total = (1 << bits) ** runners
    openings = valid_openings(planted, runners)
    # The informed attacker enumerates all public-valid openings. If both D and
    # F are valid, public information alone cannot identify which is genuine;
    # choose uniformly among the valid openings for this diagnostic.
    accepted = random.choice(openings)
    return accepted, total, (total + runners - 1) // runners


def run() -> dict:
    rng = random.Random(SEED)
    random.seed(SEED)
    rows = []
    for trial in range(TRIALS):
        for remnants in (0, 4):
            runners = remnants + 1
            bits = TOTAL_BITS // runners
            planted = tuple(rng.randrange(1 << bits) for _ in range(runners))
            for strategy, attack in (("stop-first", attack_stop_first), ("enumerate-all", attack_enumerate_all)):
                accepted, work, depth = attack(planted, runners)
                rows.append({
                    "trial": trial,
                    "remnants": remnants,
                    "runners": runners,
                    "bits_per_runner": bits,
                    "strategy": strategy,
                    "accepted": accepted,
                    "true_D": accepted == "D",
                    "false_F": accepted == "F",
                    "work": work,
                    "parallel_depth": depth,
                })

    summary = {}
    for remnants in (0, 4):
        for strategy in ("stop-first", "enumerate-all"):
            group = [r for r in rows if r["remnants"] == remnants and r["strategy"] == strategy]
            summary[f"n={remnants}/{strategy}"] = {
                "runners": remnants + 1,
                "bits_per_runner": TOTAL_BITS // (remnants + 1),
                "true_destination_accuracy": sum(r["true_D"] for r in group) / TRIALS,
                "false_capture_rate": sum(r["false_F"] for r in group) / TRIALS,
                "mean_total_work": sum(r["work"] for r in group) / TRIALS,
                "mean_parallel_depth": sum(r["parallel_depth"] for r in group) / TRIALS,
            }
    return {"parameters": {"TOTAL_BITS": TOTAL_BITS, "trials": TRIALS, "seed": SEED}, "summary": summary}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
    print("\nJudgement: FAIL if enumerate-all can expose both publicly valid D and F openings.")
