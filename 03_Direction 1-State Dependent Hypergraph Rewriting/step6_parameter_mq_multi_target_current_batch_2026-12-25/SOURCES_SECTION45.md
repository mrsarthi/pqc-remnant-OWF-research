# Sources — Sections 43–45

1. Jean-Charles Faugere, Kelsey Horan, Delaram Kahrobaei, Marc Kaplan, Elham Kashefi, Ludovic Perret, **Fast Quantum Algorithm for Solving Multivariate Quadratic Equations**, IACR ePrint 2017/1236 / arXiv:1712.07211. The 0.462n expected quantum-gate exponent is conditional on the paper's 0.17-strong semi-regularity condition; Theorem 7 also states a 0.47n deterministic exponent under a separate 0.13-strong condition. We inspected the definition and theorem screenshots rather than relying only on text extraction.
   - https://eprint.iacr.org/2017/1236
   - https://arxiv.org/abs/1712.07211
2. Peter Schwabe and Bas Westerbaan, **Solving binary MQ with Grover's algorithm**, IACR ePrint 2019/151. Reversible Grover circuits for Boolean MQ.
   - https://eprint.iacr.org/2019/151
3. A. May, A. Ostuzzi, and A. Ressler, **Just Guess: Improved (Quantum) Algorithm for the Underdetermined MQ Problem**, IACR ePrint 2025/1788 (updated 2026). The results concern underdetermined quadratic systems; they are not directly the full residual system here, which is square and includes higher-degree layers when ell>=3.
   - https://eprint.iacr.org/2025/1788
4. A. Ostuzzi, **Pseudo-Oil Subspaces and Geometry of Underdetermined MQ Problems**, IACR ePrint 2026/1122. Concerns special structure in multivariate-signature systems; no reduction from our residual system has been shown.
   - https://eprint.iacr.org/2026/1122
5. **Quantum Advantage via Solving Multivariate Polynomials**, SODA 2026 / arXiv:2411.14697. The result is for special random underdetermined polynomial families with additional distributional conditions; we have not established those conditions for our system.
   - https://arxiv.org/abs/2411.14697
6. **An Efficient Variant of F4 Algorithm for Solving MQ Problem**, IACR TCHES 2026(3), DOI 10.46586/tches.v2026.i3.1284-1309. A classical algebraic-solving improvement, not a new quantum exponent for this family.
   - https://doi.org/10.46586/tches.v2026.i3.1284-1309

The matroid-section theorem, exact bit-degree bound, one-step affine-space Grover inverter, and finite experiments are derived or implemented in the accompanying research files.
