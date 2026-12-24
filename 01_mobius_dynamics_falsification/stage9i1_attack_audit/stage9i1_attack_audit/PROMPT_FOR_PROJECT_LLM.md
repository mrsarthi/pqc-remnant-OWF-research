# Prompt: Verify and apply the Stage 9I.1 meet-in-the-middle audit

We have an independent Stage 9I.1 attack package. Before changing the project, inspect the actual Stage 9I source code and verify whether the attack's mathematical precondition holds.

Read these files first:
- `stage9i1_attack_report.md`
- `STAGE9I1_HANDOFF.md`
- `stage9i1_attack_results.json`
- `stage9i1_attack_audit.py`

## Core finding to verify

The independent reconstruction has two initial particles whose dynamics are independent. A particle's next state depends only on its own current state and public graph rules. The total final population is therefore:

```text
F({s1,s2}) = F1(s1) multiset-union F1(s2)
```

Any additive compact output has the form:

```text
f({s1,s2}) = g(s1) + g(s2)
```

This enables a meet-in-the-middle any-preimage attack: precompute the single-particle output for every possible one-particle input; for a target output, scan possible first components and look up the complementary second component.

For the independent reconstruction at `N=12`, `p=8`, `T=6`, each particle had `M=6,168` possible starting states; the ordered two-particle domain had `M^2=38,044,224` inputs. The attack used O(M) table entries and O(M) complement checks per target after precomputation. This is a square-root/meet-in-the-middle reduction, **not polynomial-time in the one-particle input bit length**.

## Required source-code audit

1. Identify the exact initial input and its distribution.
2. Identify the complete particle state and canonical encoding.
3. Inspect whether each particle is evolved independently.
4. Check every operation for cross-particle dependencies, including:
   - collision detection that changes another particle's state;
   - pairwise collision or interaction rules;
   - survivor ranking or population-wide pruning;
   - shared resource limits or global counters;
   - global normalization or population-dependent route choices;
   - duplicate merging that changes multiplicities or future behaviour.
5. Determine whether final outputs combine per-particle descendant outputs by multiset union or additive statistics.
6. State clearly whether the exact factorization applies. Do not assume it from naming such as “passive collisions”; inspect the code.

## If particles are independent

1. Implement the one-particle forward map using the project's exact state encoding and update order.
2. Precompute the one-particle output table for small/medium parameters.
3. Implement complement lookup for the full final population (multiset subtraction) and each additive compact output.
4. Return ANY valid initial population; original-state recovery is a separate benchmark.
5. Verify every candidate by calling the project's actual forward function and comparing the exact serialized observation.
6. Measure precomputation, per-query work, memory, and cost as a function of the formal security parameter.
7. Compare against exhaustive enumeration on small instances.

## If particles are coupled

1. Identify the precise terms that prevent factorization.
2. Determine whether the coupling is genuine or only an observation/encoding effect.
3. Do not modify the model to force the attack to work.
4. Design a separate attack based on the actual coupled transition function.
5. Continue to test any-preimage recovery, not only original-state recovery.

## Complexity and interpretation rules

- Distinguish O(M) from polynomial time in `log2(M)`.
- A meet-in-the-middle reduction from M² to M is a square-root attack; it does not automatically break an appropriately parameterized construction.
- Do not infer security from failed experiments.
- Do not claim Shor resistance or post-quantum security.
- Record input min-entropy, output size, forward evaluation cost and attack costs.
- Preserve the current Stage 9I baseline and write any modified experiment as a new version.

## Deliverable

Produce a short report with one of these outcomes:
- `FACTORIZATION CONFIRMED — MITM ATTACK APPLIES`
- `FACTORIZATION PARTIAL — SOME OUTPUTS/TRANSITIONS DECOMPOSE`
- `FACTORIZATION REFUTED — GENUINE CROSS-PARTICLE COUPLING`
- `UNRESOLVED — INSUFFICIENT SOURCE/TEST COVERAGE`

Include exact equations, code references, test cases, attack verification and complexity in the formal security parameter. Do not begin a new research stage after this audit unless explicitly instructed.
