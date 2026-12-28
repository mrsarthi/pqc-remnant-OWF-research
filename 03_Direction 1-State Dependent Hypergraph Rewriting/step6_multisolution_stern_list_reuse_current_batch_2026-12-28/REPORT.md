# Section 66 — Multi-Solution Stern / List-Reuse Audit (2026-12-28)

## Executive result

The next plausible attack improvement was to exploit the fact that a single Stern information-set round may reveal multiple low-weight codewords. If this happened often enough, independent low-rank basis recovery could be materially cheaper than a one-word-at-a-time model.

The target-scale random-code screen does not show such a large amortization effect.

For the Section 61 Stern point [640,320], W=75, ell=25, p=8:
- expected weight-75 row-space words: 600.5817195, log2 = 9.23021675;
- Stern pattern probability for a fixed weight-75 word: log2(P) = -53.35702809;
- expected weight-75 hits per valid information-set round: 2^-44.12681134 = 5.2060e-14;
- per-round work exponent from the Section 61 model: 25.13885028;
- multiplicity-adjusted Stern exponent: 78.49587838 - 9.23021675 = 69.26566162.

So, under this model, a target-scale Stern round is overwhelmingly a zero-hit event. List reuse cannot materially lower the leading exponent by returning many solutions from the same round.

## Rank-accumulation consequence

If recovered weight-75 words are modeled as independent random vectors in the 320-dimensional row space, the expected number of discoveries needed to obtain t independent vectors is the sum over j=0..t-1 of 1/(1-2^(j-320)). For small t, this is essentially t, giving the familiar +log2(t) cost.

| independent words | extra log2 cost | total classical Stern screen |
|---:|---:|---:|
| 1 | 0.0000 | 69.2657 |
| 2 | 1.0000 | 70.2657 |
| 4 | 2.0000 | 71.2657 |
| 8 | 3.0000 | 72.2657 |
| 16 | 4.0000 | 73.2657 |
| 32 | 5.0000 | 74.2657 |
| 64 | 6.0000 | 75.2657 |
| 128 | 7.0000 | 76.2657 |
| 256 | 8.0000 | 77.2657 |
| 320 | 8.4404 | 77.7061 |

These are attack-screen exponents, not security levels. Adding the Section 61 information-set invertibility correction adds about 1.7919 bits.

## Toy validation

The accompanying script runs actual Stern rounds on random full-rank [2n,n] codes and measures all matching weight-w codewords per valid information set, rather than stopping after the first.

Representative five-code means from an independent local run were:

| n | w | p | expected words | expected hits / valid round | observed mean hits |
|---:|---:|---:|---:|---:|---:|
| 12 | 6 | 2 | 32.860 | 3.625 | 3.617 |
| 16 | 6 | 2 | 13.827 | 1.436 | 1.260 |
| 20 | 8 | 3 | 73.342 | 2.609 | 2.590 |

Observed multiplicities track the random-code prediction closely. The script also records independent discoveries per valid round; as expected, this is lower than total hits because multiple recovered words can be linearly dependent.

## What this establishes

- [Certain] One Stern information-set round can reveal multiple low-weight codewords.
- [Certain] At toy scale, the observed multiplicity agrees with the random-code expectation E[A_w] * P_pattern.
- [Likely] At the target [640,320], W=75 point, the expected multiplicity per optimized round is so tiny (~2^-44.13) that multi-solution list reuse does not materially reduce the target-scale exponent under the random-code model.
- [Certain] This does not prove the actual structured L1 row space has the same multiplicity distribution.
- [Certain] No inversion algorithm or o(T) endpoint fast-forward has been demonstrated.

## Correction carried forward

The older Section 56 ~2^60.445 quantity was a simplified fixed-support probability/list-size proxy. It is not the current optimized Stern total-cost estimate. The current optimized screen is the Section 61 value 2^69.2657 before the constant information-set rejection correction.

The Section 60/61/65 attack chain therefore remains:

`low-weight recovery -> independent low-rank basis -> specialized MinRank/MQ reduction -> one-step inversion`.

The present experiment does not remove the first-stage exponential bottleneck and does not produce a new inversion shortcut.

## Next attack

The highest-value continuation is now to test whether different Stern parameter points can be combined into a multi-output campaign so that the same information-set preprocessing is reused across several (w,p,ell) searches, and to compare its amortized cost per independent low-rank word against the best single-parameter strategy.

Step 6 remains IN PROGRESS. Candidate (n,ell,k,q)=(320,2,640,4) remains UNFROZEN. No 128-bit security claim is established.

## Reproducibility

Script:

`03_Direction 1-State Dependent Hypergraph Rewriting/step6_multisolution_stern_list_reuse_current_batch_2026-12-28/multisolution_stern_list_reuse_audit.py`