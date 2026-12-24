# Research log — state-dependent hypergraph / causal rewriting

This is the chronological record of the work completed in this research direction so far. It distinguishes established background, proposed questions, actual finite experiments, and conclusions that remain unproved.

## R0 — Research target and scope

The broader project seeks a transformation that is efficient to evaluate forward and difficult to invert. At this stage, the goal is **not** to define a full cryptographic security model. The user explicitly decided to begin mathematical research first and postpone detailed attacker modelling until a candidate is worth testing.

This direction is one of six mathematical areas being studied separately. This archive covers only state-dependent hypergraph / causal graph rewriting.

## R1 — Hypergraph rewriting introduced

The initial mathematical object was a hypergraph

\[
H=(V,E),
\]

where a hyperedge can connect more than two vertices. A rewrite replaces one local substructure with another. A state-dependent version chooses whether a rewrite is enabled based on a predicate of the current structure, e.g.

\[
H_{t+1}=\begin{cases}R(H_t),&P(H_t)=1\\H_t,&P(H_t)=0.\end{cases}
\]

Topics identified for the user's study:

1. Term rewriting systems: reduction, normal forms, termination, confluence, critical pairs.
2. Graph transformation systems: matches, morphisms, derivations, graph grammars.
3. Hypergraph theory: hypergraph morphisms, matching, grammars.
4. Double-pushout rewriting: `L <- K -> R`, pushout complements, application conditions.
5. Adhesive categories: only the categorical machinery used by DPO rewriting.
6. Non-confluent rewriting: competing rules, conflicts, divergence, joinability.
7. Reachability in rewriting systems and its complexity.
8. Rewriting complexity: derivation length, matching, reachability, NP-completeness, undecidability, succinct encodings.
9. DAGs as computational structures.
10. Causal/event structures: events, dependency, partial orders, histories.
11. Locality in graph rewriting: context, boundary, composition.
12. Asynchronous rewriting: rule scheduling and independence/dependence.
13. Multiway systems: branching state-transition graphs and histories.

## R2 — First research questions

The first questions were:

- Can rewrite rules depend on complex properties of the current structure?
- Can simple local rewrites create complex global structures?
- Can the final structure preserve the input's computational meaning while making reconstruction difficult?

The more cryptography-specific formulation became:

\[
x\to G_0\to G_1\to\cdots\to G_T\to y,
\]

with forward evaluation being efficient and preimage reconstruction being the hoped-for difficult task.

## R3 — Causal graph rewriting literature

The paper *Causal graph rewriting* (Arrighi, Costes, Maignan; arXiv:2609.25188, submitted 21 September 2026) introduces local asynchronous rewrites on DAGs. Directed edges encode both computational dependency and locality and are themselves subject to rewriting. Its stated main result includes a formal simulation of any one-dimensional cellular automaton.

The follow-up *From Border-Agnosticism to Causal Rewrite Systems* (same authors; arXiv:2610.23351, submitted 16 October 2026) interprets graph borders as missing information and reframes the framework as a rewriting system, describing this as a step toward treating reversibility. It does **not** claim to have established cryptographic hardness.

Implication for this project: the framework is a legitimate and expressive computational substrate, but its expressiveness is not itself a one-wayness result.

## R4 — Nearby existing constructions and warning against rediscovery

A static sparse local-function construction associated with Goldreich's candidate one-way functions is a nearby warning: a hypergraph can specify which input coordinates feed local output predicates. Therefore, merely placing local functions on a static hypergraph would not constitute a distinct foundation.

We must identify a precise structural distinction before treating a dynamic-rewriting idea as novel. State-dependent topology and feedback were selected as the first such distinction to test, not as a claim of novelty.

## R5 — Existing hard preimage / reachability results

Relevant neighbouring results show that rewriting and cellular-automaton systems can have computationally difficult reachability and preimage questions:

- Finite asynchronous cellular automata: reachability is PSPACE-complete; preimage existence is NL-complete in one dimension and NP-complete in higher dimensions (existential version), with a higher universal complexity result.
- The Game of Life preimage paper published in *Theoretical Computer Science* (2025) constructs patterns whose preimage computation encodes arbitrary circuit satisfiability; it proves NP-completeness for finite-support preimage existence and other results.

These establish that hard **worst-case instances** can occur. They do not establish that a naturally sampled output of a proposed family has hard average-case inversion. This gap is central.

## R6 — State-dependent topology hypothesis

We moved from a graph whose edges stay fixed to a feedback system:

\[
x_t\to E_t\to x_{t+1}\to E_{t+1}\to x_{t+2}.
\]

The topology is selected by the current state and then affects later updates. The first proposed model was a ring in which each vertex chooses its left or right neighbour using a topology bit.

The key experimental question was whether exposing the final topology state (B) versus erasing it (C) changes the output distribution relative to fixed topology (A).

## R7 — First A/B/C toy experiment

The exact model is given in `EXPERIMENT_SPEC.md` and implemented in `code/model.py`.

For each `n=10,...,20`, all `2^n` inputs were enumerated, with `T=n` updates:

- A: fixed topology (`g=0` throughout), output `x_T`.
- B: dynamic topology, output `(x_T,g_T)`.
- C: dynamic topology, output `x_T` only.

The collision entropy was

\[
H_2(Y)=-\log_2\sum_yP(Y=y)^2.
\]

Reproduced least-squares slopes over `n=10,...,20`:

- A: `0.7361993977` bits per `n`.
- B: `0.6606214878` bits per `n`.
- C: `0.5348480057` bits per `n`.

At `n=20`:

| Model | Distinct outputs | Maximum preimage multiplicity | Collision entropy |
|---|---:|---:|---:|
| A | 103,853 | 331 | 14.504451 bits |
| B | 19,263 | 302 | 13.153099 bits |
| C | 2,094 | 1,321 | 10.640766 bits |

The earlier conversational report quoted A's max multiplicity as 274 at `n=20`. That was wrong: 274 is the measured value at `n=18`; at `n=20` it is 331. The entropy values and slopes are independently reproduced by the attached exhaustive program.

Interpretation: erasing `g_T` leads to a much more concentrated output distribution and larger preimage fibres for this toy rule. This is evidence of information loss, **not** evidence of a harder inverse problem. The result falsifies the hypothesis that hiding this toy model's final topology state improves output collision statistics.

## R8 — One-step augmented-state injectivity check

We additionally enumerated all augmented states `(x,g)` and computed one dynamic update `(x',g')` for `n=1,...,9`.

The transition was non-injective at every tested size. For example, at `n=4`, the 256 augmented states produced only 116 distinct next states, with a maximum one-step fibre of 8.

This means the toy transition loses information even before the final projection. It is not a reversible augmented-state dynamics. That is an additional defect of this particular toy rule.

## R9 — Conclusions to date

1. Hypergraph / causal graph rewriting is expressive enough to represent rich computation.
2. Existing rewrite/CA models already exhibit hard worst-case reachability or preimage problems.
3. Static hypergraph local predicates are close to existing Goldreich-style candidate functions, so static structure alone is not a differentiator.
4. The tested state-dependent-topology toy rule is a poor candidate: its augmented transition is already non-injective, and erasing topology further concentrates outputs.
5. No inversion-time experiment has been performed; collision entropy must not be reported as inversion complexity.
6. The entire direction is not disproved. Only this exact toy rule and the claim that hiding its final topology state improves the output-distribution statistic are rejected.

## R10 — Research selection policy adopted

Do not spend effort on vague ideas merely because they sound plausible. A candidate mechanism gets resources only if it has:

- a precise mathematical object or update rule;
- a specific causal reason it could help;
- a discriminating falsifiable prediction;
- a test that could kill it early;
- a novelty check against existing models.

If a hypothesis has a concrete credible mechanism—even if the chance of success is small—test it rather than discussing it indefinitely. If the only support is analogy, suggestive language, or generic computational expressiveness, do not launch an experiment.

## Open item

The only potentially justified next test identified so far is a **reversible augmented-state** variant: make the full `(x,g)` update a permutation (using reversible local operations) and compare the retained-state output `(x_T,g_T)` with the projected output `x_T`. The motivation is precise: the current toy rule is non-injective before projection, so it cannot isolate the effect of hiding topology. This is a testable mechanism, but it must first be checked against the standard reversible-computation fact that arbitrary polynomial-time functions can be embedded in reversible circuits with auxiliary workspace. It must not be promoted as novel merely because topology controls the reversible gates.


## R11 — First concrete hard-preimage family: planted locked CSPs

The literature review identified a substantially more concrete object than generic state-dependent topology: **quietly planted locked constraint-satisfaction problems**, especially regular exact `R-in-K` SAT on hypergraphs. The 2011 paper by Zdeborová and Krzakala explicitly states that if a planted CSP ensemble is algorithmically hard in some parameter region, it could serve as a one-way function. It studies hard regions using the cavity method, tree reconstruction, and first/second-moment arguments. This establishes that the general proposal is prior art; our project did not invent this candidate family.

For balanced `K=2q`, `R=q`, define a hidden balanced set `S` with `|S|=n/2`; every hyperedge `e` must satisfy `|e ∩ S|=q`. Each vertex has degree `L=q`, so the number of hyperedges is `m=n/2`. The public instance is the hypergraph `H=(V,E)`. Inversion is to find any `z ∈ {0,1}^n` satisfying

\[\sum_{i\in e} z_i=q,\quad\forall e\in E.\]

For `q` even, every solution also satisfies `A z=0` over GF(2); for `q` odd, it satisfies `A z=1` over GF(2), where `A` is the incidence matrix. This gives a structural linear-algebra attack: row-reduce first, then search the appropriate affine solution space and check the original integer constraints.

The paper's table gives, for 5-in-10, `l_s=4.944` and `l_l=9.009`; for 6-in-12, `l_s=5.586` and `l_l=11.00`. Degree 5 and degree 6 respectively lie in the planted model's intermediate region before the BP spinodal. The paper describes algorithmic hardness there heuristically through the cavity/BP analysis; it does not prove an OWF lower bound. It also describes planted instances in a hard region with a unique solution or a complementary pair for balanced problems.

## R12 — Local-rewrite implementation of planted instances

We implemented a degree-preserving local edge-switch process. Start with a cyclic `q`-uniform, q-regular hypergraph on each half of the planted partition. A rewrite selects two edges in one colour class and exchanges one vertex between them, rejecting duplicate vertices/edges. This preserves every vertex degree and preserves the planted `q-in-2q` condition. The two colour-class edges are paired to form each public `2q`-uniform hyperedge; the hidden partition and rewrite trace are omitted from the output.

This gives an efficiently generated randomized hypergraph CSP. However, the local rewriting is currently only an instance-sampling mechanism. The inverse problem is the known planted locked-CSP search problem; we have not found an additional hardness contribution caused by the rewrite history itself. The switch chain is not proved to mix to the uniform random regular factor-graph ensemble used in the theoretical paper.

## R13 — Exact cover and 2-in-4 results

A separate planted regular 1-in-3 exact-cover experiment had unique planted covers on many tested instances but a simple exact-cover backtracker solved the tested sizes (up to `n=60`) in very few nodes. That exact construction was rejected.

For planted 2-in-4 at fixed regular degree 3, an earlier note incorrectly compared the regular degree with the table's truncated-Poisson thresholds `l_s=2.827` and `l_l=3.434`. The table separately reports regular thresholds `L_s=3`, `L_l=4`, so `L=3` is at the regular threshold, not inside the Poisson interval. The finite attacks remain valid: a GF(2) attack reduces the search to nullity `n/4` on tested instances; for `n=80`, it enumerated 1,048,576 candidates and found the planted/complement pair in about 0.53 seconds. HiGHS solved instances through `n=192` in the recorded runs (about 4.93 seconds at n=192) and hit a 20-second limit at n=224. This is a small-sample finite benchmark, not a complexity conclusion. Raw results are in `data/gf2_attack_results.csv` and `data/milp_attack_results.csv`.

## R14 — 5-in-10 results

We tested fixed regular degree-5 5-in-10 instances after local switches. The earlier interpretation `4.944 < L=5 < 9.009` was invalid for a fixed regular sampler: those lower-case values are truncated-Poisson thresholds, while the 5-in-10 regular table gives `L_s=5`, `L_l=10`, placing our degree at its regular threshold. The GF(2) affine system has nullity approximately `n/2`. Exact enumeration at `n=40` after 1000x switching found 14 and 18 solutions on two seeds. HiGHS found valid inversions at `n=40,60,80`; n=100 runs timed out at 10 seconds. This fixed-degree-5 cyclic-switch benchmark is not retained as the strongest candidate.

## R15 — 6-in-12 results and exact count

The earlier claim that fixed regular degree-6 6-in-12 lies in the hard interval (`5.586 < 6 < 11.00`) is withdrawn: these are truncated-Poisson thresholds, whereas the regular thresholds are `L_s=6`, `L_l=12`. Our local-switch instances were tested with HiGHS MILP. It quickly found valid solutions at `n=48` (the plant), `n=60` (an alternative at Hamming distance 32 from the plant), and `n=72` (the complement). For three independent `n=84` instances, and the `n=96` and `n=108` runs, HiGHS hit a 10-second limit without a feasible incumbent. A follow-up `n=84` run with a 60-second solver limit was launched, but the outer execution command timed out before the program returned and wrote a result; there is no solver status to report for that run.

We then performed a complete GF(2)-filtered solution count on the recorded `n=48` instance. Its incidence matrix has rank 23 and nullity 25, so the affine parity space has `2^25=33,554,432` candidates. A C++20 enumerator checked every candidate against every original integer 6-in-12 constraint. It found **8 exact satisfying assignments**, including the planted assignment and its complement; six additional assignments exist at Hamming distances 20, 22, 26, 28, 20 and 28 from the plant. The result is exhaustive for that finite instance. This shows that our sampler does not produce a unique pair at `n=48`; it does not refute the asymptotic theorem for a different random-regular ensemble.

A structural parity relation explains one rank defect: because every variable has degree six (even), XORing all incidence rows gives the zero row. In tested instances `rank_GF2(A)=m-1`, giving nullity `n/2+1`. The parity reduction therefore leaves `2^(n/2+1)` candidates in this parameter choice. This is an attack upper bound for that method, not a lower bound on the best inversion algorithm.

## R16 — 2026 planted-CSP algorithmic results and applicability

A 2026 ICALP paper by Basu, Hsieh, Lin and Manohar gives algorithms for a broad random planted Boolean CSP model, running in `n^{O(ell)}` time when the number of constraints meets a model-dependent threshold `m >= O(n)(n/ell)^{k/2-1} log n`. Its stated planting distribution is a particular random-constraint model; it does not directly match our sparse regular `R-in-K` factor graph with `m=n/2`. It is therefore an important algorithmic development to monitor, but cannot be applied as a direct polynomial-time attack or security argument for our samples.

## R17 — Current disposition

**Generic hypergraph rewriting is not disproven.** The first A/B/C toy model is rejected, and the particular cyclic-switch 5-in-10 sampler is weak/under-supported. The planted locked-CSP family remains the strongest concrete inversion benchmark in this track. The old fixed-degree-6 cyclic-switch data is at the regular threshold and is not a clean test of the interior hard phase. The new fixed regular degree-5 6-in-12 model is in the predicted regular hard region and was sampled using a configuration-model rejection method. HiGHS solved samples through n=96 but failed to find a feasible assignment within 20–30 seconds on saved n=108 and n=120 instances. This is only a finite solver signal. The candidate is prior art, the 2011 paper explicitly discusses possible OWF use, and no cryptographic lower bound is known.

**Decision:** do not continue tuning the cyclic switch-chain model as if it were a novel rewrite-based foundation. Preserve degree-5 regular 6-in-12 as a known planted-CSP benchmark. Further resources are justified only for independent attack algorithms on this benchmark or for a genuinely different rewrite system whose inversion distribution is not merely the known locked-CSP problem.


## R18 — Diagnostic of the local switch-chain sampler

Because the 2011 phase analysis concerns random regular factor graphs, we checked whether the cyclic-start edge-switch chain retains an obvious signature of its initial topology. For each planted colour class we measured the number of 4-cycles in its variable/constraint incidence bipartite graph,

\[C_4=\sum_{u<v}\binom{d(u,v)}{2},\]

where `d(u,v)` is the number of hyperedges containing both variables. For 8 independent `n=48` (class size 24) chains and 4 independent `n=84` (class size 42) chains, the mean counts were:

| Total vertices n | Attempts per class-edge | Mean 4-cycles |
|---:|---:|---:|
| 48 | 0 | 613.0 |
| 48 | 1 | 236.4 |
| 48 | 10 | 166.8 |
| 48 | 100 | 171.4 |
| 48 | 500 | 168.9 |
| 48 | 1000 | 173.4 |
| 84 | 0 | 973.0 |
| 84 | 1 | 311.5 |
| 84 | 10 | 161.5 |
| 84 | 100 | 165.3 |
| 84 | 500 | 168.5 |
| 84 | 1000 | 163.0 |

The obvious cyclic 4-cycle excess is rapidly reduced and the mean of this statistic stabilizes by about 10–100 attempted switches per class-edge. The main model used 1000 attempted switches per combined hyperedge across both classes, i.e. approximately 500 per class-edge, so the chosen rewrite count is well beyond the observed transient for this statistic. However, **one statistic reaching a plateau is not a proof of Markov-chain mixing or uniform sampling**. Other structural correlations and the chain's mixing time remain unproved. Raw trajectories are in `data/6in12_switch_mixing_diagnostics.csv`; summary statistics are in `data/6in12_switch_mixing_diagnostics.summary.json`; source is `code/switch_chain_diagnostics.py`.


### R19 — Corrected the 6-in-12 threshold comparison (2026-12-21)

A fresh inspection of the primary 2011 paper revealed that a prior comparison mixed two degree ensembles. Table 3.1 gives, for balanced 6-in-12, regular-ensemble thresholds `L_s=6` and `L_l=12`, alongside truncated-Poisson mean-degree thresholds `l_s=5.586` and `l_l=11.00`. Our generator enforces exactly regular variable degree `L=6`; it is therefore not legitimate to place it in the open Poisson interval `5.586<l<11.00`. For the regular model it is at the listed satisfiability threshold `L_s=6`. The prior claim that our `L=6` sampler was directly inside the paper's predicted hard interval is withdrawn.

The paper still motivates studying planted locked CSPs, but its phase analysis is not a cryptographic lower bound, and our local-switch generator has not been proven to sample the relevant uniform regular ensemble. Current finite tests (including 8 exact satisfying assignments at n=48 and HiGHS outcomes at n=48..108) remain exactly as recorded; their interpretation must be cautious.

**Decision:** keep 6-in-12 only as a known benchmark, not as a validated cryptographic candidate or a new foundation. Do not spend further compute merely extending solver timeouts. Further work requires a concrete distribution-equivalence proof or a demonstrably distinct rewriting mechanism.

### R20 — Exact uniform regular planted-factor-graph sampler (2026-12-21)

The earlier cyclic-start switch chain was not proven to mix to the random regular ensemble. I implemented a configuration-model rejection sampler for balanced 6-in-12 with fixed variable degree `L`. For each planted colour class, create `L` distinguishable stubs per variable, uniformly shuffle all stubs, and allocate them to `M=nL/12` labelled constraints with six sockets each; reject if a constraint repeats a variable. Since every labelled simple `(L,6)`-biregular incidence graph has the same number `(L!)^(n/2)(6!)^M` of stub realizations, conditioning on no parallel incidences gives a uniform labelled simple biregular factor graph. Independently sample the two colour classes, pair labelled factor nodes, and relabel all vertices. Repeated scopes on distinct labelled constraint nodes are allowed.

This is much closer to the regular ensemble studied by Zdeborová–Krzakala than the previous cyclic switch chain. It is a distribution sampler, not a new cryptographic primitive.

### R21 — Degree-5 regular 6-in-12 benchmark (2026-12-21)

The 2011 paper's Table 3.1 gives regular 6-in-12 thresholds `L_s=6`, `L_l=12`; its separate truncated-Poisson thresholds are `l_s=5.586`, `l_l=11.00`. For balanced regular locked problems the separation/reconstruction threshold is between degrees 2 and 3. Thus fixed regular degree `L=5` is the relevant interior parameter below `L_s=6`; the earlier `L=6` comparison with Poisson thresholds was invalid and is withdrawn. In the planted hard phase, the paper's phase table predicts exponentially many solutions and hard search (at a heuristic/statistical-physics level, not a cryptographic proof).

With the new sampler, HiGHS found alternative valid preimages at `n=36,48,60,72,84,96`, with elapsed times approximately `0.011, 0.048, 0.347, 1.318, 7.051, 8.627` seconds. For `n=108`, HiGHS found no feasible incumbent within 10 seconds and still none on a 30-second retry of the same saved instance. For `n=120`, it found no incumbent within 10 seconds and still none on a 20-second retry of that saved instance. One other combined run was externally terminated during `n=132` generation; no solver result exists for that case. Full CSVs and retry logs are under `data/uniform_regular_6in12_L5_*`.

Exact GF(2)-filtered enumeration on three additional pure-sampler instances gave:

- `n=24`, rank 10, nullity 14, 16,384 candidates, 200 exact solutions.
- `n=36`, rank 15, nullity 21, 2,097,152 candidates, 380 exact solutions.
- `n=48`, rank 20, nullity 28, 268,435,456 candidates, 762 exact solutions.

For each instance all exact solutions lie in the enumerated kernel, and the full integer constraints were checked. These are exact finite-instance counts. They show many alternative preimages, but do not establish an asymptotic solution-count law. The solver scaling is a concrete signal consistent with the known hard-phase prediction, but sample size and algorithm coverage are inadequate for a lower-bound claim.

**Decision:** retain degree-5 regular 6-in-12 as a known planted locked-CSP benchmark with genuine potential average-case search hardness. It is not novel; the paper already suggests hard planted CSPs as possible one-way functions. Do not present this as a new rewriting-based foundation. Future compute is justified only to compare independent inversion algorithms or to test a distinct rewrite-generated distribution with a precise mathematical difference.

## R22 — Rewriting-based complete one-way functions (literature result)

A focused literature check found that string rewriting has already been used to define complete combinatorial one-way functions. Kojevnikov and Nikolenko's STACS 2008 paper defines a Semi-Thue Almost-Function (STAF) and a Post Transformation Function (PTF). Both are polynomial-time forward maps based on bounded rewrite simulation with deterministic restrictions. The paper proves that **if one-way functions exist**, these constructions are weakly one-way. This is conditional prior art, not an unconditional hardness result and not a new cryptographic assumption.

For STAF, a unique-applicable-rule relation is simulated for at most `t(|x|)=|x|^2+4|x|+2` steps. If the run reaches a terminal, length-preserving result, the output is the rewrite system paired with that result; otherwise the input is returned. PTF uses a PCP-like paired rewrite process, a polynomial `n^4` bound, and one-step lookahead to handle deterministic branching.

**Research implication:** the meaningful mechanism is deterministic-restricted rewriting plus enough expressive power to simulate deterministic computation—not hidden topology by itself. Reimplementing STAF/PTF would be duplication, so no code experiment was warranted.

## R23 — TMSF and the practical gap in complete combinatorial OWFs

The 2009 follow-up, *On Complete One-Way Functions*, generalizes the construction to efficiently encoded combinatorial problem families expressive enough to model deterministic Turing machines. Its Theorem 4 states that, if one-way functions exist, the associated TMSF for each such family is a weak OWF.

Crucially, the authors explicitly state that this does not yet yield a practical construction: the generic recipe effectively samples a Turing machine and hopes to find one that represents a hard problem. This is almost exactly the gap relevant to our project. A universal-computation encoding can transfer existing one-wayness into a rewrite formalism, but it does not discover a natural, small, efficient, independent source of hardness.

**Decision:** do not spend time implementing universal-machine encodings as candidate primitives. Treat this as a theoretical boundary / completeness theorem.

## R24 — Fixed HRG parsing: worst-case hardness versus generated-output inversion

Björklund et al. (JCSS 2021) report NP-complete parsing for some fixed hyperedge-replacement grammars. The described hardness mechanism includes exponentially many candidate subgraphs / derivation decompositions. The paper also gives polynomial-time parsing for a restricted subclass, using reentrancy and order-preservation properties to control candidate decompositions.

This is a useful worst-case complexity result. It does not show that parsing graphs sampled by a polynomial-time HRG generator is hard on average. Vastarini and Plump (2024) give efficient uniform generation for non-ambiguous HRGs, but this checkpoint did not establish that the fixed grammars with NP-complete parsing belong to that non-ambiguous class. Do not combine these results into a cryptographic claim.

A direct Hamiltonian-path/cycle planting route is also unattractive: Broder, Frieze and Shamir give polynomial-time recovery for a standard hidden-Hamiltonian-cycle model with random background edges. This kills that naive planting distribution, not all HRG parsing constructions.

**Decision:** do not implement a generic fixed-HRG NP-hardness toy or naive planted Hamiltonian-path instance. The necessary average-case generator / distribution-specific hardness mechanism is not yet identified.

## R25 — Current decision after prior-art audit

The rewriting direction remains mathematically nontrivial and is not disproven. But generic rewriting expressiveness, NP-hard parsing, cellular-automaton hardness, and conditional complete-OWF constructions are all insufficient by themselves to give a practical new cryptographic foundation.

The only admissible next candidate is a natural fixed hypergraph rewrite family with a short finite rule set, a deterministic polynomial-time generative process, an explicit polynomial-time sampler, and an any-valid-preimage problem defined on its own generated output distribution. It must not derive its hardness solely from universal-TM simulation or a re-encoding of a known CSP / Hamiltonian problem.

No such candidate has yet been found. No new experiment was run in R22–R25 because the constructions located are known prior art or lack the required generated-instance distribution. Running their code without a new hypothesis would not answer our research question.

## R26 — Unambiguous HRG / hard parsing / uniform sampling intersection

A targeted search examined whether the fixed-HRG NP-complete parsing result and the polynomial-time uniform-generation result might apply to the same grammar class.

Findings:

- Hoffmann and Minas (2019) state that predictive shift-reduce parsing is efficient but restricted to a subclass of unambiguous HR grammars. Their generalized parser handles arbitrary HRGs by pursuing multiple parses when conflicts arise; its worst-case complexity can be exponential.
- Vastarini and Plump (2024) prove efficient uniform random generation for non-ambiguous HRGs.
- The fixed-HRG NP-complete parsing results found in Björklund et al. (2021) / the Drewes–Kreowski–Habel survey were not shown by the sources checked to belong to that non-ambiguous uniformly samplable subclass.

The intersection is therefore an unresolved literature question. It is not accurate to claim that all unambiguous HRGs parse efficiently, nor that an NP-hard fixed HRG is already uniformly samplable by the cited method.

A unique parse may place membership in a UP-like unique-witness regime if derivations can be represented canonically in polynomial size. However, graph isomorphisms and witness canonicalization must be accounted for; no blanket theorem is asserted here.

**Decision:** do not write a sampler or run experiments before identifying an explicit grammar whose ambiguity status and parsing complexity are both established. The potential value is real but currently too underspecified for a useful computation.

## R27 — Local graph expansion grammars

A 2024 TCS paper on local graph expansion grammars reports that unrestricted graph expansion grammars can simulate Turing machines, while restrictions yield controlled graph-language properties and polynomial parsing for the local-DAG setting studied. This is a relevant neighboring framework, but its known universal-computation result is not a new hardness principle and the restricted tractable results do not give an OWF.

**Decision:** record as classification literature; no experiment justified until a specific restricted class with a forward sampler and hard any-preimage task is identified.

## R28 — Attack the semantic Hamiltonian-path reduction distribution

Rather than treating fixed-HRG NP-complete parsing as an abstract possibility, we inspected the specific Hamiltonian-path reduction used in the HRG membership result. Its semantic input is a set of equal-length binary word pairs \(s_i=(u_i,u_i')\), with directed adjacency

\[
i\to j\iff \exists \ell:\;u_i[\ell]=u_j'[\ell].
\]

For independent uniform binary strings of length `L`, the edge probability is

\[
p_L=1-2^{-L}.
\]

This was implemented in `code/hrg_word_adjacency_attack.py`; raw runs are in `data/hrg_word_adjacency_attack.csv` and the interpretation in `data/HRG_WORD_ADJACENCY_RESULTS.md`.

### Exact L=1 attack

When `L=1`, represent each item as a directed edge `u'_i -> u_i` on two vertices `{0,1}`. A Hamiltonian ordering of the items under the reduction's adjacency relation is exactly an Euler trail through all item-edges. Hierholzer's algorithm therefore finds an accepted preimage in `O(n)` time. The test recovered and verified a path in all 40 sampled valid instances for n=32,64,128,256.

### L=2,3,4 experiment

For longer binary strings, expected adjacency density rises to 0.75, 0.875 and 0.9375. The 120 L=2,3,4 trials were sampled unconditionally; no filter was applied based on whether the attack succeeded. A randomized insertion heuristic found a verified Hamiltonian path in all 120 runs (10 per size/length combination, n=32,64,128,256; L=2,3,4). At n=256, median attack times were approximately 0.127 ms, 0.083 ms and 0.067 ms respectively in this environment. This is an empirical heuristic result, not a worst-case theorem.

### Scope limitation

The test attacks the exact word-adjacency relation that appears in the reduction, not a full implementation of the grammar's graph encoding. The independent random-word distribution is a natural diagnostic distribution, but we have not proved it is identical to the distribution obtained by uniformly sampling HRG derivations. Thus this kills the naive random-word distribution, not the fixed-grammar NP-completeness result and not every possible HRG sampler.

**Decision:** reject this simple random-word route. This experiment directly demonstrates the mismatch between worst-case NP-hardness and a natural easy average-case distribution.

## R29 — Larger-size attack of the HRG Hamiltonian-path reduction's random-word input

Extended the R28 diagnostic from `n<=256` to `n=512,1024`, using the same binary-word lengths `L=2,3,4`, five independent trials per parameter cell, and the same randomized insertion heuristic. The independent word-pair instances were sampled unconditionally; there was no rejection based on attack success. All 30 additional instances yielded Hamiltonian paths that were independently verified. Median attack times were 0.5940 ms / 1.7700 ms for L=2 at n=512/1024, 0.2421 ms / 0.7317 ms for L=3, and 0.1881 ms / 0.5382 ms for L=4. Largest observed attack time was 1.9855 ms. Raw data: `data/hrg_word_adjacency_attack_large.csv`.

Combined with R28, L>=2 had 150/150 successful heuristic recoveries through n=1024. The L=1 exact Euler-trail case had 40/40 recoveries. This is strong finite evidence that the independent-random-word semantic instances are easy at the tested scales, explained by their high expected adjacency density `1-2^{-L}`. It is not a worst-case theorem, not a proof of asymptotic success, and not a test of a uniform HRG derivation sampler. It rejects only this naive random-word route.

**Decision:** no further size sweep for this same distribution. It has supplied the discriminating result we wanted; additional random trials would add little. Preserve as a negative control for future HRG constructions.

## R30 — Uniform membership complexity depends on the HRG input model

Reviewed Pshenitsyn (2025), *Complexity of the Uniform Membership Problem for Hyperedge Replacement Grammars*, arXiv:2501.08082. Here **uniform membership** means both grammar `G` and graph/string `H` are inputs. The paper proves NP-completeness for repetition-free HRGs and EXPTIME-completeness when repeated attachment nodes are allowed, including string-generating grammar restrictions in the latter result. This is distinct from the fixed-grammar (non-uniform) parsing problem used in the earlier NP-completeness reductions. It is also not directly a candidate function: putting `G` into the output would make the grammar instance part of the public input and risks reducing the construction to a generic universal-grammar / known complexity encoding.

**Decision:** record as a useful complexity boundary; do not turn the uniform-membership problem into a candidate by simply publishing a variable grammar. That would not satisfy our goal of a small fixed natural rule system.

## R31 — Non-ambiguous HRG generation and the unique-derivation bottleneck

The Vastarini–Plump generator defines ambiguity using ordered derivation trees: two distinct trees that yield isomorphic hypergraphs make a grammar ambiguous. For non-ambiguous HRGs in their normal form, their algorithm samples size-`n` hypergraphs uniformly in quadratic time. This gives a potentially useful forward sampler, but it does not by itself say that parsing those outputs is hard.

A targeted comparison found that the efficient predictive shift-reduce parser is proved only for a subclass of unambiguous HRGs. Generalized parsing for arbitrary HRGs can pursue multiple parses and has exponential worst-case behaviour. A 2026 work-in-progress on positional grammars explicitly distinguishes ambiguity in graph generation from ambiguity in graph recognition; its parser class and limits remain under investigation.

**Complexity caution:** if a fixed grammar has a unique polynomial-size canonical derivation witness for each accepted canonical graph, its membership problem has a UP-like unique-witness certificate. This is a conditional observation, not a blanket classification of every non-ambiguous HRG: graph isomorphisms, vertex/edge renamings, matching witnesses, and the exact definition of canonical output must be handled. In particular, do not claim NP-complete parsing for a non-ambiguous HRG unless the proof addresses the resulting unique-witness consequence (under standard many-one reductions, a language in UP being NP-hard would imply NP=UP).

**Research implication:** the correct possible target is not necessarily an NP-hard non-ambiguous HRG. It could be a fixed, non-ambiguous, efficiently samplable grammar whose canonical inverse/search problem has a useful UP-type or average-case hardness property. No explicit grammar satisfying these conditions and any credible average-case hardness criterion has been identified.

**Decision:** keep this as a sharply defined literature/theorem problem. Do not launch a numerical experiment until an explicit grammar with (i) proven non-ambiguity, (ii) a polynomial sampler, and (iii) a nontrivial parse/search hardness mechanism is found.

## R32 — Hidden hyperedge grouping / clique-shadow inverse problem

The survey literature gives a concrete mechanism for NP-complete parsing at order k>2: replacing each k-hyperedge by a k-clique preserves k-connectivity but loses which clique-edges originally belonged together. Drewes explicitly identifies this lost grouping information as the source of the negative result for almost k-connected non-uniform graph languages.

This suggests a direct function family independent of a full HRG parser:

\[
\Phi(H)=G,\qquad E(G)=\bigcup_{e\in E(H)}\binom{e}{2}
\]

For 3-uniform H, each hidden hyperedge \(\{a,b,c\}\) becomes the ordinary triangle \(ab,ac,bc\). Forward computation is linear in the number of hyperedges.

If H is simple and linear (no pair of vertices occurs in two hyperedges), then G is a union of edge-disjoint planted triangles. An inverse H' satisfying \(\Phi(H')=G\) is equivalent to a triangle decomposition of G: partition every graph edge into 3-cliques. This is a known NP-complete problem in general, so the inverse relation has a concrete worst-case hardness mechanism rather than merely generic graph complexity.

### Experiment distribution

Generated random-greedy simple linear 3-uniform hypergraphs on n labelled vertices with m = n*d/3 hyperedges, where d is the hypergraph vertex degree. Their shadows are 2d-regular graphs. The sampler is explicitly a random-greedy distribution; uniformity is NOT claimed.

Measured attacks:
1. Random greedy triangle-decomposition search.
2. Algorithm-X-style exact triangle decomposition using a fewest-options uncovered-edge branching rule.
3. Independent MILP attack using SciPy/HiGHS with one binary variable per candidate triangle and one exact-cover constraint per graph edge.

### Results

Low-density controls:
- d=3 (shadow degree 6): all 20/20 exact-cover samples solved within 0.5s; median nodes grew linearly (n+1). Random-greedy occasionally succeeds, so this regime is easy.
- d=6 (shadow degree 12): all 20/20 exact-cover samples solved within 0.5s; median nodes again approximately n+1. Random-greedy did not solve the sampled instances within 50 trials, but the exact solver did immediately. This is still structurally easy.

Intermediate-density regime:
- d=9 (shadow degree 18): at n=40, 4/5 exact-cover samples solved within 0.5s and 1 timed out; n=50: 1/5 solved, 4/5 timed out; n=60: 0/5 solved and 5/5 timed out; n=80: 3/5 solved and 2/5 timed out.
- d=12 (shadow degree 24): n=40: 5/5 solved; n=50: 2/5 solved, 3/5 timed out; n=60: 0/5 solved, 5/5 timed out; n=80: 0/5 solved, 5/5 timed out.

Across the 40 stored samples at d=9 or 12, random-greedy search had 0 successes in 50 trials per sample in this run.

Independent MILP cross-check:
- d=3, n=40: solved in ~0.0025 s.
- d=6, n=40: solved in ~0.0065 s.
- d=9, n=40 and n=50: timed out at 2 s with no feasible incumbent.
- d=12, n=40 and n=50: timed out at 2 s with no feasible incumbent.

The stronger solver therefore reproduces the easy-vs-hard-looking separation seen with the exact-cover code. This is a finite performance result, not a lower bound and not yet average-case hardness.

### Important structural observation

The apparent hard region is not yet a monotonic security parameter. At fixed d=9 or d=12, some larger instances in the small sample became easy again. One likely reason is that the shadow graph is sparse at constant d, so as n increases, accidental cross-triangles become less common and planted triangles can become locally identifiable. This means we need to study the density/degree phase rather than blindly increasing n.

The result is therefore:

**PROMISING — CONCRETE HARDNESS MECHANISM, NOT YET A CANDIDATE PRIMITIVE.**

No attacker model or quantum analysis is being introduced yet; the immediate task is to determine whether the hard-looking finite regime persists under better sampling and stronger known decomposition algorithms.
