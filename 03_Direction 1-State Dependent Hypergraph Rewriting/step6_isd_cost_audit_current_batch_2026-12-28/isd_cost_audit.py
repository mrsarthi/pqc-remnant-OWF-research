#!/usr/bin/env python3
"""Reproduce the Section 61 concrete ISD screening calculations.

This is a research estimator, not a cryptographic implementation.
It models a random [N,K] binary code and treats the expected number
of weight-W codewords as a first-order multiplicity factor.
"""

import math

N, K, W = 640, 320, 75

def logC(n, k):
    if k < 0 or k > n:
        return float("-inf")
    return math.log2(math.comb(n, k))

logA = logC(N, W) - K
log_inv_overhead = -math.log2(math.prod(1 - 2**(-i) for i in range(1, K + 1)))

def stern():
    best = None
    for ell in range(N - K + 1):
        m = K + ell
        r = N - K - ell
        for p in range(0, min(W, m) + 1, 2):
            if W - p > r:
                continue
            logP = logC(m, p) + logC(r, W - p) - logC(N, W)
            L = logC(m // 2, p // 2)
            log_iter = max(L, 2 * L - ell)
            classical_fixed = log_iter - logP
            quantum_fixed = 0.5 * (-logP) + (2/3) * L
            classical_any = classical_fixed - logA
            quantum_any = quantum_fixed - 0.5 * logA
            row = (classical_any, quantum_any, ell, p,
                   classical_fixed, quantum_fixed, logP, L)
            if best is None or row[0] < best[0]:
                best = row
    return best

def mmt_best_nonzero():
    best = None
    for ell in range(N - K + 1):
        m = K + ell
        r = N - K - ell
        for p in range(2, min(W, m) + 1, 2):
            if W - p > r:
                continue
            L = logC(m // 2, p // 2)
            logR = logC(p, p // 2)
            floorR = math.floor(logR + 1e-12)
            logP = 2 * L + logC(r, W - p) - logC(N, W)
            log_iter = max(L, 2 * L - floorR,
                           4 * L - ell - 2 * floorR)
            classical_any = (log_iter - logP) - logA
            row = (classical_any, ell, p, log_iter - logP, logP, L, logR)
            if best is None or row[0] < best[0]:
                best = row
    return best

def bjmm_best_nonzero(max_eps=50):
    best = None
    for ell in range(N - K + 1):
        m = K + ell
        r = N - K - ell
        for p in range(4, min(W, m) + 1, 4):
            if W - p > r:
                continue
            base = math.comb(p, p // 2)
            for eps in range(1, max_eps + 1):
                t = p // 4 + eps
                if t > m // 2:
                    continue
                R = base * math.comb(m - eps, eps)
                logR = math.log2(R)
                floorR = math.floor(logR + 1e-12)
                L = logC(m // 2, t)
                logP = (2 * logC(m // 2, p // 2)
                        + logC(r, W - p) - logC(N, W))
                log_iter = max(L, 2 * L - floorR,
                               4 * L - eps - 2 * floorR)
                classical_any = (log_iter - logP) - logA
                row = (classical_any, ell, p, eps,
                       log_iter - logP, L, logR, logP)
                if best is None or row[0] < best[0]:
                    best = row
    return best

if __name__ == "__main__":
    print("log2 expected A_W:", logA)
    print("Prange fixed classical:", logC(N, W) - logC(N-K, W))
    print("Prange any classical:", logC(N, W) - logC(N-K, W) - logA)
    print("Prange fixed quantum:",
          0.5 * (logC(N, W) - logC(N-K, W)))
    print("Prange any quantum:",
          0.5 * (logC(N, W) - logC(N-K, W) - logA))
    print("Stern:", stern())
    print("MMT best nonzero:", mmt_best_nonzero())
    print("BJMM best nonzero:", bjmm_best_nonzero())
    print("invertibility overhead:", log_inv_overhead)
