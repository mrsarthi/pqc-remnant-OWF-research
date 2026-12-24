# HRG reduction word-adjacency diagnostic — results

**Date:** 2026-12-21  
**Script:** `code/hrg_word_adjacency_attack.py`  
**Raw data:** `data/hrg_word_adjacency_attack.csv`  
**Seed:** `2026122101`  
**Runs:** 160 total (10 trials × 4 sizes × 4 string lengths)

## Mathematical relation being tested

In the fixed-grammar NP-completeness reduction described by Drewes, Kreowski and Habel, elements are pairs of equal-length binary words

\[
s_i=(u_i,u_i').
\]

The directed adjacency relation is

\[
i\to j \iff \exists \ell\in\{1,\ldots,L\}:u_i[\ell]=u_j'[\ell].
\]

For independently uniform binary words, the probability of no coordinate match is \(2^{-L}\), hence

\[
\boxed{p_L=1-2^{-L}.}
\]

This is a correction to an early scratch calculation: for binary symbols the one-coordinate match probability is **1/2**, not 1/4.

## Exact result for L = 1

When \(L=1\), item \(i\) is a directed multigraph edge

\[
u_i'\longrightarrow u_i
\]

on the two-symbol vertex set \(\{0,1\}\). A sequence of all items with each consecutive pair satisfying \(u_i=u_j'\) is exactly an Euler trail through all these directed edges. Therefore the any-valid-path problem for this reduction at \(L=1\) is solvable by Hierholzer's algorithm in

\[
O(n)
\]

time after reading the items. This is a formal algorithmic collapse for this parameter restriction, not just a solver observation.

The sampler rejection-samples independent pairs until the Euler-trail degree condition is met. In 40 accepted samples at \(n=32,64,128,256\), the mean number of rejected samples was 1.5, 2.1, 8.9 and 13.4 respectively (maximum 45). The recovered path was verified in all 40 cases.

## Results for L >= 2

For \(L=2,3,4\), the expected directed edge densities are respectively:

\[
0.75,\quad0.875,\quad0.9375.
\]

For \(L\geq2\), each trial samples independent random word pairs **without conditioning on the heuristic succeeding**. A simple randomized insertion heuristic is then run as the attacker: begin with a directed edge and insert each remaining item at the start, end, or an internal gap where the required one or two directed edges exist. Each attempt is bounded by \(O(n^2)\) adjacency checks; the implementation allows at most 500 restarts.

Across 120 independent-input runs (10 trials for each \(n\in\{32,64,128,256\}\) and each \(L\in\{2,3,4\}\)):

- a valid path was found and independently checked in **120/120** runs;
- the maximum number of attempts was 3;
- observed mean densities were near the theoretical values 0.75, 0.875 and 0.9375;
- median attack time at \(n=256\) was approximately 0.127 ms, 0.083 ms and 0.067 ms for L=2,3,4 respectively on this environment.

This is an empirical randomized-heuristic result, not a worst-case polynomial-time theorem. The very high density gives a concrete reason the natural random-string instances are easy to attack.

## What this does and does not establish

**Established for the diagnostic model:**

1. The one-bit string case reduces exactly to directed Euler-trail reconstruction and is linearly solvable.
2. The sampled longer-word cases were attacked successfully by a simple insertion heuristic at all tested sizes.
3. The natural independent-random-binary-word distribution is dense by construction, with expected density \(1-2^{-L}\).

**Not established:**

1. This does not invalidate the NP-completeness theorem for arbitrary worst-case inputs.
2. This is not an implementation of the full HRG derivation encoding / parser.
3. The random-pair distribution is a natural diagnostic distribution for the reduction's semantic Hamiltonian-path instance; it has not been proved identical to the distribution induced by uniformly sampling HRG derivations. For L≥2, samples were unconditioned; a path was found only afterward by the attacker.
4. The insertion heuristic's empirical success does not prove success on all instances or all samplable distributions.

**Decision:** reject this naive random-word sampling route as a cryptographic candidate. It gives a useful explicit example of why worst-case NP-hard graph parsing does not automatically yield hard inversion on naturally random or forward-generated instances.

## Larger-size extension (R29)

A separate extension used the same unconditioned independent-word sampler and the same insertion attack at `n=512` and `n=1024`, for `L=2,3,4`, with five trials per cell. Raw rows are in `data/hrg_word_adjacency_attack_large.csv`.

All **30/30** additional trials produced a verified Hamiltonian path. Median attack times were:

| L | n=512 | n=1024 | Maximum observed time |
|---:|---:|---:|---:|
| 2 | 0.5940 ms | 1.7700 ms | 1.9855 ms |
| 3 | 0.2421 ms | 0.7317 ms | 1.2261 ms |
| 4 | 0.1881 ms | 0.5382 ms | 0.5741 ms |

The observed densities remained near the theoretical values `0.75`, `0.875`, and `0.9375`. The largest attempt count was two. These timings are environment-specific and the insertion method remains a heuristic. The extension supports rejecting the **independent-random-word distribution tested here**; it does not prove a universal polynomial algorithm for this problem, nor does it model the output distribution of every HRG derivation sampler.

### Combined evidence

- `L=1`: 40/40 valid sampled instances recovered by the exact Euler-trail method, with a direct `O(n)` algorithmic equivalence.
- `L=2,3,4`, `n=32,64,128,256`: 120/120 independent-input trials solved by the insertion heuristic.
- `L=2,3,4`, `n=512,1024`: 30/30 additional independent-input trials solved by the same heuristic.
- Total across the original and extended experiments: 190/190 successful path recoveries for the tested sampling rules (including the 40 accepted `L=1` samples).

No trial at `L>=2` was selected based on attack success. `L=1` was rejection-sampled using the exact Euler-trail criterion, because only valid Hamiltonian-path instances are meaningful for the reduction's generated-input question at that parameter value.
