Step 4 Research Package v7 — Directional Rank / Coding Theory Branch
Date: 2026-12-25

This package extends the v6 Step 4 archive with the mod-4 preimage MQ directional-rank investigation.

New principal files:
- step4_mod4_directional_rank_research_2026-12-25.md
- step4_context_update_section31.md
- step4_fixed_A_preprocessing_research_update_2026-12-25_v13.md

New raw data / code:
- step4_mod4_directional_rank_audit_compiled.csv
- step4_mod4_directional_rank_summary_compiled.csv
- step4_mod4_directional_code_distance_profile.csv
- step4_mod4_codeword_rank_spectrum_rows.csv
- step4_mod4_codeword_rank_spectrum_histogram.csv
- step4_mod4_codeword_rank_spectrum_summary.csv
- step4_mod4_directional_branch_elimination_audit.csv
- step4_mod4_lowrank_basis_audit.csv
- step4_mod4_lowrank_basis_radical_audit.csv
- step4_mod4_lowrank_basis_radical_summary.csv
- related Python/C++ source files

Important interpretation:
- The exact theorem is the directional-rank / matroid-cut identity.
- The equality of minimum directional rank with min(d0-1,d1) was observed in all sampled instances, but is NOT proven in general.
- Branch elimination was validated for correctness; the validator enumerates all lines and does NOT demonstrate a faster solver.
- This branch concerns preimage inversion, not forward fast-forwarding of F_A^T.
- No o(T) forward endpoint algorithm or quantum sequentiality lower bound has been established.
