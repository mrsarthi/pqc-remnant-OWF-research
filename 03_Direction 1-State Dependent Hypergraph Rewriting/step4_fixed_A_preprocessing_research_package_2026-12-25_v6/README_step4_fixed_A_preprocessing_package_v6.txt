STEP 4 FIXED-A QUANTUM PREPROCESSING RESEARCH PACKAGE v6
Date: 2026-12-25

This package preserves all files from package v5 and adds the global structured-representation audit.
It remains strictly within Roadmap Step 4. No quantum-sequentiality proof is claimed.

NEW MAIN REPORTS
- step4_global_structured_representation_audit_2026-12-25.md
  Standalone report on OBDD/ROABP rank, transition-operator spectrum, Walsh/displacement structure,
  block encodings, sparse row-oracle circularity, and QSVT applicability.
- step4_fixed_A_preprocessing_research_update_2026-12-25_v7.md
  Consolidated research log through Section 25.

NEW REPRODUCIBILITY FILES
- step4_global_representation_rank_audit.py
- step4_global_representation_rank_audit_extended.csv
- step4_global_representation_rank_audit_k20.csv
- step4_global_representation_rank_summary.csv
- step4_transition_operator_singular_audit.py
- step4_transition_operator_singular_audit.csv
- step4_walsh_and_displacement_rank_audit.py
- step4_walsh_and_displacement_rank_audit.csv
- step4_block_encoding_unitary_dilation_audit.py
- step4_block_encoding_unitary_dilation_checks.csv
- step4_global_structured_representation_summary.csv

IMPORTANT LIMITATIONS
- Exhaustive balanced-partition enumeration was completed only at k=12. k=16,18,20 results use sampled partitions.
- Rank results apply to restricted OBDD/ROABP models, not arbitrary ABPs, Boolean circuits, or quantum circuits.
- Transition matrix rank/singular-value identities are exact, but finite image-rank profiles are experimental.
- Walsh/displacement tests cover only the tested basis and selected bit-flip commutators.
- Direct projection block encoding has normalization sqrt(N); its basis-state success is 1/N per application.
- Sparse block encoding requires a row-preimage oracle, which is not currently available cheaply.
- QSVT transforms singular values; it does not directly implement powers of a general non-normal transition matrix.

CURRENT STATUS
Step 4 remains IN PROGRESS. No polynomial-resource o(T) endpoint attack has been found, and no general Omega(T) quantum lower bound has been proved.

NEXT STEP 4 TASK
Study operator-Schmidt/MPO bond dimensions for the vectorized transition operator and investigate whether fixed-A preimage preprocessing can amortize the sparse row oracle across multiple targets.

Reference URLs are included in the standalone report.
