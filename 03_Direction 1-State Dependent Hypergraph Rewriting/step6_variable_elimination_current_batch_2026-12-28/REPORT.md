# Direct Variable-Elimination Attack Audit (2026-12-28)

## Question

Does the structured low-rank first-stage MQ system admit a direct variable-elimination attack that is materially cheaper than a rank-matched random quadratic control?

## Attack

Build the graph whose vertices are Boolean variables and whose edge (i,j) exists when any equation contains x_i*x_j. If S is a vertex cover, fixing S removes every quadratic term among the remaining variables. The remaining system is affine-linear and can be solved by Gaussian elimination over F2.

Exact attack cost: approximately 2^tau * poly(d), where tau is the minimum vertex-cover size of the union quadratic-support graph. This is a direct variable-elimination attack, not an equation-ordering proxy.

## Control

For every structured instance, construct a random alternating-quadratic control with the same per-equation polar ranks. Linear terms are random and the constant is chosen so that the all-zero assignment is a planted root.

Toy dimensions only.

## Results

Ten independent instances per dimension for n=4..10, plus five additional instances for n=11,12.

| n | structured mean tau | control mean tau | gain | structured mean edges | control mean edges |
|---:|---:|---:|---:|---:|---:|
| 4 | 2.1 | 2.2 | 0.1 | 4.1 | 5.1 |
| 5 | 2.6 | 3.5 | 0.9 | 6.1 | 9.5 |
| 6 | 3.8 | 4.6 | 0.8 | 10.8 | 14.4 |
| 7 | 5.0 | 5.5 | 0.5 | 18.3 | 20.4 |
| 8 | 5.9 | 6.9 | 1.0 | 24.5 | 27.9 |
| 9 | 7.0 | 7.8 | 0.8 | 32.2 | 35.8 |
| 10 | 7.9 | 9.0 | 1.1 | 41.5 | 45.0 |
| 11 | 9.4 | 9.8 | 0.4 | 53.2 | 54.8 |
| 12 | 10.2 | 11.0 | 0.8 | 63.2 | 66.0 |

The structured system consistently has a somewhat smaller quadratic-support graph and therefore a somewhat smaller exact vertex-cover elimination exponent. At n=10 the mean exponent is about 7.9 rather than 9.0, a reduction of about 1.1 bits.

## Root-count sanity check

The exact vertex-cover solver was also used to count roots. Across these toy samples, the structured systems did not show a reproducible root-multiplicity explosion relative to planted random controls.

Earlier full-equation planted-root audit:
- n=4: structured mean 1.90 vs random 1.87
- n=5: 2.20 vs 1.83
- n=6: 1.70 vs 2.30
- n=7: 1.83 vs 1.73

So the current elimination signal is tied to quadratic-support geometry, not an obvious excess of preimages.

## Interpretation

What this establishes:
1. There is a real direct variable-elimination signal.
2. The signal survives an exact attack metric: minimum vertex cover gives an exact 2^tau-style elimination algorithm.
3. The advantage is modest at toy scale: roughly 0.4-1.1 bits in this range.
4. This is stronger evidence than the earlier equation-ordering experiment because it measures a concrete algebraic attack.

What this does NOT establish:
- No target-scale security estimate.
- No asymptotic result at d=320.
- No evidence that tau grows sublinearly.
- No polynomial-time inversion.
- No quantum speedup.
- No 128-bit security claim.

## Structural consequence

The relevant quantity is tau(G_Q), the minimum vertex-cover size of the union quadratic-interaction graph. The common-radical test asked whether the forms jointly leave many radical variables; that was nearly negative. Vertex cover asks whether a small set of variables hits every quadratic interaction. The current data says only that there is a small finite-size advantage.

## Next experiment

Do not stop at vertex cover. Measure treewidth/pathwidth-style elimination width and fill-in using exact minimum-degree and min-fill orderings at toy dimensions. Then use the resulting ordering for actual symbolic quadratic elimination. If induced width remains close to d, the current lead is likely a finite-size artifact. If it remains materially below the controls and scales favorably, it becomes a serious attack path.

## Status

Step 6 remains IN PROGRESS.
Candidate (n, ell, k, q) = (320, 2, 640, 4) remains UNFROZEN.
No security level is claimed.
