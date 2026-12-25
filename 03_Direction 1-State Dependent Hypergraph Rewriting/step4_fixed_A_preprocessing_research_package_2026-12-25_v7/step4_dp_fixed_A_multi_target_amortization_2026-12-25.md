# Step 4 Research Addendum — Reusable DP Preprocessing for Fixed-A Preimage Targets

**Date:** 2026-12-25  
**Roadmap position:** Step 4 — quantum-preprocessing attacks against the complete history-preserving endpoint computation  
**Subtask:** inspect a target-independent dynamic-programming table for repeated subset-sum targets under one fixed matrix A.

## Executive result

A second, older quantum Subset Sum method gives a genuinely reusable preprocessing structure for the fixed-A setting.

Allcock, Hamoudi, Joux, Klingelhöfer and Santha (2022) construct a residue-count DP table that is independent of the subset-sum target. Once built, the same table supports target-specific quantum searches in the residue class of each target. Their worst-case quantum algorithm runs in \(\widetilde O(2^{M/3})\) time for an M-item subset-sum instance.

For our exact product-group-to-integer encoding, the item list depends on A but not on the requested output y. Thus the DP table can be prepared after A is known and before the challenge input arrives.

**Result:** this is a valid fixed-A reusable preprocessing route for polynomially many future, challenge-independent targets, but it does not reduce the exponential per-target search exponent. Its \(2^{M/3}\) exponent is worse than the 2026 QRAQM 7-SUM upper bound \(2^{2M/7}\). It is useful as a lower-memory/classical-table comparison, not as a stronger attack.

This conclusion concerns the cited algorithms. It is not a lower bound against new batched quantum algorithms.

---

## 1. Why this applies to our fixed-A preimage problem

For a fixed matrix A, the preimage equation is

\[
\sum_{j=0}^{k-1} b_j a_j = y \pmod q,
\qquad b_j\in\{0,1\},
\]

where \(a_j\in(\mathbb Z_q)^n\) are the columns of A.

The exact base-\(\beta\) reduction already verified in the preceding research report converts this to ordinary integer Subset Sum. Define

\[
h=\lceil\log_2(k+1)\rceil,
\qquad M=k+nh,
\]

and

\[
\beta=k(q-1)+q(2^h-1)+1.
\]

The M item weights consist of k column-derived items and nh slack items. **For fixed A, all M weights are fixed across targets y.** Only the encoded integer target

\[
Z(y)=\sum_{r=0}^{n-1}(y_r+kq)\beta^r
\]

changes.

The total sum of all encoded item weights is exactly

\[
\sum_{i=1}^{M}w_i=(\beta-1)\sum_{r=0}^{n-1}\beta^r=\beta^n-1.
\]

For the intended non-degenerate range \(\ell\ge2\), this is below \(2^{4M}\), satisfying the magnitude condition used by the 2022 algorithm. If a column-derived item is zero (an all-zero column of A), it can be removed from the subset-sum instance and its bit fixed to zero without changing whether a target has a preimage.

The exact encoding's solution-preservation proof and 72 exhaustive small-instance checks are documented in the earlier Step 4 report.

## 2. The reusable DP table from the 2022 paper

The paper defines

\[
t_p[i,r]=\#\left\{S\subseteq\{1,\ldots,i\}:\sum_{j\in S}w_j\equiv r\pmod p\right\}.
\]

It is computed by

\[
t_p[i,r]=t_p[i-1,r]+t_p[i-1,(r-w_i)\bmod p],
\]

with \(t_p[0,0]=1\) and all other initial entries zero.

For M items and modulus p:

- DP construction time: \(O(M^2p)\).
- Number of table counters: \((M+1)p\).
- Each counter requires at most M+1 bits, so straightforward table storage is \(O(M^2p)\) classical bits.
- Given random access to the table, the paper's rank-to-subset routine returns the I-th subset in a specified residue bin in \(O(M^2)\) time.

For a target Z, the search is restricted to the bin

\[
T_{p,Z\bmod p}=\left\{S:\sum_{i\in S}w_i\equiv Z\pmod p\right\},
\]

and the marking predicate checks the exact equality

\[
\sum_{i\in S}w_i=Z.
\]

The table itself does not depend on Z. The 2022 paper explicitly says its subset-sum tables do not depend on the target and proves a worst-case quantum \(\widetilde O(2^{M/3})\) algorithm.

The quantum algorithm requires coherent access to the classical table while searching in superposition. This is still a memory-model assumption; it is not an ordinary CPU-only lookup algorithm.

## 3. Cost for one target

Choose

\[
p\asymp2^{M/3}.
\]

Then:

\[
T_{\rm DP}=\widetilde O(M^2p)=\widetilde O(2^{M/3}).
\]

For a fixed target, the paper bounds the expected size of its target residue bin by

\[
\widetilde O(2^{2M/3}),
\]

using a random prime p and the assumption that the encoded item magnitudes are bounded as above. Quantum search over that bin requires approximately the square root of its size, with the rank-to-subset query supplied by the DP table:

\[
T_{\rm search}=\widetilde O(2^{M/3}).
\]

Thus the total one-target cost is

\[
\boxed{T_{\rm one}=\widetilde O(2^{M/3}).}
\]

This is a proven upper bound for the paper's Subset Sum algorithm, under its stated quantum random-access memory model and success analysis.

## 4. Reuse over multiple targets

### 4.1 What can be reused

For fixed A and one chosen prime p, the attacker can construct t_p once. That table supports every target Z through the target residue \(Z\bmod p\). The DP table need not be rebuilt when y changes.

For a future challenge sequence whose targets are independent of the preselected prime(s)—as they are if p is chosen during preprocessing and the fresh challenge input x arrives later—the same stored table can be used to answer multiple target queries.

### 4.2 What remains target-specific

Each target needs:

1. Compute its encoded integer Z(y) and residue \(Z(y)\bmod p\).
2. Prepare the target-specific search over that residue bin.
3. Evaluate the exact-sum predicate \(\sum_i w_i=Z(y)\).
4. Run a fresh target-specific quantum search/amplitude-amplification procedure and extract a witness.

The prepared table does not encode a solution for every target. The quantum search is not eliminated by the DP precomputation.

### 4.3 One prime versus a polynomial batch

The 2022 proof establishes its bin-size guarantee for a fixed target and random p. It does not claim a worst-case bound simultaneously for every possible target residue under one p.

For a batch of Q targets fixed independently of the randomly chosen p, one can make a simultaneous guarantee by applying a union bound: increase the allowed bin-size threshold by a polynomial factor in Q and M, so the probability that any of the Q bins exceeds its threshold is small. This adds only polynomial factors to Grover search for polynomial Q; it does not change the \(2^{M/3}\) exponent.

Alternatively, the attacker can prepare \(R=O(\log Q+\lambda)\) independently sampled primes and their DP tables. For each target it inspects the corresponding bin counts and uses a table with a suitably small bin. With independent target values relative to the preprocessing primes, the probability that a target has no acceptable table decreases exponentially in R. This multiplies preprocessing/storage by O(log Q + λ), still only a polynomial/logarithmic factor for polynomial Q.

**Important limitation:** neither argument gives a uniform guarantee for all possible targets chosen adversarially after seeing the preprocessing primes. The current frozen Model A uses fresh challenge inputs independent of the preprocessed primes, so that stronger adversarial-target guarantee is not automatically required; nevertheless the distinction must be stated in any formal game.

### 4.4 Batch cost

For polynomial Q and challenge-independent targets, the reusable-table route has the form

\[
T_{\rm pre}=\widetilde O(2^{M/3}),
\]

plus target-specific work

\[
T_{\rm per\ target}=\widetilde O(2^{M/3}).
\]

Therefore, sequentially answering Q targets costs

\[
\boxed{T_{\rm batch}=\widetilde O((Q+1)2^{M/3})}
\]

up to additional polynomial factors needed for a simultaneous high-probability batch guarantee.

Peak DP-table storage is \(\widetilde O(2^{M/3})\) bits up to polynomial factors, plus the coherent-addressing mechanism. Each query needs a fresh search workspace.

The preprocessing is reusable, but the per-target exponential exponent remains unchanged.

## 5. Comparison with the 2026 QRAQM 7-SUM algorithm

| Method | One-target time | Main data memory | Reusable across targets? |
|---|---:|---:|---|
| 2022 DP + quantum search | \(\widetilde O(2^{M/3})\) | Classical DP table \(\widetilde O(2^{M/3})\) bits, coherently addressed | Yes; table is target-independent |
| 2026 QRAQM 7-SUM | \(\widetilde O(2^{2M/7})\) | Dynamic QRAQM dictionaries \(\widetilde O(2^{2M/7})\) entries | Some A-only and per-vertex data reusable; target checker/search remains per target |

Since

\[
\frac{2}{7}<\frac{1}{3},
\]

the 2026 method has the better asymptotic single-target exponent. The 2022 method is notable because it makes the target-independent preprocessing especially explicit and uses a classical DP table with coherent addressing, but it does not improve the best known upper bound for our encoded preimage search.

The 2026 method's target-specific checker remains same-order as its setup; perfect setup sharing did not improve its exponent. The 2022 method also leaves a same-exponent quantum search per target. Thus neither audited method gives a polynomial-time or sublinear-in-T fast-forwarding attack.

## 6. Small exact implementation audit

A reproducible toy implementation was written for the exact base-\(\beta\) encoding at

\[
n=2,\quad \ell=3,\quad k=6,\quad q=8,\quad M=12,\quad p=19.
\]

It:

1. Generated one fixed matrix A and its M encoded item weights.
2. Built the DP table once.
3. Exhaustively checked all 19 residue-bin counts against direct subset enumeration.
4. Exhaustively checked every rank-to-subset query in every residue bin.
5. Tested all \(q^n=64\) possible target vectors y.
6. Verified that every target used exactly the same item list and the same DP table.

Result:

\[
\boxed{64/64\text{ target vectors passed; all residue bins and ranks matched exactly.}}
\]

This validates the classical DP dependency split and rank/unrank recurrence on the small test. It does **not** implement coherent RAM, Grover search, or a quantum batch algorithm.

Reproducible artifacts:

- `step4_dp_fixed_A_multi_target_audit.py`
- `step4_dp_fixed_A_multi_target_audit.csv`
- `step4_dp_fixed_A_multi_target_audit.txt`

## 7. Result ledger

| Claim | Status |
|---|---|
| Encoded integer item weights depend on A, not y | **PROVEN** from the exact reduction |
| DP table t_p is independent of target Z | **PROVEN** from its definition |
| 2022 algorithm gives \(\widetilde O(2^{M/3})\) one-target quantum Subset Sum | **PUBLISHED THEOREM**, under coherent quantum random-access assumptions |
| A preselected table can be reused for polynomially many challenge-independent targets with polynomial overhead | **PROVEN by the per-target bound plus a union-bound argument**, subject to the stated independence condition |
| The DP table removes target-specific search | **FALSE** |
| This yields a better exponent than 2026's \(2^{2M/7}\) method | **FALSE** |
| This gives a polynomial-resource \(o(T)\) endpoint attack | **NO** |
| No new batched algorithm can do better | **UNPROVEN** |

## 8. Immediate next task within Step 4

The fixed-A multi-target Subset Sum preprocessing audit is now complete for the two main routes examined:

- 2026 QRAQM 7-SUM: some target-independent input/dictionary setup can be reused, but the checker/search remains same-order per target.
- 2022 DP Subset Sum: a full classical residue-count table can be reused, but quantum search remains exponential per target.

The next task remains the next Step 4 item in the roadmap: **reversible pebbling and history-storage trade-offs for the complete endpoint circuit**. In particular, compare full history storage, checkpointing, recursive pebbling, and any quantum-specific schedule, while accounting for depth, total gates, workspace and recomputation.

Do not move to Step 5 yet.

## References

1. Jonathan Allcock, Yassine Hamoudi, Antoine Joux, Felix Klingelhöfer and Miklos Santha, *Classical and Quantum Algorithms for Variants of Subset-Sum via Dynamic Programming* (2022), especially Theorem 3.5, Corollary 3.6, Algorithm 2 and Theorem 4.1. <https://yassine-hamoudi.github.io/files/publications/SubsetSum.pdf>
2. Nikolai Chukhin, Alexander S. Kulikov, Maksim Levitskii and Ivan Mihajlin, *Improved Quantum Algorithms for Subset Sum and k-SUM* (2026), arXiv:2608.07309, especially Section 2.3 and Sections 3.1–3.4. <https://arxiv.org/abs/2608.07309>
3. The exact product-group-to-integer-Subset-Sum reduction and its 72 exhaustive small-instance validations are documented in the preceding Step 4 report.
