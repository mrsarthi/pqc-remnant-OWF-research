# Rewriting systems and one-way functions: decisive prior-art findings

**Research checkpoint:** 2026-12-21  
**Status:** literature result; no new candidate or experiment claimed.

## Executive summary

Rewriting systems have already been used to define **complete combinatorial one-way functions**, conditionally on the existence of one-way functions in the first place. The key papers are Kojevnikov and Nikolenko (STACS 2008) and their expanded follow-up *On Complete One-Way Functions* (2009).

This is important prior art, but it does **not** show that rewriting systems are intrinsically one-way, and it does not give a practical new cryptographic primitive. The construction encodes deterministic computation / Turing-machine simulation into a string-rewriting problem. The authors explicitly identify the practical gap: their universal construction effectively samples a machine and hopes it happens to represent a hard problem.

The new lesson for our research is that **deterministic-restricted rewriting** is a known way to turn a broad nondeterministic rewrite relation into a polynomial-time forward map while preserving a conditional one-way property. This mechanism is prior art. Merely moving it from strings to graphs or hypergraphs would not be a novelty claim.

---

## 1. Semi-Thue Almost-Function (STAF)

A semi-Thue system is a finite collection of string replacement rules. A rule has the form

\[
 u\to v
\]

and can be applied to an occurrence of `u` inside a word.

Let \(\Gamma\) be the public rewrite system and \(x\) the input word. The paper distinguishes unrestricted rewriting from a restricted step relation in which **exactly one rule application is available** at the current word. Write this unique-step relation schematically as

\[
 x\;\overset{!}{\Rightarrow}_{\Gamma}\;x'.
\]

The STAF construction simulates this unique rewrite process for a polynomially bounded number of steps. In the stated version, the cutoff is

\[
 t(|x|)=|x|^2+4|x|+2.
\]

If the process reaches a terminal word \(y\) within the cutoff and preserves word length, the output is \((\Gamma,y)\). If the required unique, terminating, length-preserving process does not occur, the function returns the input pair. This makes the forward map polynomial-time computable.

**Theorem reported in the 2008 paper:** if one-way functions exist, STAF is weakly one-way. This is a conditional theorem, not an unconditional proof that STAF is hard to invert. It also does not prove a \(2^{\Omega(n)}\) lower bound against every inversion algorithm.

### Interpretation

The useful mathematical trick is not “rewriting is hard.” It is:

1. Start with a rewrite system that may have many possible moves.
2. Restrict the forward computation to states with exactly one applicable move.
3. Stop / return the input when the required deterministic behaviour is absent.
4. Use the rewrite system's ability to simulate deterministic computation.

This yields a polynomial-time map with a conditional one-wayness theorem.

## 2. Post Transformation Function (PTF)

The same paper gives another combinatorial function based on a PCP-like pair-rewriting process. It bounds the number of simulated steps polynomially (the paper uses an \(n^4\) bound) and uses a one-step lookahead to treat a choice as deterministic when the alternative branch immediately dies.

The paper's theorem is again conditional: if one-way functions exist, PTF is weakly one-way.

PTF is further evidence that combinatorial rewriting can host universal computation and conditional one-way functions. It is not evidence for a new hardness assumption independent of existing one-way functions.

## 3. The 2009 complete-function generalization (TMSF)

The follow-up paper formalizes a general family of combinatorial problems

\[
S=(X,f_1,\ldots,f_m)
\]

and a deterministic restricted transition relation. It studies efficiently encoded problem families expressive enough to model deterministic Turing machines.

The paper's Theorem 4 states, in substance, that **if one-way functions exist**, the associated Turing-machine simulation function (TMSF) for every efficiently encoded family in this class is a weak one-way function.

The proof route uses the fact that an efficiently encoded universal computation can represent the computation underlying an arbitrary one-way function. This is a completeness / transfer result: the rewrite-based function inherits hardness if one-way functions exist elsewhere.

### The authors' own practical caveat

The paper explicitly says this is not yet a practical cryptographic construction. In its discussion, the generic recipe amounts to sampling a Turing machine at random and hoping to obtain precisely one that represents a hard problem. The authors identify finding a useful natural combinatorial family with an effective hardness basis as the missing insight.

This caveat is central to our project. We should not mistake a universal-machine encoding for the discovery of a new natural one-way function.

## 4. Consequences for hypergraph / causal rewriting

A graph or hypergraph rewrite formalism that can simulate deterministic computation could, in principle, host a corresponding universal-machine construction. But that would be a representation change, not a new cryptographic foundation.

Therefore, the following are **not sufficient novelty claims**:

- “The graph topology changes during rewriting.”
- “The graph-rewrite system is computationally universal.”
- “Some instances of parsing/reachability are NP-hard.”
- “The output has many possible rewrite histories.”

A potentially useful new result would need a natural, fixed, efficiently samplable family of small hypergraph rewrite rules such that the actual forward-generated output distribution has a difficult **any-valid-preimage** problem, without obtaining the hardness merely by embedding an arbitrary Turing machine or a known planted CSP.

## 5. Fixed hyperedge-replacement grammars and parsing

Björklund, Drewes, Ericson and Starke (JCSS 2021) report that parsing for hyperedge-replacement grammars (HRGs) can be NP-complete even for a fixed grammar. The source explains the combinatorial source of the hardness: a graph may have exponentially many candidate subgraphs / decompositions that could correspond to nonterminals in a derivation.

The same paper identifies structural restrictions that make parsing polynomial for a subclass. In particular, reentrancy preservation and order preservation restrict the number of candidate decompositions enough to support an efficient parser.

This is a real worst-case result, but there is a critical gap for our purposes:

- HRG parsing asks whether a graph has a derivation / finds a derivation.
- A generative function would sample a derivation and output its graph.
- Cryptographic relevance depends on how difficult parsing is for graphs produced by that **specific sampler**, not for arbitrary worst-case input graphs.

Vastarini and Plump (2024) give efficient uniform generation for non-ambiguous HRGs. This provides a principled sampler for that restricted class, but the sources located in this checkpoint do not establish that the NP-complete fixed-HRG parsing examples lie in the same non-ambiguous class. We must not combine those two results as if they already prove average-case hardness.

## 6. A natural Hamiltonian-path planting route is not attractive

One standard fixed-HRG NP-hardness reduction encodes Hamiltonian-path membership. But hidden Hamiltonian cycle/path instances formed by planting a Hamiltonian cycle and adding random edges have known polynomial-time recovery algorithms (Broder, Frieze and Shamir, 1991; journal version 1994), under the paper's stated random model.

This does not solve every Hamiltonian-path distribution. It does kill the naive plan “plant a Hamiltonian cycle and obscure it among random edges, then rely on the NP-completeness of Hamiltonian path.” We should not spend resources implementing that simple planting route.

## 7. Research decision

### Do not spend resources on

- Reimplementing STAF/PTF/TMSF as if they were new candidates.
- Generic Turing-machine encodings inside hypergraph rules.
- More arbitrary A/B/C rewiring variants without a new, identifiable source of hardness.
- Naive planted Hamiltonian-cycle / Hamiltonian-path HRG instances with random background edges.
- Treating fixed-grammar NP-completeness as evidence of average-case one-wayness.

### The only worthwhile next target in this subdirection

Find a **natural fixed hypergraph-rewriting family** with all of the following:

1. A small, explicit finite set of local rewrite rules.
2. A deterministic, polynomial-time forward derivation from a sampled seed.
3. A polynomial-time sampler for the seed / derivation distribution.
4. Output is the final graph/hypergraph (not the derivation trace).
5. The inversion task accepts any valid seed or derivation producing that output.
6. Existing reductions / known attacks do not immediately reduce it to a standard SAT/CSP, Hamiltonian-path, or universal-TM encoding.
7. A concrete average-case hardness mechanism or experimentally testable prediction exists.

No such family has been identified yet. **Current status: unresolved research question; not a candidate.**

---

## Primary references

1. A. Kojevnikov and S. Nikolenko, “New Combinatorial Complete One-Way Functions,” STACS 2008. arXiv: https://arxiv.org/abs/0802.2863 . Dagstuhl record: https://drops.dagstuhl.de/entities/document/10.4230/DagSemProc.08111.15 .
2. A. Kojevnikov and S. Nikolenko, “On Complete One-Way Functions,” *Problems of Information Transmission* 45(2), 168–183 (2009). DOI: https://doi.org/10.1134/S0032946009020082 .
3. A. Björklund, F. Drewes, A. Ericson and M. Starke, “Uniform parsing for hyperedge replacement grammars,” *Journal of Computer and System Sciences* 118 (2021). DOI: https://doi.org/10.1016/j.jcss.2020.10.002 .
4. H. Hoffmann and M. Minas, “Generalized Predictive Shift-Reduce Parsing for Hyperedge Replacement Graph Grammars” (2019). Search record: https://www.researchgate.net/publication/333852435_Generalized_Predictive_Shift-Reduce_Parsing_for_Hyperedge_Replacement_Graph_Grammars .
5. F. Vastarini and D. Plump, “Random Graph Generation in Context-Free Graph Languages” (2024). arXiv: https://arxiv.org/abs/2410.00541 .
6. A. Z. Broder, A. M. Frieze and E. Shamir, “Finding Hidden Hamiltonian Cycles,” STOC 1991. ACM record: https://doi.org/10.1145/103418.103442 .
7. A. Z. Broder, A. M. Frieze and E. Shamir, “Finding hidden Hamiltonian cycles,” *Random Structures & Algorithms* (1994). Search record: https://doi.org/10.1002/rsa.3240050303 .

## 8. The unresolved intersection: unambiguous HRGs, hard parsing, and uniform sampling

A further targeted literature check found an important separation:

- Hoffmann and Minas (2019) state that predictive shift-reduce parsing is efficient for a **subclass of unambiguous HR grammars**. Their generalized parser for arbitrary HRGs explores several parses in parallel when conflicts occur; its worst-case complexity can be exponential.
- Vastarini and Plump (2024) give polynomial-time uniform random generation for **non-ambiguous HRGs**.
- The standard fixed-HRG NP-complete parsing results are described separately; the sources checked do not establish that those particular hard grammars are non-ambiguous or belong to the uniformly samplable subclass.

This is not a proof that unambiguous HRG parsing is easy. Nor is it a proof that it is hard. The exact intersection has not been established by the literature located in this checkpoint.

### Why this could matter

If a fixed, non-ambiguous HRG had hard membership / parsing and a polynomial-time uniform sampler, it would give us a much cleaner forward-generated distribution than an arbitrary ambiguous grammar. But worst-case NP-hardness would still not establish that random graphs drawn from that sampler are hard to parse.

There is also a complexity-theoretic caution: if a grammar has a unique polynomial-size parse witness in a sufficiently canonical sense, its membership problem has a unique-witness flavour (UP-type). Claiming NP-completeness for such a language would have consequences for the relationship between NP and UP. Because graph isomorphisms and derivation-witness canonicalization matter, this observation is a diagnostic, not a theorem about every HRG notion of unambiguity.

**Decision:** keep the intersection as a narrowly defined literature question, not an implementation target yet. First find a precise theorem or explicit grammar. Do not run random sampling experiments before the candidate grammar and its ambiguity properties are established.

## 9. Related graph-expansion grammar boundary

A 2024 *Theoretical Computer Science* paper on local graph expansion grammars reports that unrestricted graph expansion grammars can simulate Turing machines, while natural restrictions yield more controlled graph languages (including pumping / semilinearity properties) and, in the local-DAG setting studied, polynomial parsing results. This reinforces the same boundary seen above: unrestricted formalisms can encode arbitrary computation, while restrictions that enable efficient parsing can suppress the source of worst-case complexity. It is useful classification literature, but no cryptographic candidate follows from it.

Reference: *On the power of local graph expansion grammars with and without additional restrictions*, TCS 1015 (2024), 114763. https://doi.org/10.1016/j.tcs.2024.114763

## Further audit: uniform membership, non-ambiguous generation, and unique-witness parsing

### Pshenitsyn (2025): uniform membership is a different problem

Tikhon Pshenitsyn, *Complexity of the Uniform Membership Problem for Hyperedge Replacement Grammars*, arXiv:2501.08082: https://arxiv.org/abs/2501.08082

The paper defines **uniform membership** as receiving both an HRG `G` and a graph/string `H`, then deciding whether `H` belongs to `L(G)`. It proves NP-completeness for repetition-free HRGs and EXPTIME-completeness when repeated attachment nodes are permitted, including string-generating restrictions in the latter result. This is not the same as fixed-grammar parsing. A cryptographic function that simply outputs a variable grammar along with a graph would be a generic grammar-instance encoding, not a fixed small-rule primitive; it risks duplicating universal-computation/complete-OWF constructions.

### Unique derivations and the sampler/parser intersection

Vastarini and Plump define a grammar as ambiguous if two distinct ordered derivation trees yield isomorphic hypergraphs. Their non-ambiguous HRG sampler generates size-`n` outputs uniformly in `O(n^2)` time. This is attractive for defining a clean output distribution. However, Hoffmann–Minas' efficient predictive shift-reduce parser applies only to a subclass of unambiguous HRGs; their generalized parser pursues multiple parses and has exponential worst-case complexity for arbitrary HRGs.

A 2026 work-in-progress, *Parsing Hypergraphs using Context-Free Positional Grammars*, explicitly distinguishes ambiguity in graph generation from ambiguity in graph recognition, but does not yet settle the class of HRGs admitting its parser. https://arxiv.org/abs/2601.03896

A useful complexity caution follows: if each accepted canonical graph has exactly one polynomial-size canonical derivation witness, then recognition has a unique-witness (UP-like) certificate. This is not automatically a theorem for every definition of non-ambiguous HRG, because concrete graph representations can create multiple isomorphism maps or derivation-match certificates. Any construction must make the output representation and witness canonical. Under standard polynomial many-one reductions, if such a language were NP-hard while also in UP, then NP=UP. Thus our target should not be stated as “find an NP-complete non-ambiguous HRG” without confronting this implication. UP-type or average-case hardness is the more coherent possibility.

### Current decision

The intersection of (a) fixed grammar, (b) non-ambiguous generation, (c) O(n^2) uniform sampling, and (d) nontrivial average-case any-parse recovery remains unidentified. No arbitrary grammar experiment is justified before an explicit grammar and a proof of its properties are available.
