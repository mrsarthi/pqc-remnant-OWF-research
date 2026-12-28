# 64. Target-Scale Low-Weight-Basis Recovery Cost Audit (2026-12-28)

## 64.1 Question

The previous experiments showed that only a few recovered low-rank forms can create a small toy-scale joint-radical advantage. The critical question is whether recovering those forms requires substantially more work than recovering one low-weight codeword.

This section isolates that question under the random [640,320] code model already used in Sections 52, 56, and 61.

## 64.2 Low-weight population

For a random binary [640,320] code, the expected number of exact weight-75 codewords is

E[A_75] = C(640,75) / 2^320,

with log2 E[A_75] = 9.23021675 and E[A_75] = 600.5817.

Thus the random-code model predicts a large population of exact weight-75 words. Finding them remains the hard part.

## 64.3 One-word baseline

The Section 61 simplified Stern screen optimizes at ell=25, p=8:

- fixed-support classical: 2^78.4959
- multiplicity-adjusted any-word classical: 2^69.2657
- multiplicity-adjusted quantum screen: 2^38.7764

Information-set rejection contributes about 1.7919 classical bits and 0.8960 bits under the square-root quantum screen.

Working heuristic baselines are therefore approximately:

- 2^71.06 classical for one arbitrary weight-75 word;
- 2^39.67 quantum for one arbitrary weight-75 word.

These are not security levels or complete best-known ISD estimates.

## 64.4 Multiple independent words

Assume, only for this model, that discovered weight-75 words behave like random vectors in the 320-dimensional row space.

After r independent words, a random next word is independent with probability 1 - 2^(r-320). Therefore

E[T_t] = sum_{r=0}^{t-1} 1/(1 - 2^(r-320)).

The resulting heuristic costs are:

| independent words | expected discoveries | log2 multiplier | classical exponent | quantum screen exponent |
|---:|---:|---:|---:|---:|
| 1 | 1.0000 | 0.000 | 71.06 | 39.67 |
| 2 | 2.0000 | 1.000 | 72.06 | 40.67 |
| 4 | 4.0000 | 2.000 | 73.06 | 41.67 |
| 8 | 8.0000 | 3.000 | 74.06 | 42.67 |
| 16 | 16.0000 | 4.000 | 75.06 | 43.67 |
| 32 | 32.0000 | 5.000 | 76.06 | 44.67 |
| 64 | 64.0000 | 6.000 | 77.06 | 45.67 |
| 128 | 128.0000 | 7.000 | 78.06 | 46.67 |
| 256 | 256.0000 | 8.000 | 79.06 | 47.67 |
| 320 | 321.6067 | 8.329 | 79.39 | 48.00 |

The key point is that the first few independent words cost almost exactly one successful low-weight discovery each.

## 64.5 Can 600 words span the 320-dimensional space?

Under the same random-vector heuristic, 600 words overwhelmingly suffice to span the whole row space. A simple union-bound estimate for failure to span F_2^320 is below 2^-280.

This is only a random-code/vector model statement. It is not evidence that the actual structured row space has the same dependency distribution.

## 64.6 Consequence for L1

The previous hybrid experiment used four recovered low-rank forms. Under this heuristic, obtaining four independent weight-75 forms costs only about two additional bits beyond the one-word discovery baseline:

- about 2^73.1 classical;
- about 2^41.7 under the simplified quantum screen.

A full 320-dimensional low-weight basis would be about:

- 2^79.4 classical;
- 2^48.0 under the same simplified quantum screen.

These are not attack/security levels. They combine a simplified Stern screen, random-code multiplicity, and a random-vector independence model. They omit advanced ISD improvements, multi-solution list reuse, and concrete quantum multi-solution algorithms.

## 64.7 Interpretation

[Likely] Requiring several independent low-weight forms does not obviously rescue the attack under the random-code model. Four independent forms cost only about two extra bits beyond one successful discovery.

[Likely] This makes the hybrid low-rank/MQ route more important: if a scalable solver advantage from a few recovered forms is eventually demonstrated, the cost of obtaining those forms does not automatically kill the attack.

[Certain] There is still no target-scale inversion algorithm.

[Certain] No 128-bit security claim is established.

## 64.8 Next attack

The decisive experiment is now whether the four-form joint-radical/Macaulay signal persists as d grows, using non-cherry-picked low-weight bases and actual partial elimination.

Step 6 remains IN PROGRESS. Candidate (320,2,640,4) remains UNFROZEN.
