# Planted locked-CSP findings — current strongest mathematical lead

## Core inverse problem

Let `K=2q`, `R=q`, and let the hidden balanced assignment be `x* ∈ {0,1}^n` with `|x*|=n/2`. The public hypergraph has `m=nL/K` constraints, each containing `K` variables, and every variable appears in exactly `L` constraints. Every constraint is planted-compatible:

\[
\sum_{i\in e}x_i^*=q\qquad\text{for every }e\in E.
\]

The public output is the constraint hypergraph `H=(V,E)`. The inversion problem is to find **any** `z∈{0,1}^n` satisfying

\[
\sum_{i\in e}z_i=q\qquad\forall e\in E.
\]

Because the predicate is balanced, `x*` and its complement are always valid solutions. Other solutions are also valid inversions. Uniqueness is not assumed.

## Literature: regular and Poisson degree ensembles must not be mixed

Zdeborová and Krzakala (2011), *Quiet Planting in the Locked Constraint Satisfaction Problems*, identify an easy–hard–easy pattern in planted locked CSPs. Their phase table states, at the level of their statistical-physics analysis, that the planted ensemble has exponentially many solutions and a hard search region between the dynamical/reconstruction threshold and the satisfiability threshold; above the satisfiability threshold there are typically one or two solutions, with another high-density transition to an easy regime. The paper explicitly mentions hard planted CSPs as a possible source of one-way functions, but does not prove cryptographic one-wayness.

For balanced 6-in-12, their Table 3.1 gives **separate** values:

- Regular ensemble: `L_s=6`, `L_l=12`.
- Truncated-Poisson ensemble: `l_s=5.586`, `l_l=11.00` (with `l_d=3.502`).

An earlier note incorrectly compared our fixed regular degree `L=6` with the Poisson interval `5.586<l<11`. That comparison is withdrawn. Our old degree-6 switch-chain tests were at the listed regular satisfiability threshold `L_s=6`, not demonstrably in the interior of the regular hard region.

For regular balanced locked problems, the paper states the separation/reconstruction threshold lies between degrees 2 and 3; hence `L=5` is the meaningful interior regular parameter below the regular satisfiability threshold `L_s=6`. This is the parameter tested in the new uniform-by-rejection sampler below. These phase boundaries are theoretical/statistical-physics results for the stated ensemble, not cryptographic lower bounds.

## New sampler: uniform simple regular factor graphs

The earlier cyclic-start switch chain was not proved to mix to the target regular ensemble. We replaced it with a configuration-model rejection sampler.

Set `N=n/2`, `q=K/2`, and `M=NL/q=nL/K`. For each planted colour class independently:

1. Create `L` distinguishable stubs for each of the `N` variables.
2. Uniformly shuffle all `NL=Mq` stubs.
3. Divide them into `M` labelled groups of `q` stubs (the constraint nodes).
4. Reject if any group contains the same variable more than once.

Conditioned on no repeated variable/constraint incidence, every labelled simple `(L,q)`-biregular bipartite incidence graph has the same number `(L!)^N(q!)^M` of stub realizations. Thus this is uniform over labelled simple biregular incidence graphs. We independently sample the two colour classes, pair their labelled constraint nodes, combine each pair into one `2q`-uniform edge, and randomly relabel all vertices.

The sampler allows distinct labelled constraints to have identical scopes; those are repeated constraint records, not parallel variable/constraint incidences. The output therefore matches the usual labelled-factor-node regular model, subject to the precise convention about repeated constraint scopes in a particular paper/model. Source: `code/planted_regular_k_in_2k.py`.

This sampler is a much better-defined regular planted-CSP distribution than our earlier cyclic switch chain. It is not a new cryptographic mechanism: it samples a known planted locked-CSP family.

## GF(2) structural attack

Let `A` be the `m×n` incidence matrix. Every exact `q`-in-`2q` solution satisfies

\[
Az=0\pmod 2\quad(q\text{ even}),\qquad Az=\mathbf1\pmod2\quad(q\text{ odd}).
\]

For 6-in-12, `q=6` is even, so every valid solution lies in `ker_GF(2)(A)`. If `rank(A)=r`, there are `2^(n-r)` parity candidates; check each against the original integer constraints. This is a valid structural attack and a finite exhaustive-counting method, not a lower bound on the best attack.

## Degree-5 regular 6-in-12 experiments

The main clean-sampler HiGHS results are in `data/uniform_regular_6in12_L5_simple_sampler_milp.csv` and `data/uniform_regular_6in12_L5_simple_sampler_larger_milp.csv`.

| n | m=5n/12 | HiGHS result | Time |
|---:|---:|---|---:|
| 36 | 15 | Found valid alternative preimage | 0.011 s |
| 48 | 20 | Found valid alternative preimage | 0.048 s |
| 60 | 25 | Found valid alternative preimage | 0.347 s |
| 72 | 30 | Found valid alternative preimage | 1.318 s |
| 84 | 35 | Found valid alternative preimage | 7.051 s |
| 96 | 40 | Found valid alternative preimage | 8.627 s |
| 108 | 45 | No feasible incumbent within 10 s | 10.003 s |
| 120 | 50 | No feasible incumbent within 10 s; same saved instance retried for 20 s with no incumbent | 10.002 s / 20.003 s |

The saved `n=108` instance was separately retried with a 30-second limit; HiGHS still returned no feasible incumbent. See `data/uniform_regular_6in12_L5_saved_milp_retries.csv`. The first combined retry command was externally terminated while processing `n=120`; that external termination is not counted as a solver result. A separate 20-second retry for the same saved `n=120` instance is recorded in `data/uniform_regular_6in12_L5_saved_milp_retry_n120.csv`.

The solver results are mixed: alternative preimages were found quickly up to `n=96`; two larger saved instances resisted HiGHS for 20–30 seconds. This is a concrete finite scaling signal consistent with the literature's predicted hard phase, but it is only one exact MILP solver, one/few instances per size, and short cutoffs. It is not an average-case lower bound.

## Exact finite solution counts

For each listed instance, every integer 6-in-12 solution necessarily lies in the computed GF(2) kernel. We enumerated the entire kernel and checked the original integer constraints, so these counts are exact for the recorded finite instance:

| n | m | GF(2) rank | Nullity | Candidates checked | Exact satisfying assignments |
|---:|---:|---:|---:|---:|---:|
| 24 | 10 | 10 | 14 | 16,384 | 200 |
| 36 | 15 | 15 | 21 | 2,097,152 | 380 |
| 48 | 20 | 20 | 28 | 268,435,456 | 762 |

All three generated instances were directly checked to satisfy the planted assignment and its complement. Counts and instance files are in `data/uniform_regular_6in12_L5_simple_exact_n24.json`, `...n36.json`, `...n48.json`, with input files `data/uniform_regular_L5_n*_instance.txt`. C++20 checker: `code/exact_gf2_count_cpp.cpp`; driver: `code/exact_count_uniform_regular.py`.

These counts establish many valid preimages at small sizes, not that their number is asymptotically exponential. The 2011 phase analysis predicts exponentially many solutions in the lower hard regime, which is qualitatively consistent, but our three finite samples do not establish that asymptotic claim.

## Earlier models and negative results

- The A/B/C state-dependent-topology toy model lost information when topology was erased; hiding internal topology did not create hardness.
- Planted 1-in-3 exact cover: backtracking solved tested sizes up to `n=60` in few nodes; rejected.
- 2-in-4, degree 3: GF(2) reduction and HiGHS found valid inversions through `n=192` in the recorded runs; this parameter is not retained as a strong lead.
- 5-in-10, degree 5: the local-switch sampler produced extra solutions; HiGHS found valid inversions at `n=40,60,80`; not retained as the best lead.
- 6-in-12, degree 6: old switch-chain samples had 8 exact solutions at `n=48`; HiGHS solved `n=48,60,72` but timed out on several larger samples. The old `L=6` threshold interpretation is withdrawn because it mixed regular and Poisson thresholds.

## Decision

1. **General hypergraph rewriting is not disproven.** The A/B/C toy and the old cyclic switch chain failed to give evidence of hardness; this does not rule out other rewrite classes.
2. **The degree-5 regular 6-in-12 planted locked CSP is a real, literature-backed hard-search benchmark.** The 2011 phase analysis places regular `L=5` between the separation threshold (between 2 and 3) and regular satisfiability threshold `L_s=6`; our clean regular samples and solver scaling are consistent with that picture.
3. **It is prior art, not a new foundation.** The 2011 paper explicitly identifies hard planted instances as a possible source of one-way functions. No cryptographic hardness proof or post-quantum analysis is known from the evidence assembled here.
4. **The rewriting operation adds no demonstrated hardness.** Our first switch chain was only a sampler; the new generator samples the same known regular factor-graph family directly. To make a new contribution, rewriting must change the induced inversion distribution in a mathematically distinct way, not merely produce the known CSP.
5. **Further testing is justified only as a benchmark study**, using multiple independent samples, saved-instance attacks, and algorithms independent of HiGHS. Do not spend compute tuning arbitrary local rewrite rules or increasing time limits without a specific algorithmic question.
