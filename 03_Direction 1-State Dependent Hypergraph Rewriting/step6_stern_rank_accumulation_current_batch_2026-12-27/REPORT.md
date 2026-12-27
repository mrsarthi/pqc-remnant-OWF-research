# Section 57 — Repeated Stern Rank-Accumulation Audit (2026-12-27)

## Purpose

Section 56 established that multiplicity makes 'find any low-weight codeword' materially different from a fixed-support calculation. The next question is whether repeated Stern-style discovery actually produces an independent low-rank basis quickly, or whether most discoveries become linearly dependent.

This experiment measures:

- rounds to obtain rank 1, 2, 4, 8, and full rank;
- syndrome-pair tests accumulated at those milestones;
- dependent-discovery fraction;
- exact toy-code successive-minima profiles for comparison.

This is a toy-scale experiment only. It does not extrapolate the measured costs to [640,320].

## 57.1 Experimental method

For each random full-rank H in F_2^(n x 2n), the kernel has dimension n.

A Stern-style round samples a random information set I of size n, rejects when H_I is singular, splits the remaining n coordinates into two halves, enumerates p-subsets, matches syndrome pairs, solves the information-set coordinates, and records every nonzero weight-w kernel word found.

For the rank-accumulation campaign, several nearby weights were searched cyclically:

| n | searched (w,p) pairs |
|---:|---|
| 12 | (4,1), (5,2), (6,2) |
| 16 | (5,2), (6,2), (7,3) |
| 20 | (5,2), (6,2), (7,3), (8,3) |

Ten independent random codes were used at each dimension, with up to 100 cycles of the schedule. The schedule deliberately includes the low weights needed by the exact successive-minima profiles; this is an attack experiment, not an automatic parameter-selection algorithm.

The reported pair-test cost is the number of cross-list syndrome-pair combinations processed in invertible information-set rounds. Singular-round rejection is reported separately.

## 57.2 Rank accumulation results

Median / mean rounds to reach independent rank:

| n | rank 1 | rank 2 | rank 4 | rank 8 | full rank |
|---:|---:|---:|---:|---:|---:|
| 12 | 6.5 / 7.6 | 7.5 / 8.6 | 9.0 / 10.7 | 19.0 / 18.4 | 44.5 / 66.6 |
| 16 | 4.5 / 6.3 | 8.0 / 10.3 | 13.5 / 15.9 | 29.5 / 34.5 | 181.0 / 173.6 |
| 20 | 8.0 / 10.9 | 14.0 / 18.3 | 23.0 / 25.0 | 42.0 / 45.0 | 126.0 / 133.2 |

All 10/10 campaigns reached full rank within the 100-cycle budget.

The corresponding median / mean accumulated syndrome-pair tests were:

| n | rank 1 | rank 2 | rank 4 | rank 8 | full rank |
|---:|---:|---:|---:|---:|---:|
| 12 | 243 / 228 | 261 / 280 | 261 / 362 | 747 / 777 | 2,354 / 3,200 |
| 16 | 1,176 / 1,490 | 2,744 / 3,763 | 7,056 / 7,134 | 14,112 / 15,758 | 78,792 / 77,851 |
| 20 | 16,425 / 20,723 | 33,863 / 33,053 | 46,238 / 49,073 | 92,363 / 98,753 | 301,838 / 310,635 |

These pair counts are an internal combinatorial work proxy, not wall-clock or bit-operation complexity.

## 57.3 Dependent discoveries

At completion, the fraction of discovered weight-constrained codewords that were linearly dependent on the already accumulated basis was:

| n | mean dependent fraction | median |
|---:|---:|---:|
| 12 | 0.521 | 0.508 |
| 16 | 0.537 | 0.492 |
| 20 | 0.297 | 0.231 |

Thus multiplicity does not imply that every discovered low-weight word gives a new basis vector. A substantial fraction of hits are redundant.

However, redundancy did not prevent full-rank recovery in these toy campaigns when the search included the successive-minima weight range.

## 57.4 Exact successive-minima audit

For comparison, exhaustive enumeration of the entire 2^n-word kernel was performed for five fresh random codes at each dimension.

The rank-at-weight profiles were:

### n = 12

- sample 1: 2,4,5,5,5,5,5,5,5,5,5,6
- sample 2: 2,4,5,5,5,5,5,5,5,6,6,6
- sample 3: 3,4,4,4,5,5,5,5,5,5,5,5
- sample 4: 4,4,5,5,5,5,5,5,5,5,5,6
- sample 5: 3,4,4,4,5,5,5,5,5,6,6,6

### n = 16

- sample 1: 5,5,6,6,6,6,6,6,6,6,6,6,7,7,7,7
- sample 2: 5,6,6,6,6,6,6,6,6,6,6,6,6,6,7,7
- sample 3: 4,5,5,5,5,5,6,6,6,6,6,6,6,7,7,7
- sample 4: 5,5,5,5,5,6,6,6,6,6,6,6,6,6,7,7
- sample 5: 4,5,5,6,6,6,6,6,6,6,6,6,6,6,6,7

### n = 20

- sample 1: 6,6,6,6,7,7,7,7,7,7,7,7,7,7,7,7,8,8,8,8
- sample 2: 6,6,6,6,6,6,7,7,7,7,7,7,7,7,7,7,7,7,7,7
- sample 3: 5,6,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,8,8
- sample 4: 5,5,6,6,6,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7
- sample 5: 5,6,6,6,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,8

Each list gives the minimum weight at which rank 1,2,...,n is attained.

## 57.5 Interpretation

**Finding 1 — low-weight words can form a basis quickly at toy scale.**

Repeated Stern search did not stall at a tiny low-rank subspace. When the searched weight range covered the exact successive-minima range, all 10/10 toy campaigns reached full rank.

**Finding 2 — multiplicity creates both opportunity and redundancy.**

The attack often finds many low-weight words per successful round, but a substantial fraction are dependent. Therefore the correct quantity is not simply the number of low-weight words; it is the rank-growth rate of the discovered set.

**Finding 3 — the relevant attack cost is a basis-recovery cost.**

The earlier 2^60.445 multiplicity-adjusted figure only concerns a first low-weight-word screen. This experiment shows that an attacker may need a sequence of searches across weights, and that the cost to reach rank r is a distinct quantity.

**Finding 4 — the result is still far from a target-scale break.**

Nothing here establishes that a [640,320] instance can be attacked with a comparable exponent. The toy dimensions are tiny, the search schedules use experimental knowledge of the successive-minima range, and the measured cost counts only syndrome-pair tests.

## 57.6 Security consequence

The low-rank structural weakness is now stronger than merely 'low-rank words exist': at toy scale, repeated actual codeword search can recover enough independent low-weight words to span the entire row-space code.

That is a meaningful attack lead, but it is **not yet an inversion attack**.

The remaining critical bridge is:

low-weight basis recovery -> useful specialized MQ/MinRank reduction -> one-step inversion.

Until the middle arrow is demonstrated at meaningful dimensions, the candidate cannot be declared broken. Conversely, this result makes a claim that the low-rank structure is harmless increasingly difficult to defend without a solver-level test.

**No 128-bit end-to-end claim is established.**

## 57.7 Next action

The next experiment should use the recovered low-rank bases directly against the quadratic system:

1. reconstruct the first-layer quadratic pencil from the recovered basis;
2. compare the resulting specialized MinRank instance against the original structural pencil;
3. test Gröbner/XL, SAT/XOR, and rank-decomposition solvers with and without the recovered basis;
4. measure whether basis recovery materially lowers solving cost;
5. only if a solver advantage appears, propagate it into the one-step inversion and endpoint analysis.

**Step 6 remains IN PROGRESS. The candidate (n,ell,k,q)=(320,2,640,4) remains unfrozen.**
