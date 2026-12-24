# Hidden hyperedge grouping — research candidate

## Motivation

Drewes' HRG literature states that for order k>2, replacing every k-hyperedge of a k-connected k-hypergraph by a k-clique preserves connectivity but loses the information about which resulting ordinary edges belonged together. That lost grouping is identified as the reason the corresponding non-uniform parsing problem becomes NP-complete.

This is unusually close to the research goal: a simple forward transformation deliberately destroys grouping structure, while recovering a valid hidden grouping may be computationally difficult.

## Candidate function

Let H be a simple 3-uniform hypergraph:

\[
H=(V,E_H),\qquad E_H\subseteq {V\choose 3}.
\]

Define the clique-shadow function:

\[
\boxed{\Phi(H)=G}
\]

with

\[
V(G)=V,
\]

\[
E(G)=\bigcup_{e\in E_H}{e\choose 2}.
\]

Each hidden triple

\[
\{a,b,c\}
\]

becomes the visible triangle

\[
\{ab,ac,bc\}.
\]

Forward cost is linear in the number of hyperedges, apart from output representation costs.

## Inverse problem

Given only G, find any hypergraph H' such that

\[
\Phi(H')=G.
\]

For a simple 3-uniform H' whose triples partition E(G), this is exactly triangle edge-decomposition:

\[
E(G)=T_1\uplus T_2\uplus\cdots\uplus T_m
\]

where each T_i is a triangle.

Triangle decomposition is NP-complete in general. Therefore the inverse relation has a concrete established worst-case hardness mechanism.

## Critical distinction

Worst-case NP-completeness is not cryptographic one-wayness.

We still need to determine whether a natural forward-generated distribution over H produces G instances that remain hard to invert on average.

## First sampling family

Use random-greedy simple linear 3-uniform H:

- n labelled vertices.
- m = n*d/3 hyperedges.
- No pair of vertices may appear in more than one hyperedge.
- Each sampled triple is accepted if it respects the pair constraint.

The sampler is not claimed uniform.

Because H is linear, its shadow has exactly 3m distinct edges and is 2d-regular.

## Attacks used

### A. Random greedy

Repeatedly choose an uncovered graph edge, choose a random triangle containing it whose three edges are still uncovered, and restart on failure.

### B. Exact-cover search

Variables = candidate triangles.

Constraints = each graph edge is covered exactly once.

Branch on an uncovered edge having the fewest currently viable triangles.

### C. MILP

Binary variable for each candidate triangle.

For every graph edge e:

\[
\sum_{T\ni e}x_T=1.
\]

Solved using SciPy/HiGHS as an independent generic optimization attack.

## Results

Stored raw data:

- `data/shadow_decomposition_results.csv`
- `data/shadow_milp_attack_results.csv`

Low-density controls (d=3, d=6) were solved extremely quickly by exact cover and by MILP.

At d=9 and d=12, many finite samples defeated the exact-cover solver within 0.5 s, and the MILP cross-check timed out at 2 s on the saved pilot instances. Random-greedy found no solution in the stored d=9/d=12 batch under the configured 50-trial budget per sample.

This is the first concrete positive signal for the hidden-grouping mechanism in this research direction.

## What is NOT established

- No asymptotic lower bound.
- No proof that the sampled distribution is hard on average.
- No proof that d=9 or d=12 is an asymptotic hard phase.
- No proof of a new one-way function.
- No post-quantum analysis.
- No claim that this is a cryptographically suitable representation yet.

## Next discriminating experiment

Do not just increase n.

First map the density/degree phase with better-controlled samplers and multiple independent attacks. The main question is whether a parameter window exists where:

\[
T_{forward}(n)=poly(n)
\]

while generic decomposition algorithms show sustained super-polynomial-looking scaling, without the output becoming so dense that known polynomial triangle-decomposition results apply or so sparse that planted triangles become locally forced.

Only if that phase survives should it be connected back to a fixed HRG / rewriting grammar.
