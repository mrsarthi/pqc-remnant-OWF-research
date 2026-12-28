# L2-1 — Reaction-Count Elimination and Guarded-Dynamics Audit
Date: 2026-12-28

## Status

**Structural attack found against ordinary CRN/Petri-net history reconstruction.**

The endpoint of an ordinary reaction system depends on the net reaction counts, not the order in which those reactions fired. This makes reaction-count elimination a mandatory first attack for L2.

## Experiment

A small reversible CRN was generated with:

- 6 species.
- 12 directed reactions arranged as 6 reversible pairs.
- Initial marking (1,1,1,1,1,1).
- Reaction vectors of the form e_i -> e_j + e_k and their reverses.
- A valid length-10 firing sequence was sampled.

The stoichiometric matrix S had rank 6.

The sampled sequence was:

0, 10, 4, 1, 1, 7, 4, 10, 6, 2

and produced target marking:

(1,2,1,1,3,0).

The reaction-count vector was:

- reaction 0: 1
- reaction 1: 2
- reaction 2: 1
- reaction 4: 2
- reaction 6: 1
- reaction 7: 1
- reaction 10: 2

and zero for the other reactions.

The exact endpoint identity

M_T - M_0 = S c

was verified.

The sampled sequence had 453,600 unique permutations, of which 33,656 remained valid under the Petri enabling/capacity constraints and reached the same target.

Thus the same endpoint admitted many different firing histories even in a tiny instance.

## Structural consequence

For any ordinary CRN/Petri-net system with fixed reaction vectors,

M_T = M_0 + S c,

where c is the vector of reaction firing counts.

The ordering of reactions disappears from this equation.

Therefore:

1. The final marking cannot by itself encode the exact firing order.
2. If S has full column rank, reaction counts may be recovered directly from the endpoint by linear algebra.
3. If S has more reactions than species/rank, the attacker instead faces an integer-feasibility/count-vector problem.
4. State-dependent enabling conditions can restrict which orderings are valid, but they do not change the stoichiometric endpoint equation.
5. Any cryptographic construction relying on hidden order must therefore survive a count-vector attack before order reconstruction is considered.

This is not a universal polynomial-time attack on arbitrary Petri-net reachability. The difficulty of finding a count vector and scheduling it can still be nontrivial. The point is that reaction order is not protected by the final marking alone.

## Guarded-reaction implication

A state-dependent guard of the form

guard_i(M)

changes whether reaction i may fire at a particular marking. It does not change the algebraic identity

M_T - M_0 = S c.

Therefore guards can make scheduling harder without hiding the aggregate reaction counts.

This creates a precise next attack:

1. solve or constrain the count vector from the endpoint;
2. determine whether the count vector is unique or low-dimensional;
3. test whether a valid ordering can be reconstructed efficiently;
4. measure how much the guards actually add.

If the guard layer is the only source of hardness, then the security claim must rest on the complexity of that scheduling/reachability problem, not on CRN history itself.

## Decision

- **Ordinary reaction-order hiding: rejected as a standalone hardness mechanism.**
- **Reaction-count inversion: mandatory attack for every future L2 candidate.**
- **State-dependent guards: still open, but only as a constrained scheduling/reachability mechanism.**
- **No quantum analysis yet.**

## Next experiment

Construct a guarded reaction family where:

- the stoichiometric matrix has nontrivial nullity;
- the final endpoint leaves many possible count vectors;
- guards are state-dependent and publicly computable;
- there are no independent components;
- exhaustive search can still be performed at small dimensions.

Then compare:

A. direct history search;
B. count-vector solving followed by scheduling;
C. bidirectional state search;
D. commutation-class reduction.

The goal is to determine whether guards create a real reconstruction obstruction or merely obscure a count-vector solution.

## Evidence classification

- Endpoint equation M_T = M_0 + S c: **PROVEN for ordinary fixed-vector reaction systems**.
- Full-rank count recovery when S has full column rank: **PROVEN linear-algebra consequence**.
- 33,656 valid histories for the sampled target: **EXPERIMENTALLY TESTED**.
- Claim that guards alone provide cryptographic hardness: **UNRESOLVED**.
