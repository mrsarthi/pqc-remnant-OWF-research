# Treewidth / Induced-Width and Stronger Attack Audit (2026-12-28)

## 1. Main result

The variable-elimination attack does **not** scale favorably. The reason is stronger than the earlier toy vertex-cover result: at target-relevant dimensions, the union quadratic-support graph is essentially complete.

For a first-stage system with H=A0 in F2^(n x 2n) and V a basis of ker(H),

P_i = V^T diag(H_i) V.

An edge (a,b) is present in the union quadratic graph exactly when some row of V has both coordinates a,b equal to 1. Equivalently, the Boolean support graph is the support of the integer Gram matrix V^T V.

For random dense V, a fixed pair is missing with probability approximately (3/4)^n. Therefore the expected number of missing edges is

C(n,2) (3/4)^n.

This collapses extremely quickly.

## 2. Direct induced-width experiment

Minimum-degree induced-width was measured on fresh random full-rank instances. At these dimensions the structured graph was:

| n | edges observed | induced width |
|---:|---:|---:|
| 16 | 119-120 of 120 | 14-15 |
| 32 | 494-496 of 496 | 30-31 |
| 64 | 2016 of 2016 | 63 |
| 128 | 8128 of 8128 | 127 |
| 160 | 12720 of 12720 | 159 |
| 240 | 28680 of 28680 | 239 |
| 320 | 51040 of 51040 | 319 |

At n=64 and above the sampled graphs were complete. A complete graph K_n has exact treewidth n-1, so once the union graph is complete there is no variable ordering that reduces the quadratic elimination width.

The expected number of missing edges under the dense-random support model is:

- n=16: about 1.20
- n=32: about 0.0498
- n=64: about 2.0e-5
- n=128: about 8.3e-13
- n=320: about 5.3e-36

Thus K_320 is not an accidental sample outcome under the random-code support model; completeness is overwhelmingly expected.

## 3. Consequence for the previous vertex-cover attack

The previous direct vertex-cover attack found a small toy advantage. The new scaling experiment explains why that advantage is not a viable target-scale attack.

For K_320,

tau(K_320) = 319,

and treewidth(K_320) = 319.

Therefore any attack that relies only on conditioning variables until all quadratic interactions disappear requires essentially 2^319 branches.

This closes the ordinary primal-graph variable-elimination route.

It does NOT prove the MQ system is hard; it only rules out this particular sparsity/elimination mechanism.

## 4. Stronger test: actual induced-width profiles

At toy n=8,10,12, min-fill and minimum-degree gave the same maximum induced widths on the tested systems.

Mean maximum widths:

| n | structured | rank-matched random |
|---:|---:|---:|
| 8 | 5.4 | 6.8 |
| 10 | 8.2 | 9.0 |
| 12 | 10.2 | 10.9 |

The corresponding mean sums of elimination widths were:

| n | structured | rank-matched random |
|---:|---:|---:|
| 8 | 24.6 | 27.65 |
| 10 | 42.3 | 45.0 |
| 12 | 63.15 | 66.0 |

The structured advantage shrinks rather than grows. This is consistent with the target-scale graph becoming complete.

## 5. Stronger algebraic screen: degree-3 XL/Macaulay rank

A second attack family was tested because graph sparsity could have been a red herring. For each toy system, we built the degree-3 XL/Macaulay linearization: each quadratic equation and each variable-times-equation multiple was represented as a linear equation in Boolean monomials up to degree 3.

Twenty independent instances were tested for n=5,...,10, with rank-matched random alternating-quadratic controls.

Mean row-space ranks of the degree-3 linearization:

| n | structured | control | control - structured |
|---:|---:|---:|---:|
| 5 | 21.6 | 23.85 | 2.25 |
| 6 | 36.15 | 39.55 | 3.40 |
| 7 | 53.95 | 55.90 | 1.95 |
| 8 | 71.35 | 72.00 | 0.65 |
| 9 | 89.65 | 90.00 | 0.35 |
| 10 | 109.90 | 110.00 | 0.10 |

The apparent difference disappears as n grows. By n=10 the random control is essentially at the full available row rank.

Therefore there is no evidence from this degree-3 XL screen that the structured system becomes easier through unusually strong low-degree linearization relations.

This is only a falsification screen; it is not a proof against higher-degree XL/Groebner attacks.

## 6. What stronger attacks remain credible?

The following attack families remain worth testing, in decreasing priority:

### A. Low-weight-codeword / ISD basis recovery

Still the strongest structural lead.

The row-space code contains many expected low-weight words, and toy Stern searches can recover independent low-weight bases. The unresolved issue is the actual target-scale cost of obtaining a useful basis.

The next serious version should use best-known ISD families rather than the simple Stern proxy:

- Dumer
- MMT
- BJMM
- representation-based variants
- quantum variants only after the classical cost is correctly established

Do not turn the earlier 2^60.4 multiplicity-adjusted screen into a security level.

### B. Dedicated MinRank / rank-decomposition attack

Still credible because the structured pencil has a statistically significant low-rank spectrum.

The correct target is not merely "find one low-rank matrix", but recover useful coefficient vectors s and determine whether the recovered coefficient space gives a cheaper inversion procedure.

The earlier n=8..20 experiment showed roughly 1.7x-2.4x more rank <= n/2 combinations than matched random pencils.

This remains an unresolved structural attack.

### C. Higher-degree algebraic attack

Degree-3 XL is currently non-positive. The next meaningful test is degree 4/5 at the largest toy dimensions that remain computationally manageable, with degree-of-regularity tracking rather than raw runtime.

### D. Hybrid low-rank + elimination attack

A potentially stronger hybrid is:

1. recover several low-rank coefficient combinations;
2. transform each quadratic form to a rank-normal form;
3. condition only on the active coordinates of a selected subset;
4. solve the remaining equations linearly or at reduced degree;
5. compare the resulting complexity with generic elimination.

The common-radical experiments so far make a naive shared-radical attack look weak, but they do not rule out a more careful hybrid.

### E. QUBO/SAT/XOR and CP-style solvers

Worth testing only after the algebraic structure is encoded correctly. A direct Boolean encoding may expose propagation that generic Groebner misses, but there is currently no evidence that it will scale better.

## 7. Attack paths that should now be deprioritized

The following are not worth treating as primary attacks unless new evidence appears:

- ordinary quadratic-support variable elimination;
- treewidth-based sparse elimination;
- simple equation ordering by polar rank;
- naive common-radical elimination;
- assuming low rank automatically implies many preimages.

The experiments have now produced negative or weak evidence for each.

## 8. Security interpretation

The research has now separated two very different claims:

1. **Structural anomaly:** established. The candidate's quadratic pencil has an unusual low-rank spectrum and its low-weight codewords are potentially recoverable.
2. **Inversion weakness:** not established. Direct variable elimination collapses at target dimensions, and degree-3 XL does not show a persistent advantage.

This is an important correction to the earlier attack narrative. The low-rank weakness is real, but it is not currently translating into a generic MQ shortcut.

## 9. Next research action

Priority order:

1. implement a target-relevant ISD cost audit for the low-weight basis problem using Dumer/MMT/BJMM-style estimates;
2. perform a dedicated coefficient-space MinRank attack rather than brute-force rank spectrum enumeration;
3. run degree-4/5 Macaulay rank-growth experiments;
4. run the hybrid low-rank-normal-form plus partial elimination experiment;
5. only then revisit quantum acceleration.

Step 6 remains IN PROGRESS. Candidate (n,ell,k,q)=(320,2,640,4) remains UNFROZEN.

No 128-bit claim is established.
