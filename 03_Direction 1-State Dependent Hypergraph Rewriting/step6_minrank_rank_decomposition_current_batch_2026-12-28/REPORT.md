# Dedicated MinRank / Rank-Decomposition Audit (2026-12-28)

## Question

Does the recovered low-weight basis create a pencil whose low-rank coefficient combinations are substantially more abundant than in a random symmetric control with the same individual basis ranks?

This is deliberately narrower than MQ inversion. A positive result would establish exploitable pencil structure, not an inversion algorithm.

## Method

For toy dimensions n = 8, 12, 16, 20:

- Generate a random full-rank H in F_2^(n x 2n).
- Enumerate row-space directions and select 8 independent low-weight codewords.
- Build the quadratic polar matrices P_s = V^T diag(c) V.
- Construct a matched random symmetric control: each control matrix has exactly the same rank as the corresponding structured basis matrix.
- Enumerate all 2^8 - 1 nonzero coefficient combinations.
- Record the fraction with rank <= n/2.
- Record the joint radical dimension.

Ten independent samples were used at each dimension.

## Results

Mean fraction of nonzero combinations with rank <= n/2:

| n | Structured | Matched random | Ratio |
|---:|---:|---:|---:|
| 8 | 0.3490 | 0.2063 | 1.69x |
| 12 | 0.2890 | 0.1396 | 2.07x |
| 16 | 0.2529 | 0.1435 | 1.76x |
| 20 | 0.2427 | 0.1004 | 2.42x |

The structured pencil therefore retains a substantially heavier low-rank spectrum than a control whose individual basis ranks are already matched.

Joint radical dimensions were:

| n | Structured mean | Matched random mean |
|---:|---:|---:|
| 8 | 0.0 | 0.0 |
| 12 | 0.1 | 0.0 |
| 16 | 0.1 | 0.0 |
| 20 | 0.4 | 0.0 |

The joint radical is therefore usually trivial even when the pencil has many low-rank combinations.

## Interpretation

1. **Confirmed structural signal:** matching the individual ranks does not explain away the excess low-rank combinations. The structure is in the relations among the matrices, not merely in the marginal rank of each basis equation.

2. **The obvious common-radical attack remains weak:** the joint radical is essentially zero at these toy dimensions.

3. **This strengthens the MinRank attack lead:** an attacker who has recovered a low-rank basis has a non-generic pencil that contains many additional low-rank combinations.

4. **It is still not an inversion attack.** We have not shown how to use the low-rank combinations to recover the planted input, nor how to find a useful combination without already possessing the low-weight basis.

5. **No target-scale claim:** n=8..20 is a toy audit. The target first-stage dimension is n=320.

## Important methodological limitation

The matched control is useful but not a full random-MQ control. It matches the individual ranks but not the complete distribution of linear terms, quadratic coefficients, or any other correlations induced by the construction. The experiment therefore isolates one important confounder—marginal rank—but does not establish a complete cryptanalytic separation.

The enumeration is over only 8 basis coefficients, so it is a direct spectrum measurement, not a scalable MinRank algorithm.

## Security conclusion

**Status: EXPERIMENTALLY SUPPORTED structural weakness, but NO inversion break.**

The correct conclusion is stronger than “some equations are low rank” but weaker than “the candidate is broken”:

> The recovered low-rank basis produces a correlated pencil with a measurably heavier low-rank spectrum than rank-matched random symmetric controls. This justifies a dedicated MinRank/rank-decomposition attack, but no end-to-end inversion advantage has yet been demonstrated.

Next experiment:

- Use the full coefficient-space relations, including linear and constant terms.
- Test whether a low-rank combination gives a coordinate restriction, partial elimination, or a smaller MQ instance.
- Compare the work needed to discover useful combinations with and without the recovered low-weight basis.
- Only then translate any observed solver improvement into an inversion estimate.
