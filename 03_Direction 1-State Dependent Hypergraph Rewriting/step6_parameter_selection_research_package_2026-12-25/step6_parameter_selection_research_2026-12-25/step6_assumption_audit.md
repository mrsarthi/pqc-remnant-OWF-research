# Step 6 — Assumption and applicability audit

## What the 0.058326 exponent does and does not say

It is an asymptotic complexity estimate for a quantum full-distance information-set-decoding/codeword-search algorithm in random binary linear codes. In the ell=2 reduction, A mod 2 gives an n x 2n matrix, so its kernel is a rate-1/2 binary code of length N=k=2n. The estimate maps to 0.058326*k bits.

It is **not**:
- a lower bound on codeword search;
- a finite-size concrete security estimate;
- a bound for arbitrary ell;
- automatically an estimate for the d1 coset distance;
- a complete attack on mod-4 MQ inversion;
- an attack on F_A^T endpoint computation.

## Why k=256 is not a 128-bit answer to every attack

k=256 reaches a 128-bit Grover preimage-search yardstick, but the low-weight kernel-vector search estimate at ell=2 is only 0.058326*256 = 14.93 bits. This does not mean F_A is broken in 2^15 work. It means that this structural subproblem is cheap at that small size and must not be ignored in parameter screening.

## 2026 ISD update

Progressive sieving-ISD (ePrint 2026/633) reports concrete classical improvements for code-based schemes. We have not shown that it applies to the precise minimum-distance kernel-vector or coset problems in this construction, nor derived a quantum analogue. A Step 6 finalization must test that applicability rather than simply extrapolating the 2025 exponent.

## Seed-expanded matrix caveat

A 256-bit seed expanded through SHAKE256 gives a compact pseudorandom matrix description, not a uniformly random matrix in the information-theoretic sense. Any theorem proved for uniform A needs a hybrid argument replacing uniform A with PRG output, under an explicit quantum-PRG/XOF security assumption. Public seed release before x makes the matrix fixed and allows Model A preprocessing.

## No final security claim

The sequentiality assumption itself is fine-grained and not reduced to ordinary LWE/SIS. Parameter values can make known structural attacks expensive, but cannot turn an unproven assumption into a theorem. Step 6 remains open until concrete finite-size attack costs, T-latency and full distribution/protocol rules are settled.
