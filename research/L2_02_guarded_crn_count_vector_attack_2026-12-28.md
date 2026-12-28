# L2-2 — Guarded CRN Count-Vector Attack
Date: 2026-12-28

## Status

**The guarded family does not hide reaction counts; the endpoint collapses a trillion-scale history space to a tiny count-vector candidate set.**

This experiment directly tests the proposed next L2 idea: state-dependent guards as a possible source of reconstruction hardness.

## Instance

- 6 species.
- 12 public reactions.
- Reaction vectors are e_i -> e_j + e_k.
- Capacity per species = 5.
- Public state-dependent guards of the form guard_i(M).
- Initial marking: (1,1,1,1,1,1).
- Target: (5,5,3,3,5,5).
- Hidden history length: T=20.
- Stoichiometric matrix rank: 6.
- Reaction-count nullity: 12-6 = 6.

A valid 20-step guarded history was sampled:

9, 4, 4, 9, 10, 2, 1, 0, 0, 4, 8, 4, 0, 0, 10, 10, 10, 4, 10, 8

## Direct history multiplicity

Exact dynamic programming over reachable markings found:

- 109 reachable states at depth 20.
- 1,101,431,896,507 valid histories reaching the target.
- log2 of target-history count ≈ 40.00.

Thus the target has about 2^40 valid histories in this small model.

## Count-vector elimination

Every valid history satisfies:

M_T - M_0 = S c

and also:

sum_i c_i = T.

Because S has rank 6 and there are 12 reactions, the endpoint equations leave a 6-dimensional linear count space before nonnegativity and the fixed-length constraint.

Enumerating nonnegative integer count vectors satisfying both the endpoint equation and T=20 produced exactly **15** candidate reaction-count vectors.

All 15 were schedulable under the public state-dependent guards, meaning each had at least one valid order reaching the target.

Therefore the attack reduces:

- from approximately 2^40 valid histories;
- to exactly 15 aggregate reaction-count candidates;
- followed by a constrained scheduling problem.

This is an enormous compression before any sophisticated search.

## Interpretation

The guards did create a genuine scheduling constraint, but they did not create hidden aggregate state.

The public endpoint still leaks the linear stoichiometric relation.

The attacker's natural workflow is:

1. solve the integer count-vector equation;
2. enumerate the small number of feasible count vectors;
3. schedule one of those vectors under the public guards.

The result does not prove that every guarded Petri net is easy. It proves that **guarded enabling alone is not sufficient to hide reaction counts**.

## Decision

**The tested guarded family is rejected as a cryptographic foundation.**

A future L2 family must prevent the endpoint from exposing a low-dimensional reaction-count equation, or must make the remaining count-vector problem itself the explicit hard problem.

Simply adding public state-dependent guards is not enough.

## Next experiment

The next candidate should deliberately break the plain stoichiometric endpoint model. Options to test separately:

1. reactions whose public output includes a nonlinear state-dependent commitment;
2. history-carrying state where the endpoint commits to ordering rather than only aggregate counts;
3. noncommutative transformations where composition order survives in the public state;
4. bounded systems where the state itself is exponentially large in the compact description and no low-dimensional count equation exists.

For each, immediately attack the resulting endpoint with algebraic elimination, collision search, bidirectional search, and any-valid-preimage recovery.

## Evidence classification

- M_T = M_0 + S c: **PROVEN for fixed-vector reaction systems**.
- 15 endpoint-compatible count vectors: **EXPERIMENTALLY TESTED**.
- All 15 schedulable: **EXPERIMENTALLY TESTED**.
- Approximately 2^40 valid target histories: **EXPERIMENTALLY TESTED**.
- General claim that all guarded CRNs are easy: **NOT ESTABLISHED**.
