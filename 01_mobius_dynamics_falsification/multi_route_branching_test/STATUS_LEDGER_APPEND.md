## Independent sandbox experiment: variable offspring and initial population size

**Status:** Completed as an independent toy reconstruction; not yet reproduced against the project's Windows implementation.

**Model:** Discrete Möbius/simple-cycle graph; each particle creates `floor((BMAX+1)z/(Q+1))` children based on current fixed-point logistic state; route offsets `[1,3,5,7]`; route-dependent logistic salt; integer route cost plus logistic-dependent cost; pruning when accumulated decay exceeds `DMAX`.

**Results:** 360 explicit-vs-aggregated equivalence checks passed. Across 100 trials for each initial population size 1/2/4, selective pruning and surviving populations were observed. For the tiny exact audit (N=4, Q=15, T=4, BMAX=3, DMAX=9), a single-particle input universe of 128 states produced 57 distinct outputs. A multiset meet-in-the-middle attack found verified any-preimages in 30/30 two-particle and 20/20 four-particle sampled cases.

**Structural limitation:** The prototype has independent particle lineages. Its multi-particle output is a multiset union of single-particle outputs, enabling meet-in-the-middle reconstruction. This is a small-domain attack, not a demonstrated polynomial-time attack in the security parameter.

**No hardness or quantum-resistance claim.** The project LLM must reproduce the experiment against the actual project code and determine whether the project's rules include genuine cross-particle interactions before adopting these results.
