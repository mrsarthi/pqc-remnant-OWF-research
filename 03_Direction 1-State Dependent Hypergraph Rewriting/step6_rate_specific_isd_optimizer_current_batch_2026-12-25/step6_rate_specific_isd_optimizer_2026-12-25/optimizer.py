#!/usr/bin/env python3
"""
Rate-specific quantum ISD exponent optimizer for the binary kernel/coset
subproblems arising from A0 = A mod 2.

Dependencies:
    numpy
    scipy

This is an asymptotic exponent calculator, not a circuit-level estimator.
It optimizes the Kachigar-Tillich MMTQW expression and the Li-Wang-Pan
QSS+QNN expression (the latter extended from their published formulas).

Usage:
    python optimizer.py

Outputs CSV files in the current working directory.
"""
from __future__ import annotations

import csv
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, differential_evolution, minimize_scalar


def H(x: float) -> float:
    """Binary entropy in bits."""
    if x < 0.0 or x > 1.0:
        return float("nan")
    if x == 0.0 or x == 1.0:
        return 0.0
    return -x * math.log2(x) - (1.0 - x) * math.log2(1.0 - x)


@lru_cache(maxsize=100000)
def Hinv(y: float) -> float:
    """Inverse binary entropy on [0, 1/2]."""
    if y <= 0.0:
        return 0.0
    if y >= 1.0:
        return 0.5
    return brentq(lambda x: H(x) - y, 1e-15, 0.5 - 1e-15, xtol=1e-13)


def prange_grover_exponent(R: float) -> float:
    """Quantum Prange/Bernstein exponent at the GV weight."""
    omega = Hinv(1.0 - R)
    return 0.5 * (H(omega) - (1.0 - R) * H(omega / (1.0 - R)))


def kt_exponent_at(R: float, lam: float, pi: float) -> float:
    """
    Kachigar-Tillich 2017 MMTQW exponent.
    Delta-pi is eliminated by the theorem constraint:
       pi = 2((R+lam) H^{-1}(5 lam/(4(R+lam))) - Delta-pi).
    """
    omega = Hinv(1.0 - R)
    s = R + lam
    if lam <= 0.0 or 1.0 - R - lam <= 0.0 or s <= 0.0:
        return 10.0
    z = 5.0 * lam / (4.0 * s)
    if z < 0.0 or z > 1.0:
        return 10.0
    v = s * Hinv(z)
    delta_pi = v - pi / 2.0
    rem = 1.0 - R - lam
    constraints = (
        delta_pi,
        s - pi - delta_pi,
        omega - pi,
        s - pi,
        1.0 - R - omega + pi - lam,
        pi,
    )
    if min(constraints) < -1e-9:
        return 10.0
    beta = (
        (6.0 / 5.0) * s * H((pi / 2.0 + delta_pi) / s)
        - pi
        - rem * H(delta_pi / rem)
    )
    gamma = (
        H(omega)
        - rem * H((omega - pi) / rem)
        - s * H(pi / s)
    )
    val = 0.5 * (beta + gamma)
    return val if math.isfinite(val) else 10.0


def optimize_kt(R: float, seed: int = 1) -> tuple[float, np.ndarray]:
    omega = Hinv(1.0 - R)
    res = differential_evolution(
        lambda z: kt_exponent_at(R, float(z[0]), float(z[1])),
        [(1e-8, 1.0 - R - 1e-8), (0.0, omega)],
        seed=seed,
        popsize=30,
        maxiter=1800,
        tol=1e-10,
        polish=True,
    )
    return float(res.fun), np.asarray(res.x)


def entropy_vector(p: list[float]) -> float:
    return -sum(float(x) * math.log2(float(x)) for x in p if x > 0.0)


def lwp_point(
    R: float, ext: float, w: float, u: float, tol: float = 1e-9
) -> dict | None:
    """
    Li-Wang-Pan QSS+QNN extension.

    ext = normalized ISD extension parameter (paper's ell / N).
    u parametrizes the low-weight branch of w1 under r1 <= ext.
    u=1 corresponds to the active r1=ext boundary.
    """
    omega = Hinv(1.0 - R)
    residual = 1.0 - R - ext
    den = R + ext - w
    if not (1e-7 < ext < 1.0 - R and residual > 0.0):
        return None
    if not (0.0 <= w <= min(ext, omega) and den > 0.0 and 0.0 <= u <= 1.0):
        return None

    harg = (ext - w) / den
    if not (0.0 <= harg <= 1.0):
        return None
    zmax = Hinv(harg)
    w1 = w / 2.0 + den * zmax * u
    z = (w1 - w / 2.0) / den
    if not (0.0 <= z <= 0.5 + tol):
        return None

    r1 = w + den * H(z)
    if r1 > ext + tol:
        return None
    if not (w / 2.0 <= w1 <= R + ext - w / 2.0):
        return None

    b = ((R + ext) * H(w1 / (R + ext)) - ext) / residual
    a = (omega - w) / residual
    if not (0.0 < b < 1.0 and 0.0 <= a <= 0.5):
        return None
    # Feasibility condition for the underlying nearest-neighbour search.
    if b >= 1.0 - H(a / 2.0) + tol:
        return None

    r = 2.0 * b / 3.0
    if not (0.0 < r < 1.0):
        return None
    alpha = Hinv(1.0 - r)
    beta = Hinv(1.0 - 3.0 * r / 4.0)
    gamma = a

    p8 = [
        0.5 - (alpha + beta + gamma) / 4.0,
        (beta + gamma - alpha) / 4.0,
        (gamma + alpha - beta) / 4.0,
        (alpha + beta - gamma) / 4.0,
        (alpha + beta - gamma) / 4.0,
        (gamma + alpha - beta) / 4.0,
        (beta + gamma - alpha) / 4.0,
        0.5 - (alpha + beta + gamma) / 4.0,
    ]
    p4 = [
        (1.0 - gamma) / 2.0,
        gamma / 2.0,
        gamma / 2.0,
        (1.0 - gamma) / 2.0,
    ]
    if min(p8) < -tol or abs(sum(p8) - 1.0) > 1e-8:
        return None

    qnn = residual * (1.0 - entropy_vector(p8) + entropy_vector(p4))
    qss = 0.75 * ext
    psucc_inverse = (
        H(omega)
        - (R + ext) * H(w / (R + ext))
        - residual * H((omega - w) / residual)
    )
    time_exp = 0.5 * psucc_inverse + (ext - r1) + max(qss, qnn)
    memory_exp = max(0.5 * ext, qnn)

    return {
        "time_exp": time_exp,
        "memory_exp": memory_exp,
        "ext": ext,
        "w": w,
        "w1": w1,
        "u": u,
        "r1": r1,
        "qss_exp": qss,
        "qnn_exp": qnn,
        "psucc_inverse_exp": psucc_inverse,
        "list_density_b": b,
        "nn_distance_a": a,
        "r": r,
    }


def optimize_lwp(R: float, seed: int = 17) -> tuple[float, np.ndarray, dict]:
    """Full three-variable search over (ext, w, u)."""
    omega = Hinv(1.0 - R)

    def objective(z):
        point = lwp_point(R, float(z[0]), float(z[1]), float(z[2]))
        return 10.0 if point is None else float(point["time_exp"])

    res = differential_evolution(
        objective,
        [(1e-6, 1.0 - R - 1e-6), (0.0, omega), (0.0, 1.0)],
        seed=seed,
        popsize=20,
        maxiter=1400,
        tol=1e-10,
        polish=True,
        updating="immediate",
    )
    point = lwp_point(R, *map(float, res.x))
    if point is None:
        raise RuntimeError(f"No feasible LWP point found for R={R}")
    return float(res.fun), np.asarray(res.x), point


def optimize_lwp_active(R: float, seed: int = 13) -> tuple[float, np.ndarray, dict]:
    """Fast two-variable re-optimization on the r1=ext boundary (u=1)."""
    omega = Hinv(1.0 - R)

    def objective(z):
        point = lwp_point(R, float(z[0]), float(z[1]), 1.0)
        return 10.0 if point is None else float(point["time_exp"])

    res = differential_evolution(
        objective,
        [(1e-6, 1.0 - R - 1e-6), (0.0, omega)],
        seed=seed,
        popsize=20,
        maxiter=2200,
        tol=1e-10,
        polish=True,
    )
    point = lwp_point(R, float(res.x[0]), float(res.x[1]), 1.0)
    if point is None:
        raise RuntimeError(f"No feasible LWP active point found for R={R}")
    return float(res.fun), np.asarray(res.x), point


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    rates = [(2, 0.5), (3, 2/3), (4, 0.75), (6, 5/6), (8, 0.875)]
    rows = []
    for ell, R in rates:
        omega = Hinv(1.0 - R)
        pr = prange_grover_exponent(R)
        kt, kt_params = optimize_kt(R)
        lwp, lwp_params, lwp_data = optimize_lwp(R)
        rows.append({
            "ell": ell,
            "rate_R": R,
            "GV_weight": omega,
            "GroverPrange_time_exponent": pr,
            "KT_MMTQW_exponent": kt,
            "KT_lambda": float(kt_params[0]),
            "KT_pi": float(kt_params[1]),
            "LWP_time_exponent_derived": lwp,
            "LWP_memory_exponent": lwp_data["memory_exp"],
            "LWP_extension": lwp_data["ext"],
            "LWP_w": lwp_data["w"],
            "LWP_w1": lwp_data["w1"],
            "LWP_r1": lwp_data["r1"],
            "LWP_QSS_exponent": lwp_data["qss_exp"],
            "LWP_QNN_exponent": lwp_data["qnn_exp"],
        })
    write_csv(Path("rate_optimizer_results_reproduced.csv"), rows)
    for row in rows:
        print(row)


if __name__ == "__main__":
    main()
