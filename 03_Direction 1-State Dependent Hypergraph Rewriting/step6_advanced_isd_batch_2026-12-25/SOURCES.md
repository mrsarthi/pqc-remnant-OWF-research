# Sources for Step 6 advanced-ISD batch

1. **Kachigar, G. and Tillich, J.-P. (2017), “Quantum Information Set Decoding Algorithms.”** arXiv:1703.00263. The paper's comparison table gives the 0.05869 GV/full-distance quantum MMT + Grover + quantum-walk exponent as a maximum over code rates.  
   https://arxiv.org/abs/1703.00263

2. **Li, Y., Wang, L.-P. and Pan, X. (2026), “A novel improved information set decoding algorithm via nearest neighbor search.”** *Cybersecurity* 9, 85. Theorem 4 gives time exponent 0.057866 and memory exponent 0.026094 at R=0.454 and GV weight fraction 0.125869.  
   https://doi.org/10.1186/s42400-025-00469-z

3. **Carrier, K., Debris-Alazard, T., Meyer-Hilfiger, C. and Tillich, J.-P. (2022/2024 revision), “Statistical Decoding 2.0: Reducing Decoding to LPN.”** Appendix B gives corrected BM18 complexity and the full-distance exponents BM17 = 0.0953 at hardest R=0.46, BM18 = 0.0950 at hardest R=0.424.  
   https://opencryptology.org/2022/1000/versions/20240114T061334Z.pdf

4. **Esser, A. (2024), “Revisiting Nearest-Neighbor-Based Information Set Decoding.”** Confirms the original Both–May analysis was flawed and presents the corrected baseline.  
   https://opencryptology.org/2022/1328/versions/20240114T061334Z.pdf

5. **Yu, T. et al. (2026), “Progressive Sieving-Style Information-Set Decoding Algorithm.”** Gives concrete progressive sieving-ISD estimates for NIST code-based KEMs, while stating that worst-case full-distance asymptotic complexity is left open.  
   https://eprint.iacr.asia/2026/633.pdf

6. **Engelberts, D., Etinski, N. and Loyer, J. (2025), “Quantum sieving for code-based cryptanalysis and its limitations for ISD.”** Shows quantum-walk speedups for code sieving but finds the natural quantum sieving-ISD framework does not improve over the first quantum ISD algorithm.  
   https://doi.org/10.1007/s10623-024-01545-0

7. **Kim, H., Jang, K. and Seo, H. (2026), “Improved Quantum Circuits for Information Set Decoding with Application to Code-Based Cryptography.”** Reports quantum elimination/oracle resource reductions for Grover-ISD implementations on selected code-based KEM instances.  
   https://opencryptology.org/2026/1411/text

8. **May, A. and Sá Diogo, G. (2026), “Multi-Instance Security Degradation of Code-Based KEMs.”** Studies DOOM-style degradation from multiple syndromes under a shared public key.  
   https://eprint.iacr.org/2026/517

## Reading cautions

- An asymptotic algorithm exponent is an upper bound on the cost of that particular algorithm, not a lower bound against all algorithms.
- A maximum-over-rates exponent is not a rate-specific complexity curve.
- Concrete NIST-KEM error weights are not the same as full-distance / GV decoding.
- Classical code-sieving exponents are not quantum attack exponents.
- A generic independent-random-syndrome SD analysis is not automatically valid for the structured coset target A0·1.
