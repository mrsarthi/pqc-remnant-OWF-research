# L2-0 — Petri-Net / CRN Structural Red-Team Audit
Date: 2026-12-28

## Status

**Decision: L2 remains alive, but the first naive families are rejected as cryptographic foundations.**

This is the first active L2 experiment. It intentionally tests structural weaknesses before any parameter search or signature design.

## Exact experiment model

The inversion game is:

- Public initial marking M0.
- Public reaction vectors / Petri transitions.
- A hidden firing sequence of length T.
- Every selected transition must be enabled.
- Public output is the final marking MT.
- The attacker may return **any** valid firing sequence producing MT.

No claim is made that this is already a cryptographic primitive.

Three families were screened.

### Family A — Conservative token-routing Petri net

- m = 8 places.
- k = 4 indistinguishable tokens.
- Every transition moves one token from place i to a distinct place j.
- Initial marking: (4,0,0,0,0,0,0,0).
- All 56 directed moves are public.

The total token count is invariant:

sum_i M_i = 4.

The entire unconstrained marking space therefore contains exactly

C(m+k-1,k) = C(11,4) = 330

states.

Exact forward reachability from the chosen initial marking produced:

| depth | reachable markings |
|---:|---:|
| 0 | 1 |
| 1 | 7 |
| 2 | 36 |
| 3 | 120 |
| 4 | 330 |
| 5+ | 330 |

Thus the number of reachable states saturates at 330 after four steps even though the number of possible firing histories continues to grow exponentially with T.

**Conclusion: REJECTED as a standalone hardness mechanism.**

The state-space bound and conservation law make this family a direct finite-state compression target.

### Family B — Boolean toggle reaction system

State is an m-bit marking with m = 20.

Each reaction toggles one bit. The public output is the final bit vector.

For initial state 0^20 and target with ones at positions {1,5,7,13,19}, a valid length-T history exists exactly when:

- T >= 5, and
- T has the same parity as 5.

A length-101 valid history was constructed directly by toggling the five differing bits once and padding with 48 cancelling pairs.

This is an exact algebraic inversion rule, not a search result.

**Conclusion: DISPROVEN as a hardness mechanism.**

The endpoint is determined by parity of reaction counts over GF(2).

### Family C — Dense reversible, non-conservative bounded reactions

This family was designed to remove the most obvious total-token invariant.

Parameters:

- m = 8 species/places.
- Capacity per species = 3.
- 32 reversible reaction pairs, hence 64 public directed transitions.
- Each pair has the form

  e_i -> e_j + e_k

  together with its reverse

  e_j + e_k -> e_i.

- Initial state: (1,1,1,1,1,1,1,1).
- Exact-length forward enumeration through T = 12.

The stoichiometric matrix had full rank 8, so there was **no nonzero linear conservation law** in the tested system.

Reachable-state counts were:

| T | reachable states |
|---:|---:|
| 0 | 1 |
| 1 | 60 |
| 2 | 1,083 |
| 3 | 6,244 |
| 4 | 14,404 |
| 5 | 21,233 |
| 6 | 25,964 |
| 7 | 29,019 |
| 8 | 30,851 |
| 9 | 31,884 |
| 10 | 32,406 |
| 11 | 32,640 |
| 12 | 32,730 |

The full bounded marking space has

4^8 = 65,536

states.

For T = 12, the number of valid firing histories was approximately

2^62.93,

while only 32,730 distinct final states were reachable, approximately

2^15.0.

The average number of valid histories per reachable final state was therefore about

2^47.9.

This is a direct demonstration of severe history-to-state compression in this small reversible CRN.

A six-step meet-in-the-middle screen for a sampled reachable target found a large midpoint intersection:

- forward midpoint states: 25,964;
- reverse midpoint states: 27,695;
- intersection: 23,403.

This is not a cryptanalytic break at meaningful dimensions, but it demonstrates that the reversible bounded system naturally admits state-space and bidirectional search attacks.

**Conclusion: NOT KILLED YET, BUT THE NAIVE FINITE-STATE MODEL HAS NO EVIDENCE OF SEQUENTIAL HARDNESS.**

The full-rank stoichiometric matrix is not enough. Removing linear invariants does not prevent state compression or bidirectional reachability.

## Mathematical observation

For any bounded Petri/CRN model whose public state is the complete marking, the process is a finite directed graph on the reachable markings.

If the transition graph has S states, exact-length reachability can be represented as repeated Boolean adjacency powering. This removes any dependence on T that is merely due to repeating the same public transition graph, although the resulting dependence on S can itself be enormous.

Therefore the relevant question is not:

> "Can T be made large?"

It is:

> "Can the state-space size and transition structure create a reconstruction problem that remains hard when measured in the natural security parameter, without exposing a compact dynamic program, algebraic invariant, decomposition, or fast-forwarding representation?"

This distinction is central for all subsequent L2 work.

## Immediate decisions

1. **Reject Family A** as a security foundation.
2. **Reject Family B** as a security foundation.
3. **Keep Family C only as a baseline control** for future experiments.
4. Do not interpret the exponential number of histories as security.
5. Do not use a bounded finite-state model to claim T-sequentiality merely because naive forward simulation takes T steps.
6. Next candidates must introduce a reason why the reachable-state representation itself is computationally difficult, not merely large.

## Next L2 experiment

The next experiment should compare three increasingly structured systems:

1. random bounded CRNs with full-rank stoichiometric matrices;
2. state-dependent guarded reactions;
3. reaction systems with a deliberately hidden history-dependent state component.

For each, test:

- exact invariant extraction;
- connected-component structure;
- reversible-cycle structure;
- commutation classes;
- state-space saturation;
- forward/reverse BFS;
- meet-in-the-middle;
- algebraic reaction-count elimination;
- dependency graph/treewidth;
- any-valid-preimage recovery.

Only a family that survives these attacks should receive larger-scale or quantum analysis.

## Evidence classification

- Family A conservation/state-space result: **PROVEN for the specified model**.
- Family B parity inversion: **PROVEN for the specified model**.
- Family C full stoichiometric rank: **EXPERIMENTALLY TESTED for the specified instance**.
- Family C state/history compression: **EXPERIMENTALLY TESTED for the specified instance**.
- General finite-state fast-forwarding observation: **MATHEMATICAL STRUCTURAL OBSERVATION; exact complexity depends on S and representation**.
- L2 quantum security: **NOT TESTED YET**.

## Reproducibility

The numerical experiment was executed with deterministic seeds:

- Family C m=8 seed = 1008.
- Reaction construction: 32 random reversible reaction pairs.
- Capacity = 3.
- T = 12.

Raw exploratory computation was performed locally; this report records the durable results rather than treating the exploratory notebook as a cryptographic implementation.
