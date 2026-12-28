# Full-Equation Planted-Root Audit (2026-12-28)

## Question

Does the structured first-stage system have unusually many solutions once the individual polar ranks are matched to a random alternating-quadratic control?

This tests a concrete inversion-relevant consequence of the low-rank structure: if low-rank equations created unusually weak constraints, the structured system might exhibit elevated planted-root multiplicity.

## Method

For ell=2 and n in {4,5,6,7}:

- Generate a random full-rank A0 and a random mod-4 lift.
- Construct the actual first-stage Boolean equations used by the project.
- Extract each equation's polar matrix.
- Record the exact rank of each polar matrix.
- Exhaustively count all roots of the complete structured system.
- Build a random alternating-quadratic system with exactly the same per-equation polar ranks.
- Randomize its linear terms and choose constants so that z=0 is a planted root.
- Exhaustively count its roots.

Thirty independent instances were used at each n.

## Results

| n | Structured mean | Structured median | Rank-matched random mean | Random median |
|---:|---:|---:|---:|---:|
| 4 | 1.90 | 2 | 1.87 | 2 |
| 5 | 2.20 | 2 | 1.83 | 2 |
| 6 | 1.70 | 1.5 | 2.30 | 2 |
| 7 | 1.83 | 2 | 1.73 | 2 |

There is no monotone or reproducible increase in solution multiplicity for the structured system.

The n=6 structured mean is actually below the matched-random control.

## Interpretation

**Negative result for this specific shortcut.**

The low-rank structure does not, by itself, appear to produce a larger solution set in these toy instances once the individual polar ranks are controlled.

This is important because it weakens the hypothesis that the low-rank pencil automatically makes the first-stage inversion easier through excess preimages.

It does **not** prove that a dedicated MinRank attack cannot exploit the construction. The attack could use correlations among quadratic matrices, linear-term relations, or a non-enumerative decomposition procedure without increasing solution multiplicity.

## Security consequence

Current evidence now separates two effects:

1. **Structural pencil weakness:** supported. The structured pencil has a heavier low-rank combination spectrum than rank-matched random symmetric controls.
2. **Immediate inversion weakness from low-rank constraints:** not demonstrated. Full-system root counts do not show a reproducible advantage.

Therefore Step 6 remains IN PROGRESS and no security-level reduction is justified from this experiment alone.

Next: explicitly attack the coefficient-space decomposition problem and test whether a recovered low-rank combination permits partial variable elimination, rather than using root multiplicity as the proxy.
