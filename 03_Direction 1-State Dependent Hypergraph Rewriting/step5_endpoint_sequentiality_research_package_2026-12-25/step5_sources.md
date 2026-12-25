# Step 5 Sources

1. Lai, R. W. F., Malavolta, G., *Lattice-Based Timed Cryptography*, CRYPTO 2023 / IACR ePrint 2024/540.
   https://eprint.iacr.org/2024/540
   Key points: exact function f_A(x)=-A G^{-1}(x) mod q; exact-binary sequential-function conjecture; explicit statement that the sequentiality is heuristic and not reduced to standard assumptions; discussion of exact-versus-relaxed variants and the quantum-proof gap.

2. Peikert, C., Tang, Y., *Cryptanalysis of Lattice-Based Sequentiality Assumptions and Proofs of Sequential Work*, ePrint 2023/1880, June 2024.
   https://eprint.iacr.org/2023/1880
   Key point: completely breaks the relaxed bounded-norm sequentiality assumption; this is the major warning that exact binary must not be relaxed.

3. Kuriyama, S., Lai, R. W. F., Osadnik, M., Tucci, L., *SALSAA – Sumcheck-Aided Lattice-based Succinct Arguments and Applications*, ePrint 2025/2124.
   https://eprint.iacr.org/2025/2124
   Key points: same staircase/binary relation; depth-preserving knowledge extraction; conditional reduction from insufficient-depth VDF prover to SIS-Seq.

4. Osadnik, M., Kaviani, D., Cini, V., Lai, R. W. F., Malavolta, G., *Papercraft: Lattice-Based Verifiable Delay Function Implemented*, IEEE S&P 2025 / ePrint 2025/879.
   https://eprint.iacr.org/2025/879
   Key point: practical lattice VDF line; described as plausibly post-quantum, reinforcing that practical PQ sequentiality remains a conjectural foundation.
