# Learning syllabus for state-dependent hypergraph / causal rewriting

This is the focused mathematics list for a CS graduate. It deliberately skips foundational linear algebra, general data structures, and introductory graph theory.

## Priority 1 — needed to read and formalize the papers

### 1. Term rewriting systems

Study:
- terms and rewrite relations;
- one-step and multi-step reduction (`->` and `->*`);
- normal forms and normalisation;
- termination / strong normalisation;
- confluence and local confluence;
- Church–Rosser property;
- critical pairs and overlap analysis.

Why: gives the language for describing sequences of local transformation rules and determining when different rewrite orders agree.

### 2. Graph and hypergraph transformation systems

Study:
- typed and attributed graphs;
- graph/hypergraph morphisms;
- matches and subgraph embeddings;
- rewrite rules and direct derivations;
- graph grammars;
- dangling and identification conditions;
- derivation sequences and isomorphism classes.

Why: the objects being transformed are relational structures, not merely strings or vectors.

### 3. Double-pushout (DPO) rewriting

Study the span:

\[
L\xleftarrow{\ell}K\xrightarrow{r}R
\]

where `L` is the pattern removed, `K` is the preserved interface, and `R` is the replacement.

Learn:
- matches of `L` in a host graph;
- pushout complements;
- pushout construction;
- dangling condition;
- identification condition;
- application conditions;
- inverse rules and when direct derivations can be reversed.

Why: DPO is one standard formalism for local graph replacement and is useful for reading causal graph rewriting rigorously.

### 4. Adhesive categories — only the required slice

Learn just enough category theory to understand DPO results:
- objects, morphisms, composition;
- monomorphisms;
- pullbacks and pushouts;
- Van Kampen squares;
- adhesive categories and why they support well-behaved graph rewriting.

Do not begin with a broad category theory textbook; focus on how these constructions guarantee the existence and consistency of rewrites.

### 5. Non-confluent and concurrent rewriting

Study:
- competing applicable rules;
- critical overlaps and conflicts;
- joinability;
- independent rewrites;
- concurrency and sequential independence;
- asynchronous rule application;
- scheduling and causal constraints.

Why: causal rewriting explicitly allows asynchronous application, and non-confluence determines whether different histories remain distinguishable.

## Priority 2 — directly tied to the proposed direction

### 6. Reachability and coverability for graph rewriting

Study:
- graph reachability (`G0 ->* G1`);
- bounded versus unbounded derivations;
- decision versus search versions;
- existential versus universal reachability;
- complexity and undecidability boundaries;
- finite-state encodings versus unbounded graph growth.

Why: reconstruction from an output may be expressible as finding a predecessor or derivation history. We need to know exactly which problem is hard and under what restrictions.

### 7. Causal graphs and event structures

Study:
- directed acyclic dependency graphs;
- partial orders and event structures;
- causal past/future;
- concurrency versus causal dependence;
- local contexts and graph boundaries;
- composition and locality-preserving transformations.

Why: these are central to the causal graph rewriting paper.

### 8. Multiway rewriting systems

Study:
- multiway state-transition graphs;
- branching derivations;
- equivalence of histories;
- causal invariance / branch convergence;
- path multiplicity and reduction graphs.

Why: this links rewriting theory to the possibility of many derivations reaching the same final object. Remember that many histories do not automatically make finding one valid history hard.

### 9. Succinct encodings and computational complexity of rewrite systems

Study:
- explicit versus succinct graph encodings;
- polynomially bounded derivation length;
- complexity of matching and reachability;
- reductions to SAT/CSP and circuit problems;
- NP-hardness versus average-case hardness;
- undecidability and simulation results.

Why: it helps distinguish a genuinely useful reconstruction mechanism from a new representation of a known SAT/CSP/CA problem.

## Suggested order

1. Term rewriting systems.
2. Graph transformation systems and hypergraph matching.
3. DPO rewriting.
4. Adhesive categories (only DPO-relevant material).
5. Non-confluence, critical pairs, and concurrency.
6. Reachability / coverability complexity.
7. Causal graphs and event structures.
8. Multiway systems.
9. Succinct encodings and computational complexity.

## Suggested stopping rule

Do not try to master every theorem in these subjects. For each topic, aim to:

1. understand its definitions;
2. work through one nontrivial example;
3. understand the main theorem used by the causal graph paper;
4. identify what the theorem does **not** establish about inversion hardness.


## Priority 3 — additional mathematics required by the planted locked-CSP lead

These are not prerequisites for the causal-graph paper itself, but they are needed to understand the concrete inverse-search family we tested.

### 10. Factor graphs and random regular bipartite graphs
- variable nodes and constraint nodes; incidence matrices; regular degree sequences; configuration model; simple versus multi-edge factor graphs; local edge-switch Markov chains.

### 11. Locked constraint-satisfaction problems
- exact `R-in-K` constraints; lockedness; isolated solutions; balanced complement symmetry; solution Hamming geometry; planted versus unplanted ensembles.

### 12. Quiet planting and average-case distributions
- planting distributions; contiguity / asymptotic equivalence of planted and random ensembles; distributional bias; why a planted witness does not automatically make a hard instance.

### 13. Reconstruction on trees and belief propagation
- broadcasting on Galton–Watson trees; reconstruction thresholds; Kesten–Stigum threshold; BP fixed points; spinodal transitions; decimation and message passing.

### 14. First and second moment methods for random CSPs
- expected number of solutions; second-moment concentration; entropy density; satisfiability thresholds; overlaps between assignments.

### 15. Algebraic attacks on Boolean CSPs
- incidence matrices over `GF(2)`; affine linear systems; nullspaces; XOR consequences of exact-cardinality constraints; polynomial preprocessing before search.

### 16. Planted-CSP algorithms and statistical-query barriers
- spectral methods; sum-of-squares hierarchies; statistical-query dimension; distribution complexity; how the planting distribution changes sample/constraint thresholds.

Suggested reading order for this branch: factor graphs → locked CSPs → quiet planting → reconstruction/BP → moment methods → GF(2) and algebraic attacks → planted-CSP algorithms. The main reference is Zdeborová–Krzakala (2011), *Quiet Planting in the Locked Constraint Satisfaction Problems*.
