# Claims and evidence ledger

| Claim | Status | Evidence / limitation |
|---|---|---|
| Hypergraph rewrite systems can express local structural transformations. | **Established** | Standard graph/hypergraph rewriting framework. |
| Causal graph rewriting changes DAG dependency/locality edges through local asynchronous rules. | **Established in cited paper** | Arrighi, Costes, Maignan, arXiv:2609.25188. |
| Causal graph rewriting formally simulates any 1-D cellular automaton. | **Established in cited paper** | Main result stated in the paper abstract. |
| The follow-up reads graph borders as missing information and aims to facilitate reversibility treatment. | **Established in cited paper** | arXiv:2610.23351; not a cryptographic result. |
| Related CA / rewriting preimage and reachability problems can be NP-/PSPACE-hard or undecidable. | **Established for specific models/problems** | Not transferable automatically to arbitrary constructions or average-case inversion. |
| A static hypergraph with local predicates is a novel cryptographic basis. | **Rejected as novelty claim** | Too close to existing Goldreich-style sparse local-function candidates. |
| Hiding the final topology state helps the tested toy function's output distribution. | **Disproved for this toy rule** | Exhaustive A/B/C results show C has lower collision entropy and larger max fibre than A/B. |
| The tested dynamic update is reversible when `(x,g)` is retained. | **Disproved for this toy rule** | Exhaustive one-step transition is non-injective for n=1..9. |
| The tested toy rule is a one-way function. | **Unsupported / not tested** | No inversion-time or reduction analysis; output statistics do not establish one-wayness. |
| State-dependent topology as a general new hardness foundation. | **Speculative** | No specific family with a justified average-case inversion mechanism identified yet. |
| A reversible augmented-state topology process could isolate whether projection hides useful state. | **Testable hypothesis, not result** | Needs a concrete reversible update family; likely related to reversible circuit compilation. |


## Planted locked-CSP findings (later experiments)

| Claim | Status | Evidence / limitation |
|---|---|---|
| Planted locked CSPs have been proposed in the literature as possible one-way-function candidates if a hard region exists. | **Established prior art** | Zdeborová–Krzakala (2011) explicitly says this; it does not prove one-wayness. |
| 5-in-10 and 6-in-12 have a predicted planted hard region before the BP spinodal. | **Literature-supported / heuristic** | 2011 cavity, reconstruction-on-trees, and BP phase analysis; not an average-case complexity lower bound. |
| 2-in-4 degree-3 inversion resists all efficient attacks. | **Unsupported** | Our GF(2) nullspace attack and HiGHS MILP solve finite instances; no asymptotic conclusion. |
| The tested 5-in-10 switch-chain instances have only the planted/complement solutions. | **Disproved for tested finite instances** | Exact n=40 counts show 14/18 assignments after 1000x switches; MILP finds alternatives at n=40/60. |
| The tested 6-in-12 n=48 instance has only the planted/complement pair. | **Disproved for that instance** | Exhaustive GF(2)-filtered count checks all 2^25 parity candidates and finds 8 exact solutions. |
| The tested 6-in-12 instances are increasingly difficult for HiGHS as n grows. | **Experimentally supported only as a narrow observation** | Solver finds valid assignments at n=48/60/72, but no incumbent in 10s at three n=84 seeds and n=96/108. One solver, very small instances, non-uniform generator, and timeouts are not hardness proof. |
| The local-switch rewriting history itself creates additional cryptographic hardness. | **Not supported** | Rewriting currently samples a known planted locked-CSP instance; the inverse is the CSP search problem. |
| The local switch-chain samples the uniform random regular factor-graph ensemble used in the 2011 theory. | **Unproven** | No mixing-time or distributional-equivalence proof for our cyclic-start switch chain. |
| The exact 6-in-12 n=48 instance has 8 solutions. | **Proven for that finite instance** | Exhaustive search of all 2^25 vectors in the GF(2) parity space and exact integer checks for all 24 edges. |
| The 2026 Basu–Hsieh–Lin–Manohar planted-CSP algorithm directly solves our sparse regular 6-in-12 model. | **Not established / likely inapplicable as stated** | The published theorem uses a specific random planting distribution and a different constraint-density model; our regular `m=n/2` ensemble is not shown to meet its hypotheses. |

| The cyclic switch chain loses its initial 4-cycle signature after a modest number of switches. | **Experimentally supported for one statistic** | For n=48 and n=84, mean incidence C4 counts drop sharply and plateau by 10–100 attempted switches per class-edge. This is not a mixing-time proof or distributional equivalence. |


## 2026-12-21 correction: planted locked-CSP threshold ensemble

- **Supported:** Zdeborová–Krzakala (2011) report separate thresholds for regular and truncated-Poisson degree ensembles. For balanced 6-in-12 the table lists regular `L_s=6`, `L_l=12`, and Poisson `l_s=5.586`, `l_l=11.00`.
- **Withdrawn:** “Our fixed-degree-6 generator is inside the hard interval because 5.586 < 6 < 11.” This mixed the Poisson mean-degree thresholds with a regular fixed-degree construction.
- **Unknown:** whether our local-switch distribution approaches the uniform regular planted ensemble, and whether regular `L=6` finite instances generated this way exhibit the paper's asymptotic phase behaviour.
- **Not established:** cryptographic one-wayness, quantum resistance, or a new mathematical foundation.

## Regular 6-in-12 degree-5 update (2026-12-21)

- **Literature-supported conjectural regime:** for the balanced regular 6-in-12 model, Table 3.1 of Zdeborová–Krzakala gives `L_s=6`, `L_l=12`; the regular separation/reconstruction threshold lies between degrees 2 and 3. Degree `L=5` is therefore the meaningful regular parameter in the intermediate predicted hard-search region. This is a statistical-physics/algorithmic prediction, not a complexity lower bound.
- **Exact finite sampling:** a configuration-model rejection sampler now generates uniform labelled simple `(L,6)`-biregular incidence graphs independently on the two planted colour classes.
- **Experimentally supported:** HiGHS solves saved instances through `n=96` in the recorded tests; it failed to find a feasible solution within 30 seconds on one `n=108` instance and within 20 seconds on one `n=120` instance. Exact counts on individual `n=24,36,48` instances were 200, 380, and 762 solutions respectively.
- **Not established:** average-case exponential hardness, best-algorithm runtime lower bounds, quantum resistance, or a novel primitive.
- **Prior art:** 2011 paper explicitly discusses hard planted CSPs as potential one-way-function sources.

## Threshold corrections

The lower-case `l_s,l_l` values in the 2011 table are truncated-Poisson mean-degree thresholds. They must not be used directly for a fixed regular-degree sampler. For regular 6-in-12, the relevant entries are `L_s=6`, `L_l=12`. Earlier regular-degree comparisons for 2-in-4 and 5-in-10 that used Poisson values are also not to be treated as regular-ensemble phase evidence.

## Rewriting-based one-way functions and HRG parsing (R22–R25)

| Claim | Status | Scope / limitation |
|---|---|---|
| STAF (Semi-Thue Almost-Function) is weakly one-way if one-way functions exist. | **Proven conditionally in the cited paper** | Kojevnikov–Nikolenko (STACS 2008); not an unconditional OWF or independent hardness assumption. |
| PTF (Post Transformation Function) is weakly one-way if one-way functions exist. | **Proven conditionally in the cited paper** | Same limitation; construction encodes a bounded deterministic rewrite computation. |
| TMSF for efficiently encoded combinatorial families expressive enough to model deterministic TMs is weakly one-way if OWFs exist. | **Proven conditionally in the 2009 paper** | Completeness / universal-computation transfer; not a practical natural function. Authors explicitly note the random-TM / hard-instance selection problem. |
| Rewriting systems as a class are intrinsically hard to invert. | **Not established** | STAF/PTF/TMSF do not prove this. Their result is conditional on OWFs existing. |
| A fixed HRG can have NP-complete parsing. | **Proven for particular fixed grammars / model in Björklund et al. (2021)** | Worst-case graph parsing, not average-case parsing under a forward sampler. |
| A random graph generated by an HRG with an NP-complete parser is hard to parse on average. | **Unsupported / open in this project** | The uniform-generation result found is for non-ambiguous HRGs; no matching hardness theorem for the same distributions has been established here. |
| Naive planted Hamiltonian-cycle instances with random background edges are hard to recover. | **Disproved for a standard model** | Broder–Frieze–Shamir give polynomial-time recovery under their random model. This does not kill all Hamiltonian-path-related distributions. |
| A natural, fixed hypergraph rewrite OWF independent of universal-TM encoding or known CSPs has been found. | **Not found** | Still the key open target for this research direction. |

| Claim | Status | Scope / limitation |
|---|---|---|
| Predictive shift-reduce parsing is efficient for a subclass of unambiguous HRGs. | **Supported by published parser construction** | Does not imply every unambiguous HRG parses in polynomial time. |
| Uniform polynomial-time generation is available for non-ambiguous HRGs. | **Proven in Vastarini–Plump (2024)** | No matching result found that their non-ambiguous class contains the known fixed grammars with NP-complete parsing. |
| A fixed non-ambiguous HRG with NP-hard parsing and uniform samplability is known from the sources checked. | **Not established in this audit** | Keep as a literature question, not as a positive claim. |
| Unique parse implies easy parsing for every HRG. | **Not established** | Efficient parsers exist for particular subclasses; no blanket implication established. |
| Unique parse yields a UP-style membership witness. | **Plausible conditional observation** | Requires a canonical polynomial-size parse certificate; graph isomorphism / canonicalization details matter. Do not state as a general theorem without a formal model. |
| Unrestricted local graph expansion grammars can simulate Turing machines. | **Published result for the studied model** | Expressiveness alone is not a cryptographic hardness result. |

| Claim | Status | Scope / limitation |
|---|---|---|
| For the Hamiltonian-path reduction's word adjacency on one-bit binary pairs, any valid path can be found by Euler-trail reconstruction in O(n). | **Proven by direct equivalence** | Each pair is a directed edge `u'_i -> u_i` on two label vertices; a path through all items is an Euler trail. Applies to this exact reduction parameter L=1. |
| For independent random binary pairs of word length L, expected directed adjacency density is `1 - 2^{-L}`. | **Proven probabilistically** | Coordinates are independent and each binary equality holds with probability 1/2. |
| A randomized insertion heuristic found paths in 120/120 sampled L=2,3,4 instances up to n=256. | **Experimentally supported** | Finite random samples only; not a worst-case guarantee and not a proof about the exact distribution of uniform HRG derivations. |
| The naive independent-random-word distribution is a useful hard average-case candidate for this HRG reduction. | **Rejected** | L=1 has an exact linear algorithm; L>=2 samples are extremely dense and the simple heuristic solved every tested sample. |

## HRG word-adjacency extension and unique-derivation audit (R29–R31)

| Claim | Status | Scope / limitation |
|---|---|---|
| The insertion heuristic finds a verified Hamiltonian path on all tested independent-random word-pair instances for L=2,3,4 through n=1024. | **Experimentally supported** | 150/150 trials; not a universal algorithm or asymptotic proof. Raw data in `data/hrg_word_adjacency_attack.csv` and `data/hrg_word_adjacency_attack_large.csv`. |
| The L=1 instance relation is an Euler-trail problem. | **Mathematically established for this restriction** | Each item is a directed edge on two symbols; Hierholzer solves in O(n). |
| The semantic random-word instances tested are representative of all HRG derivation outputs. | **Not established** | No distributional equivalence to the Vastarini–Plump uniform sampler has been proved. |
| Uniform membership for HRGs is NP-complete for repetition-free graph definitions and EXPTIME-complete when repeated attachments are allowed. | **Proven in Pshenitsyn (2025)** | This is the uniform problem where the grammar is part of the input, not fixed-grammar inversion. |
| Non-ambiguous HRGs can be uniformly sampled in quadratic time. | **Proven in Vastarini–Plump (2024)** | Does not imply parsing is hard; their condition is non-ambiguity of ordered derivation trees up to graph isomorphism. |
| All non-ambiguous HRGs have efficient deterministic parsers. | **Not established** | PSR parsing results apply to a subclass; generalized parsing for arbitrary grammars can be exponential. |
| A non-ambiguous HRG necessarily gives membership in UP under every standard graph representation. | **Not asserted** | Unique derivation suggests a UP-like witness model only after canonicalization and control of isomorphism/mapping witnesses. |
| A fixed, efficiently samplable, non-ambiguous HRG with average-case hard any-derivation recovery has been identified. | **Not found** | This remains a concrete research gap, not a candidate result. |

## R32 — Hidden hyperedge grouping / clique-shadow mapping

| Claim | Status | Scope / limitation |
|---|---|---|
| Replacing k-hyperedges by k-cliques can lose the grouping information that identifies which ordinary edges belonged together. | **Published/theorem-level motivation** | Drewes' HRG survey states this explicitly when explaining the NP-completeness for almost k-connected non-uniform graph languages for k>2. |
| For 3-uniform H, the clique-shadow \(\Phi(H)\) is easy to compute forward. | **Proven by construction** | Each triple produces three graph edges. |
| Inverting a simple 3-uniform clique-shadow is equivalent to triangle edge-decomposition when the preimage triples partition the graph edges. | **Proven by definition** | A valid preimage is a triangle decomposition of the output graph. |
| General triangle edge-decomposition is NP-complete. | **Published** | Holyer's classical result is cited by later triangle-decomposition literature; this does not give average-case hardness for our distribution. |
| Random-greedy linear 3-uniform shadows at hypergraph degree d=9 or 12 appear harder for our exact-cover solver than d=3 or 6. | **Experimentally supported** | Finite samples only; sampler is random-greedy and not claimed uniform. |
| The same finite hard-looking samples also resist an independent MILP attack for 2 seconds. | **Experimentally supported** | Pilot samples only; a time limit is not a proof of hardness. |
| The d=9/12 distribution is asymptotically hard. | **Unknown** | Larger samples at the same constant degree became easy in some trials; the regime may have finite-size effects or structural shortcuts. |
| This already gives a one-way function. | **No** | Worst-case NP-completeness of triangle decomposition is insufficient for cryptographic average-case one-wayness. |
