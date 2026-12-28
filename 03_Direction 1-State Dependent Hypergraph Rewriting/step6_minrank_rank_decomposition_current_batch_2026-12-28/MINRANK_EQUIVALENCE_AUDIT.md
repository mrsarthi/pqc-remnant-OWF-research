# 62. MinRank Equivalence / Rank-Decomposition Audit (2026-12-28)

## 62.1 The key distinction

The previous Section 61 established that generic ISD does not immediately produce a target-scale break. The natural next question is whether coefficient-space MinRank can bypass the low-weight-codeword search.

For this construction, there is an important obstruction:

[
P_s=V^T\operatorname{diag}(H^Ts)V,
qquad
H=A_0,quad C=\ker(H),quad V\text{ basis of }C.
]

Thus a coefficient vector (s) selects the codeword

[
c=H^Ts\in D=\operatorname{Row}(H)=C^\perp,
]

and the rank of (P_s) is determined by the support structure of that codeword.

For nonzero (c), support (S), weight (w), and

[
\gamma=\dim(D_S),qquad
\delta=\dim(D_S\cap D_S^\perp),
]

the exact identity already established in Section 52 is

[
\operatorname{rank}(P_s)=w-\gamma-\delta.
]

Therefore the coefficient-space MinRank problem is not an unrelated algebraic attack. It is a transformed low-weight / structurally special codeword problem.

## 62.2 Consequence at the target parameters

For the target random-code model [640,320] with weight-75 words:

[
E[A_{75}]\approx600.58.
]

The low-rank forms produced by these words therefore exist, but they occupy only a tiny fraction of the 320-dimensional coefficient space:

[
\frac{600.58}{2^{320}}\approx2^{-310.77}.
]

Consequently, a uniformly random coefficient-vector search is useless. The existence of many low-rank forms does not mean they are easy to find.

This is the critical correction to a tempting but wrong inference:

> “The pencil contains hundreds of low-rank forms, therefore MinRank should find one cheaply.”

No. The density of those forms in coefficient space is still about (2^{-311}) under the random-code model.

## 62.3 Toy coefficient-space audit

Fresh toy instances were generated with a low-weight basis and the complete coefficient space was enumerated.

For n=12,16,20, ten or fewer basis dimensions were used where exhaustive enumeration remained practical. The structured pencil repeatedly contained substantially more combinations of rank at most n/2 than a matched-rank random pencil.

Representative n=10-basis results:

| n | structured low-rank combinations | total nonzero combinations |
|---:|---:|---:|
| 12 | 137–162 | 1023 |
| 16 | 85–157 | 1023 |
| 20 | 88–133 | 1023 |

The exact values vary with the selected low-weight basis.

This confirms the earlier Section 58 result: the excess low-rank spectrum is a genuine correlation among the structured matrices, not merely a consequence of their marginal ranks.

However, this experiment has a crucial asymmetry: the basis was deliberately chosen from low-weight codewords. It therefore starts after the hard discovery step.

## 62.4 Random coefficient sampling is not a shortcut

Sampling random combinations from these low-weight bases does find low-rank forms at toy scale because the selected basis spans a subspace enriched in low-weight codewords.

That observation does not extrapolate to the target attack. At target scale, an attacker needs first to obtain a useful low-weight basis. Section 57 only demonstrated basis accumulation at toy scale.

Once the basis is known, discovering another low-rank combination is potentially cheap, but the cryptanalytic bottleneck may already have been paid.

## 62.5 Kernel of the coefficient-to-polar map

A separate sanity test examined whether different coefficient vectors can produce exactly the same polar form, which could create a hidden linear collapse.

For random full-rank H at n=10,12,16,20, the map

[
s\mapsto P_s
]

was overwhelmingly injective in the tested samples for n>=10. Small dimensions occasionally showed accidental kernels, but they disappeared rapidly with n.

Thus there is no evidence of a large target-scale linear kernel in coefficient space.

This matters because a large kernel could have reduced the effective coefficient dimension independently of the low-weight issue. The experiments do not support that hypothesis.

## 62.6 Full-equation inversion cross-check

The existing planted-root audit found no reproducible increase in the number of solutions of the complete structured first-stage system compared with rank-matched random alternating-quadratic controls:

- n=4: structured mean 1.90 vs control 1.87;
- n=5: 2.20 vs 1.83;
- n=6: 1.70 vs 2.30;
- n=7: 1.83 vs 1.73.

Therefore the MinRank structure has not yet translated into excess preimages or an obvious direct inversion advantage.

## 62.7 Attack conclusion

The MinRank lead is now more sharply characterized:

1. **Low-rank pencil structure is real.**
2. **Coefficient-space MinRank is algebraically tied to low-weight/structured codeword discovery.**
3. **Uniform coefficient search is exponentially sparse at target scale.**
4. **A recovered low-weight basis contains many correlated low-rank combinations, but this is a post-discovery phenomenon.**
5. **No large coefficient-space kernel was observed at relevant toy dimensions.**
6. **No excess full-system solution multiplicity was observed.**
7. **No end-to-end inversion shortcut has been demonstrated.**

Therefore a generic MinRank attack should not be treated as an independent escape hatch from ISD. The correct remaining question is whether the *special form* of the pencil permits a rank-decomposition algorithm that is asymptotically cheaper than low-weight codeword search.

## 62.8 Next experiment

The next serious test should therefore be a hybrid attack:

- recover only a small number of independent low-weight forms;
- put the pencil into the corresponding low-rank normal form;
- use the recovered radicals / images to constrain the Boolean variables;
- run degree-4/5 Macaulay or partial Gröbner elimination on the reduced system;
- compare against a rank-matched random control;
- measure actual variable reduction and algebraic degree growth.

If that hybrid route shows no persistent reduction, the low-rank weakness becomes increasingly likely to be a structural anomaly rather than an inversion mechanism.

**Step 6 remains IN PROGRESS. Candidate (320,2,640,4) remains UNFROZEN. No 128-bit claim is established.**
