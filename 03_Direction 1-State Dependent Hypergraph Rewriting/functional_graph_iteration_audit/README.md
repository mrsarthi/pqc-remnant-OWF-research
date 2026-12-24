# Functional-Graph, Correlation and 2-Adic Audit Package

This package contains the full-domain functional-graph comparison, exact collision-moment derivations, small-instance exhaustive checks, and adaptive-orbit filtration experiments for

\[
F_A(x)=-A G^{-1}(x)\pmod{2^\ell},\quad k=n\ell.
\]

## Main reports

- `FIXED_INPUT_POISSON_LIMIT_THEOREM.md` — standalone theorem and proof that a deterministic fixed input has a Poisson(1) alternate-preimage count for fixed ell>=2.

- `SCALE_COMPARISON_AND_CORRELATION_REPORT.md` — full graph comparison and pairwise/XOR correlation results.
- `HIGHER_ORDER_COLLISION_AND_2ADIC_AUDIT.md` — exact pair-collision moments, signed-kernel support threshold, fixed-input preimage moments, and 2-adic orbit filtration.

## Key exact-theorem scripts

- `collision_moment_theorems.py` — exact formulas for \(E[C_2]\), \(Var(C_2)\), and \(E[C_4]\).
- `verify_collision_moment_theorems_exhaustive.py` — exhaustively enumerates every matrix for `(n,ell)=(1,3)` and `(2,2)` to verify all three formulas.
- `fourth_collision_moment_exhaustive.py` — full `65,536`-matrix fourth-moment enumeration for `(n,ell)=(2,2)`.
- `two_adic_orbit_filtration.py` — exact column-HNF 2-adic conditional entropy along orbits.
- `verify_two_adic_filtration.py` — brute-force verification of the 2-adic support formula on 320 small transcript cases.
- `orbit_rank_completion_benchmark.py` — 1,000-trial comparison of orbit GF(2)-rank growth with iid binary vectors.
- `minimum_signed_kernel_support.py` — exact search for minimum-support signed kernel relations.
- `signed_relation_spectrum.py` — support- and sign-pattern-resolved kernel relation enumeration.
- `fixed_input_preimage_factorial_moments.py` — exact first three factorial moments via 8 coordinate patterns and Smith normal forms.
- `fixed_input_preimage_fourth_moment.py` — exact fourth factorial moment via the 16 coordinate patterns and Smith normal forms.
- `verify_fixed_input_preimage_moments_exhaustive.py` — exhaustive verification over every matrix for the `(1,3)` and `(2,2)` ensembles, including a direct fourth-moment check at `(2,2)`.
- `fixed_input_preimage_shells.py` — full map/fiber enumeration and sampled Hamming-distance shells for alternate preimages.
- `adaptive_orbit_first_fiber_moment.py` — exhaustive t=1 adaptive-orbit check for the exact expected alternate-preimage count.

## Earlier comparison and diagnostics

- `functional_graph_scale_compare.py` and `functional_graph_audit.py` — full-map graph computation.
- `collision_moment_audit.py` — collision-moment diagnostics.
- `adaptive_orbit_rank_audit.py` — first-dependence and parity relation checks.
- `ell1_linear_edge_case.py` — confirms the degenerate `ell=1` linear-map shortcut.

## Key data

- `collision_moment_theory_results.json` — exact collision moment predictions for selected parameter settings.
- `collision_moment_exhaustive_verification.json` — exhaustive small-setting checks.
- `fourth_collision_moment_exhaustive.json` — exact distribution for the 65,536-matrix `(2,2)` campaign.
- `two_adic_filtration_results/two_adic_filtration_results.json` — exact HNF orbit filtration samples.
- `orbit_rank_completion_results.json` — 1,000-trial rank-completion comparison.
- `scale_comparison_combined.json` — completed full functional-graph campaign (incomplete k=22 extension excluded).
- `minimum_signed_kernel_support_results.json` — support histograms from exact minimum-support searches.
- `signed_kernel_support_exhaustive_verification.json` — exact full-ensemble checks of support-wise mean/variance formulas.
- `fixed_input_preimage_factorial_moments.json` and `_large.json` — exact third factorial moments for selected parameters.
- `fixed_input_preimage_fourth_moment_k20.json`, `_k24.json`, `_k28.json`, `_k32.json` — exact fourth factorial-moment pattern sums.
- `verify_fixed_input_preimage_moments_exhaustive.json` — all-matrix checks of first three moments plus the direct fourth-moment value.
- `fixed_input_preimage_shells_results.json` — full map/fiber data and 10,000 sampled starting inputs per instance.
- `adaptive_orbit_first_fiber_moment_results.json` — exact checks over all matrices and all nonzero initial states for `(1,3)` and `(2,2)`.

## Evidence discipline

The collision formulas, support-wise moments, minimum-support threshold argument, and fixed-input Poisson(1) limit theorem (all fixed factorial orders) are exact derivations. The fourth factorial moment is an exact finite pattern sum using Smith normal forms; its small `(2,2)` instance is also exhaustively verified over all matrices. Full-map samples and sampled input fibers are experimental. For deterministic inputs independent of A and fixed ell>=2, full Poisson(1) convergence is proved by an arbitrary-fixed-order factorial-moment argument. For the first adaptive orbit step, an exact conditional mean formula is also proved and exhaustively checked for all matrices in the `(1,3)` and `(2,2)` ensembles. Higher adaptive moments remain unresolved. None of these results proves quantum sequentiality or provides an `o(T)` endpoint algorithm.
