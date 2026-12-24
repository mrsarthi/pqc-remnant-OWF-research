## Stage 9I.1 — Independent attack audit (external sandbox)

Status: **independent prototype audit completed; project-source verification pending**.

- Reconstructed the documented Stage 9I v2 model in a clean-room script.
- Verified exact decomposition of the two-particle output into the multiset union of independent one-particle descendant outputs.
- Implemented meet-in-the-middle any-preimage recovery for full final-population output and additive compact outputs.
- Larger test: N=12, T=6, p=8, r=4, logistic threshold 1/2, decay limit 16; one-particle domain M=6,168; ordered two-particle domain M^2=38,044,224.
- For 32 sampled targets per graph and each tested output type, the attack produced a verified any-preimage in 32/32 cases.
- Exhaustive small test: N=4, p=3, T=4; all 5,184 ordered two-particle inputs were enumerated. Every distinct full, all-statistics and survivor-count output was attacked successfully, and MITM preimage counts matched exhaustive counts exactly.
- Structural attack: precompute each one-particle output; for a target pair output, scan possible first components and look up a complementary second component. Query work is O(M) after single-particle precomputation, compared with M^2 ordered pairs.
- Complexity caveat: O(M) is still exponential in log2(M) when M is exponentially large. This is a meet-in-the-middle/square-root reduction, not a polynomial-time attack in the input bit length.
- Critical applicability condition: particles must evolve independently. The documented prototype has no cross-particle interaction that changes future evolution. The actual project implementation must be inspected to verify this condition. If genuine pairwise interactions exist, this factorization may not apply.
- No cryptographic hardness or quantum-resistance conclusion is established.

Artifacts: see `stage9i1_attack_audit.py`, `stage9i1_attack_results.json`, `stage9i1_attack_summary.csv`, and `stage9i1_attack_report.md`.
