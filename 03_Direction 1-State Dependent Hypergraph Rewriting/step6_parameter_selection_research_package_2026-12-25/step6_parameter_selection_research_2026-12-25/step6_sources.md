# Step 6 sources and how they were used

1. Lai–Malavolta, *Lattice-Based Timed Cryptography*, ePrint 2024/540. https://eprint.iacr.org/2024/540
   - Used for exact-binary sequentiality lineage and distinction from relaxed norm-bounded sequentiality.
2. Peikert–Tang, *Cryptanalysis of Lattice-Based Sequentiality Assumptions and Proofs of Sequential Work*, ePrint 2023/1880. https://eprint.iacr.org/2023/1880
   - Used for the warning that relaxed norm-bounded assumptions are broken; this is not a break of exact binary.
3. Yang Li, *From Subset-Sum to Decoding: Improved Classical and Quantum Algorithms via Ternary Representation Technique*, Information 16(10), 887 (2025). https://doi.org/10.3390/info16100887
   - Reports full-distance quantum ISD exponent about 0.058326 per code length bit. Used only as an asymptotic screening exponent for the binary kernel codeword problem, not as a proven bound or an endpoint attack.
4. Yu et al., *Progressive Sieving-Style Information-Set Decoding Algorithm*, ePrint 2026/633. https://eprint.iacr.org/2026/633
   - Newer 2026 classical concrete ISD improvement; flagged for further applicability audit. No quantum upgrade is assumed here.
5. Random binary linear code/GV overview, Error Correction Zoo. https://errorcorrectionzoo.org/c/random
   - Background for typical random-code GV distance. The actual delta values in this package are reproduced by solving H2(delta)=1/ell.
6. RFC 8032. https://www.rfc-editor.org/rfc/rfc8032
   - Ed25519 32-byte seed, 32-byte public key, 64-byte signature reference.
7. NIST FIPS 204. https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.204.pdf
   - ML-DSA reference sizes and key representation details.
8. RFC 9958. https://www.rfc-editor.org/rfc/rfc9958
   - Current comparison of PQ signature size trade-offs, including SLH-DSA.

All numerical parameter tables are generated locally by `step6_parameter_screen.py`; no unexplained source table is copied verbatim.

9. Osadnik et al., *Papercraft: Lattice-based Verifiable Delay Function Implemented*, ePrint 2025/879. https://opencryptology.org/2025/879/text
   - Used as an implementation/proof-size benchmark and to show that its cyclotomic-ring/prime-q parameter choices cannot be copied directly into our scalar q=2^ell map.
