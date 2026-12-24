# Functional-Graph Iteration Audit

Date: 2026-12-24
Target: exact-binary lattice map

F_A(x) = -A G^{-1}(x) mod q, q=2^ell, k=n ell.

## Executive result

A new structural experiment shows that for distinct inputs x != x', a uniformly random A satisfies

Pr_A[F_A(x)=F_A(x')] = q^{-n} = 2^{-k}.

This is exact: the binary difference vector G^{-1}(x)-G^{-1}(x') has at least one coefficient equal to +/-1, so each output row contains a uniformly random coefficient with unit multiplier.

Therefore the expected number of colliding unordered input pairs is exactly

(2^k - 1)/2.

Small functional-graph experiments further show that the resulting maps behave, at least under the tested statistics, much like random many-to-one mappings. For k=16 (state space 65536), nine sampled matrices had mean one-step image ratio 0.6293, versus 1-e^{-1}=0.6321 for a truly random mapping. Tail lengths and cycle statistics were also of the same general scale as random mappings.

This does NOT prove the lattice map is a random function and does NOT prove security. It identifies a useful structural heuristic: the candidate does not appear to collapse rapidly to a tiny set after a few iterations; instead it looks like a large functional graph with random-mapping-like collision behavior.

## Why this matters

The earlier partial-sum lift cannot be used as a reversible state transition because F_A is generally non-injective. The functional-graph result makes that many-to-one behavior explicit.

The next quantum-preprocessing question is therefore not whether we can maintain a fixed-width reversible copy of F_A^t(x), but whether a history-preserving computation of the iteration can be compressed into sublinear online depth.

For a true random mapping on a domain of size N, typical functional-graph tail/cycle lengths are Theta(sqrt(N)); known random-mapping statistics give expected tail and cycle length sqrt(pi N / 8) for a random starting point. This is only a comparison model, not a theorem about F_A.

## Tested k=16 settings

State space N = 65536. Nine matrices were tested across three parameterizations with n*ell=16:

- (n,ell)=(4,4): 3 matrices
- (n,ell)=(2,8): 3 matrices
- (n,ell)=(8,2): 3 matrices

One-step image ratios:

0.6555, 0.6400, 0.6178, 0.6266, 0.6540, 0.6205, 0.6290, 0.6343, 0.5858

Mean: 0.6293.

The maps also produced long functional-graph tails/cycles rather than immediate convergence to a fixed point. Observed maximum tail lengths ranged from 223 to 607 across these nine instances.

## Current classification

- Exact pair-collision probability: PROVEN.
- Expected number of colliding input pairs: PROVEN.
- Random-mapping-like one-step image ratio: EXPERIMENTALLY SUPPORTED / HEURISTIC.
- Random-mapping-like functional-graph statistics: EXPERIMENTALLY SUPPORTED / HEURISTIC.
- Rapid polynomial-time collapse of F_A^T: NOT OBSERVED in tested instances.
- Generic o(T) quantum computation: UNRESOLVED.

## Next experiment

Scale the functional-graph campaign and compare F_A directly against matched random mappings for the same state size. Measure:

1. image-size ratio after t iterations;
2. maximum and typical tail lengths;
3. cycle lengths;
4. number and size of components;
5. preimage multiplicity distribution;
6. whether these statistics converge toward random-mapping predictions as k grows.

If the family remains random-mapping-like, investigate whether any known pointer-jumping / table-precomputation shortcut requires exponential advice in N=2^k. This would not prove quantum sequentiality, but it could replace the current vague cascade search with a sharper complexity question.

Do not treat the random-mapping comparison as a security proof.
