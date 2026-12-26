# Step 6 — Staged Inversion Test (2026-12-26)

## Question

After solving the low output bit equation

`A0 b = y0 (mod 2)`,

we obtain an affine residual space of dimension

`d = k - n = n(ell-1)`

for full-row-rank `A0`.

The question is whether the remaining output bits can be solved **stage by stage** faster than direct Grover search over all `d` residual bits.

## 1. Exact staged structure

After the low bit is fixed, the first remaining output-bit layer is an `n`-equation Boolean system in `d=n(ell-1)` variables.

For this first higher bit:

- algebraic degree is at most 2;
- for `ell=2`, the system is square MQ (`n` equations in `n` variables);
- for `ell>2`, it is underdetermined (`n` equations in more than `n` variables).

The later output-bit layers have increasing degree, with the previously established bound

`deg(bit r) <= min(d, 2^r)`.

Thus the staged path is:

`linear low bit -> quadratic layer -> higher-degree layers`.

## 2. Candidate-space pruning experiment

For a target generated from a valid input, we exhaustively enumerated the residual affine space for small instances and counted candidates satisfying progressively more output bits.

The expected random-like count after cumulative low-bit width `r+1` is

`2^(k - n(r+1)) = 2^(n(ell-r-1))`.

Observed examples:

| n | ell | cumulative width | expected | observed mean | median |
|---:|---:|---:|---:|---:|---:|
| 2 | 3 | 2 | 4 | 5.07 | 4 |
| 2 | 3 | 3 | 1 | 2.17 | 2 |
| 3 | 3 | 2 | 8 | 9.30 | 8.5 |
| 3 | 3 | 3 | 1 | 2.00 | 2 |
| 2 | 4 | 2 | 16 | 16.80 | 16 |
| 2 | 4 | 3 | 4 | 5.10 | 5 |
| 2 | 4 | 4 | 1 | 1.73 | 1 |
| 3 | 4 | 2 | 64 | 65.87 | 64 |
| 3 | 4 | 3 | 8 | 8.80 | 8 |
| 3 | 4 | 4 | 1 | 1.87 | 2 |
| 2 | 5 | 2 | 64 | 64.00 | 64 |
| 2 | 5 | 3 | 16 | 16.13 | 16 |
| 2 | 5 | 4 | 4 | 4.53 | 4 |
| 2 | 5 | 5 | 1 | 1.67 | 2 |

Interpretation: each new output bit removes roughly `n` bits of candidate entropy. There is no observed early stage that collapses the candidate space far more aggressively than expected.

## 3. First-layer quadratic structure

The first higher-bit layer is not a generic random MQ system.

Its quadratic polars are generated from the same public `A0`, and the different equations are therefore correlated.

A useful diagnostic is the common radical

`R = intersection_i ker(Q_i)`

of the quadratic polar matrices.

Finite results:

| ell | n | d | structured mean radical | random mean radical |
|---:|---:|---:|---:|---:|
| 2 | 3 | 3 | 0.84 | 0.20 |
| 2 | 4 | 4 | 0.80 | 0.00 |
| 2 | 5 | 5 | 0.53 | 0.00 |
| 2 | 6 | 6 | 0.38 | 0.00 |
| 3 | 2 | 4 | 2.08 | 0.44 |
| 3 | 3 | 6 | 1.25 | 0.00 |
| 3 | 4 | 8 | 1.07 | 0.00 |
| 3 | 5 | 10 | 0.50 | 0.00 |
| 3 | 6 | 12 | 0.20 | 0.00 |
| 4 | 2 | 6 | 2.00 | 0.05 |
| 4 | 3 | 9 | 1.67 | 0.00 |
| 4 | 4 | 12 | 1.17 | 0.00 |

The structured family has substantially more common radical at tiny dimensions, but the average radical dimension decreases quickly with `n` in the tested ranges.

This is **finite experimental evidence only**, not an asymptotic theorem.

## 4. Can the common radical be eliminated cheaply?

Yes, mostly.

For a quadratic system, restriction to a common-radical direction is affine-linear. We measured the rank of those induced linear constraints.

| ell | n | mean radical dim | mean linear rank on radical | mean unconstrained radical dim |
|---:|---:|---:|---:|---:|
| 3 | 2 | 2.03 | 1.13 | 0.90 |
| 3 | 3 | 1.28 | 1.08 | 0.20 |
| 3 | 4 | 0.60 | 0.60 | 0.00 |
| 3 | 5 | 0.10 | 0.10 | 0.00 |
| 3 | 6 | 0.40 | 0.40 | 0.00 |
| 4 | 2 | 2.72 | 1.40 | 1.32 |
| 4 | 3 | 1.93 | 1.07 | 0.87 |
| 4 | 4 | 0.50 | 0.33 | 0.17 |

The small positive residual radical at tiny dimensions is not stable evidence of a scalable free-variable attack. In most tested larger cases, the radical coordinates are fully constrained by the linear part.

## 5. Square-restriction test

A natural staged hybrid is to fix `d-n` residual variables at random and leave an `n x n` quadratic system.

For an unstructured random square restriction, the number of solutions should be roughly Poisson with mean 1.

Observed root counts:

- `ell=3,n=3`: structured mean 1.09375; random control 0.93125.
- `ell=3,n=4`: structured mean 1.06875; random control 1.01875.

The structured family therefore does not show a dramatic finite-size excess of solutions or an obvious collapse of the square restriction.

## 6. Quantum staged-cost analysis

Direct Grover over the full residual space costs, up to polynomial factors,

`2^( n(ell-1) / 2 )`.

A speculative staged strategy would:

1. solve the first underdetermined quadratic layer;
2. prepare a coherent state over its solutions;
3. amplitude-amplify against the remaining layers.

If the first layer could be solved with a square-MQ subroutine at the Faugere-Horan-Kahrobaei-Kaplan-Kashefi-Perret exponent `0.462 n`, and if a coherent sampler for first-layer solutions were available at comparable cost, the resulting heuristic exponent would be

`0.462 n + (ell-2)n/2`.

Compared with direct Grover,

`(ell-1)n/2`,

this is only a `0.038 n` exponent improvement.

Examples:

| ell | direct Grover exponent / n | speculative staged exponent / n | nominal gain / n |
|---:|---:|---:|---:|
| 2 | 0.500 | 0.462 | 0.038 |
| 3 | 1.000 | 0.962 | 0.038 |
| 4 | 1.500 | 1.462 | 0.038 |
| 5 | 2.000 | 1.962 | 0.038 |
| 6 | 2.500 | 2.462 | 0.038 |
| 8 | 3.500 | 3.462 | 0.038 |

This is **not an established attack**. The missing component is a coherent, reusable state-preparation/sampling procedure over the exponentially many solutions of the underdetermined first-stage system.

A classical stage-1 solver followed by classical sampling is worse: the remaining full-output constraints accept only about a `2^{-n(ell-2)}` fraction of first-stage solutions under the random-like hypothesis.

## 7. Relevance of the 2026 quantum-MQ advantage result

Briaud, Dinur, Ghosal, Jain, Lou and Sahai (SODA 2026) give an expected polynomial-time quantum algorithm for **specific underdetermined polynomial distributions** over `F2`. Their theorem requires the polynomial distributions to have strong symmetry properties including shift invariance and 2-wise independence, with independent polynomial samples. Their construction is not a generic solver for every underdetermined MQ family.

Our first-stage equations are generated from a common `A0`, so the polynomial equations are correlated rather than independently sampled from separate polynomial distributions. In addition, the tested quadratic parts exhibit an unusually large common-radical probability compared with independent random quadratic controls.

Therefore we have **no justification to apply the SODA-2026 polynomial-time algorithm to our first stage**.

This is a critical unresolved question, not a proven exclusion: we should not claim that our distribution mathematically violates every possible instantiation of the theorem until a formal distribution-level proof is written.

## 8. Security interpretation

The staged inversion test does **not** currently produce a concrete break.

What it establishes:

- the low-bit stage is linear and leaves `n(ell-1)` residual bits;
- the first higher-bit stage is quadratic;
- subsequent stages prune approximately `n` bits each in small exhaustive experiments;
- no large scalable common-radical subspace has appeared;
- straightforward square-restriction hybrids behave roughly like random controls;
- the obvious staged quantum improvement is at most a speculative constant-exponent gain of about `0.038 n` if strong extra assumptions are granted.

## Status

**STAGED INVERSION: NO CONCRETE BREAK FOUND**

Evidence:

- candidate-count pruning: **EXPERIMENTALLY SUPPORTED**
- common-radical finite structure: **EXPERIMENTALLY SUPPORTED**
- radical linear eliminability: **EXPERIMENTALLY SUPPORTED**
- exact degree-2 first layer: **PROVEN**
- speculative coherent staged exponent: **PLAUSIBLE / CONDITIONAL**
- polynomial-time quantum underdetermined-MQ attack applicability: **UNRESOLVED**
- complete one-step inversion faster than the existing Grover/MQ screens: **UNRESOLVED**

## Next Step 6 target

The best remaining target is to formalize the first-stage polynomial distribution itself:

1. derive its coefficient distribution from `A0,A1` and the chosen kernel basis;
2. test/attempt to prove or disprove 2-wise independence and shift invariance;
3. determine whether a custom joint solver can exploit the shared `A0` correlation;
4. only then decide whether the `ell>=3` families offer any real advantage over `ell=2`.

No parameter set should be frozen yet.

## Key literature

- Faugere et al., *Fast Quantum Algorithm for Solving Multivariate Quadratic Equations*, ePrint 2017/1236. The square MQ result is conditional on strong semi-regularity; theorem 7 gives the 0.462 exponent for 0.17-strong semi-regular systems.
- Briaud et al., *Quantum Advantage via Solving Multivariate Polynomials*, SODA 2026. Gives polynomial-time quantum solving for specific underdetermined polynomial distributions satisfying strong structural assumptions; not a generic underdetermined-MQ solver.

## Reproducibility

All experiments in this batch use recorded RNG seed `20261226`. The earlier erroneous positive-sign endpoint experiment is not part of this batch.
