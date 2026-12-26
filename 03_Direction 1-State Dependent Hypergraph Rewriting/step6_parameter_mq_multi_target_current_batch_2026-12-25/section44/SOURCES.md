# Sources — Section 44

1. Jean-Charles Faugere, Kelsey Horan, Delaram Kahrobaei, Marc Kaplan, Elham Kashefi, Ludovic Perret, **Fast Quantum Algorithm for Solving Multivariate Quadratic Equations**, IACR ePrint 2017/1236. The paper proves an expected `O(2^(0.462n))` quantum-gate algorithm for square Boolean MQ under its `0.17`-strong semi-regularity condition; the condition must be checked before applying the exponent to this structured family.
   - https://eprint.iacr.org/2017/1236
   - arXiv: https://arxiv.org/abs/1712.07211
2. Peter Schwabe and Bas Westerbaan, **Solving binary MQ with Grover's algorithm**, IACR ePrint 2019/151. It provides reversible quantum circuits for Grover search on Boolean MQ systems and confirms the `2^(n/2)` generic search baseline.
   - https://eprint.iacr.org/2019/151
3. Briaud, Ghosal, Jain, Lou, Sahai, **Quantum Advantage via Solving Multivariate Quadratics**, arXiv:2411.14697. Their result concerns a specially designed underdetermined distribution (`m<n`), not our square residual system.
   - https://arxiv.org/abs/2411.14697
4. Sakata and Takagi, **An Efficient Variant of F4 Algorithm for Solving MQ Problem**, IACR TCHES 2026(3), DOI 10.46586/tches.v2026.i3.1284-1309. This is a classical algebraic-solving improvement, not a new quantum exponent.
   - https://doi.org/10.46586/tches.v2026.i3.1284-1309

The affine-subspace Grover reduction and multi-target counting in Section 44 are derived directly in this research note.
