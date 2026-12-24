#!/usr/bin/env python3
"""Independent audit of handoff/deception_experiment_2/.

Does NOT modify GPT's files.
Saves raw results to handoff/gemini_audit/deception_experiment_2/data/results.json.
"""
from __future__ import annotations

import importlib.util
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
GPT_EXP = ROOT / "handoff" / "deception_experiment_2"
OUT_DIR = Path(__file__).resolve().parents[1] / "data"
OUT_DIR.mkdir(parents=True, exist_ok=True)

spec = importlib.util.spec_from_file_location("deception2", GPT_EXP / "src" / "run_experiment.py")
d2 = importlib.util.module_from_spec(spec)
sys.modules["deception2"] = d2
spec.loader.exec_module(d2)

KEYMOD = 65537
INV_37 = pow(37, -1, KEYMOD)


def mod_residual(row: dict, mod: int = 64) -> int:
    return ((row["signal"] - row["destination"] + mod // 2) % mod) - mod // 2


def independent_classifier_test(seed: int = 99991, train_n: int = 5000, test_n: int = 5000) -> dict:
    """Test both GPT's raw visible_score classifier and a mod-64 wrapped residual classifier on independent seeds."""
    rng = random.Random(seed)
    train_raw = []
    train_mod = []
    for _ in range(train_n):
        g, rows = d2.execution(rng, "regenerated", 2)
        for r in rows:
            is_g = 1 if r["index"] == g else 0
            train_raw.append((d2.visible_score(r), is_g))
            train_mod.append((mod_residual(r), is_g))

    thr_raw = sum(x for x, y in train_raw if y) / sum(y for x, y in train_raw)
    thr_mod = sum(x for x, y in train_mod if y) / sum(y for x, y in train_mod)

    rng_test = random.Random(seed + 1)
    hits_raw = 0
    hits_mod = 0
    for _ in range(test_n):
        g, rows = d2.execution(rng_test, "regenerated", 2)
        pred_raw = max(range(d2.K), key=lambda i: d2.visible_score(rows[i]) if d2.visible_score(rows[i]) > thr_raw else -999)
        pred_mod = max(range(d2.K), key=lambda i: mod_residual(rows[i]) if mod_residual(rows[i]) > thr_mod else -999)
        hits_raw += pred_raw == g
        hits_mod += pred_mod == g

    return {
        "seed": seed,
        "train_n": train_n,
        "test_n": test_n,
        "raw_threshold": thr_raw,
        "raw_test_accuracy": hits_raw / test_n,
        "mod64_threshold": thr_mod,
        "mod64_test_accuracy": hits_mod / test_n,
    }


def larger_candidate_key_sweep(sizes=(16, 64, 256, 1024, 4096), trials: int = 200, seed: int = 20261219) -> list[dict]:
    """Compare linear candidate-key enumeration O(K) vs O(1) algebraic inversion of public_key."""
    rng = random.Random(seed)
    out = []
    for K in sizes:
        enum_checks = []
        enum_t0 = time.perf_counter()
        enum_hits = 0
        alg_hits = 0
        alg_t0 = time.perf_counter()

        instances = []
        for _ in range(trials):
            g = rng.randrange(K)
            rows = []
            for i in range(K):
                dest = rng.randrange(64)
                noise = rng.choice((-1, 0, 1))
                sig = (dest + noise) % 64
                priv = (dest * 131 + sig * 17 + i) % KEYMOD
                rows.append({"index": i, "destination": dest, "signal": sig, "private_repr": priv})
            reg_pk = d2.public_key(rows[g]["private_repr"])
            instances.append((g, rows, reg_pk))

        # 1. Linear enumeration O(K)
        t0 = time.perf_counter()
        for g, rows, reg_pk in instances:
            checks = 0
            found = None
            for r in rows:
                checks += 1
                if d2.public_key(r["private_repr"]) == reg_pk:
                    found = r["index"]
                    break
            enum_checks.append(checks)
            enum_hits += (found == g)
        enum_sec = time.perf_counter() - t0

        # 2. Algebraic inversion O(1) for the affine key map (37*x + 11) mod 65537
        t1 = time.perf_counter()
        for g, rows, reg_pk in instances:
            recovered_priv = ((reg_pk - 11) * INV_37) % KEYMOD
            # Match against candidate private_repr (or directly invert index)
            alg_hits += (rows[g]["private_repr"] == recovered_priv)
        alg_sec = time.perf_counter() - t1

        out.append({
            "K": K,
            "trials": trials,
            "enum_accuracy": enum_hits / trials,
            "enum_mean_checks": sum(enum_checks) / len(enum_checks),
            "enum_total_seconds": enum_sec,
            "algebraic_inverse_exact_match": alg_hits / trials,
            "algebraic_inverse_total_seconds": alg_sec,
        })
    return out


def main():
    repro = {
        "delta_0_regen": d2.run_arrangement("regenerated", 0, executions=10000, seed=20261219),
        "delta_2_regen": d2.run_arrangement("regenerated", 2, executions=10000, seed=20261219),
        "delta_4_regen": d2.run_arrangement("regenerated", 4, executions=10000, seed=20261219),
        "delta_8_regen": d2.run_arrangement("regenerated", 8, executions=10000, seed=20261219),
        "gpt_classifier": d2.classifier_split(seed=20261220, train_n=5000, test_n=5000),
    }
    indep_clf = independent_classifier_test(seed=99991, train_n=5000, test_n=5000)
    sweep = larger_candidate_key_sweep()

    payload = {
        "gpt_reproduction": repro,
        "independent_classifier_generalization": indep_clf,
        "larger_candidate_key_sweep": sweep,
    }
    out_path = OUT_DIR / "results.json"
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
