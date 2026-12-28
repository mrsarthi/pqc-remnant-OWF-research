# L3 Research Plan — Causal Sets / Partial-Order History Reconstruction — 2026-12-28

## Mission

Determine whether a compact causal structure can make **any-valid-history reconstruction** hard enough to support an independent cryptographic primitive.

The research must not confuse:
- many histories with hard search;
- #P-hard counting with search hardness;
- hidden original history with hard recovery of any valid history.

## Exact problem

A generator creates a hidden event history pi=(e_1,...,e_T). The published output is a compact causal structure C, normally a DAG/partial order induced by the generator.

The attacker receives C and must output any valid generating history, not necessarily the original pi.

Primary question:

Given C, can an attacker efficiently find any linear extension or valid generating history?

## Stage L3-0 — Canonical extension attack

Generate causal DAGs from hidden histories.

Immediately test:
- Kahn-style topological sorting;
- lexicographically smallest extension;
- deterministic greedy rules;
- local priority rules;
- reverse/top-down greedy reconstruction.

If a simple canonical extension is always valid, kill the family.

## Stage L3-1 — Closure/reduction attack

For each instance:
- publish or derive transitive closure;
- compute transitive reduction;
- compare representation sizes;
- measure whether reduction exposes the generating structure.

Test whether closure information uniquely determines a small causal skeleton.

## Stage L3-2 — Structural parameters

Measure:
- width;
- height;
- treewidth;
- pathwidth;
- poset dimension;
- number of minimal/maximal elements;
- separator sizes.

Test whether reconstruction becomes easy for natural parameter regimes.

## Stage L3-3 — Decomposition

Test:
- disconnected components;
- series-parallel decomposition;
- modular decomposition;
- interval-order structure;
- independent causal regions;
- repeated subposets.

Any factorization that lets the attacker reconstruct histories independently is a major negative result.

## Stage L3-4 — Symmetry

Compute automorphism groups for small instances.

Distinguish:
- many extensions caused by genuine uncertainty;
- many extensions caused only by swapping equivalent events.

Symmetry-generated multiplicity is not hardness.

## Stage L3-5 — Hidden-history versus any-history

For each generated instance:
1. record the original hidden history;
2. discard it;
3. find an arbitrary valid extension;
4. compare the cost to recovering the original.

The cryptographic problem is the third step, not the fourth.

If arbitrary extension is easy while original recovery is difficult, the construction fails the any-valid-preimage requirement.

## Stage L3-6 — MITM / separator reconstruction

Split events into layers or separators.

Search partial extensions from both sides.

Measure:
- midpoint frontier size;
- collision rate;
- memory;
- time;
- scaling with width and separator size.

## Stage L3-7 — Algebraic encoding

Encode precedence constraints as:
- Boolean variables;
- permutation variables;
- rank variables;
- integer order variables.

Attack with:
- elimination;
- SAT;
- CSP;
- ILP;
- Gröbner/Macaulay only if the encoding is genuinely competitive.

Do not infer hardness from a large algebraic formulation alone.

## Stage L3-8 — Quantum audit

Only after classical attacks survive:
- Grover over candidate extensions;
- quantum walks over the extension graph;
- quantum sampling of linear extensions;
- quantum exploitation of width/treewidth structure.

Do not report square-root search as a security level.

## Kill criteria

Kill an L3 family if any natural construction admits:
- a general greedy/canonical extension;
- compact inverse representation;
- decomposition into easy subproblems;
- bounded-width/treewidth algorithm at the intended parameters;
- practical MITM;
- efficient SAT/CSP/ILP reconstruction;
- a large extension count that nevertheless gives trivial any-valid search.

## Success criteria

Continue only if:
1. any-valid reconstruction remains hard after the above attacks;
2. the instance distribution is precise and reproducible;
3. the compact representation genuinely compresses a much larger causal object;
4. no obvious parameterized shortcut dominates;
5. there is a plausible average-case hardness basis;
6. the hardness is intrinsic to the causal/partial-order mechanism rather than an imported cryptographic primitive.

## First experiment

Use small hidden histories with tunable:
- event count T;
- width;
- edge density;
- local causal radius;
- number of equivalent events.

Publish the transitive closure.

For every instance:
- run canonical topological sorting;
- compute transitive reduction;
- enumerate all linear extensions when feasible;
- measure arbitrary-extension search cost;
- measure original-history recovery separately;
- test MITM at natural separators.

The first objective is to find a fast general reconstruction algorithm and kill L3 if one exists.

## Research decision gate

L3 is not promoted to a cryptographic candidate until the search problem itself survives this structural red-team.

Only after that should we investigate:
- one-way functions;
- time-locks;
- signature compilation;
- quantum security.
