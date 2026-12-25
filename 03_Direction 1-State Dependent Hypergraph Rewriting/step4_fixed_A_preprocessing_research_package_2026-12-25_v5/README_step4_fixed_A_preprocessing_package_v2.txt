Step 4 Fixed-A Preprocessing Research Package — v2
Date: 2026-12-25

MAIN REPORT
- step4_fixed_A_preprocessing_research_update_2026-12-25.md

SUPPORTING REPORTS
- step4_reversible_pebbling_and_fixed_A_preprocessing_2026-12-25.md
- step4_fixed_A_polynomial_cache_sampling_2026-12-25.md

EXACT PRODUCT-GROUP SUBSET-SUM REDUCTION
- step4_validate_group_to_integer_subset_sum.py
- step4_group_subset_sum_reduction_validation.csv
- step4_group_subset_sum_mitm.cpp
- step4_group_subset_sum_mitm_k24.csv and _time.txt
- step4_group_subset_sum_mitm_k28.csv and _time.txt
- step4_group_subset_sum_mitm_k32.csv and _time.txt
- step4_group_subset_sum_mitm_k36.csv and _time.txt
- step4_group_subset_sum_mitm_k40.csv and _time.txt
- step4_group_subset_sum_mitm_k44.csv and _time.txt

FIXED-A CACHE / SAMPLED-ORBIT EXPERIMENTS
- step4_cache_coverage_experiment.py
- step4_polynomial_cache_preprocessor_k16.py
- step4_fixed_A_cache_scaling.cpp
- step4_fixed_A_full_orbit_cache.cpp
- step4_fixed_A_full_orbit_cache_largek.cpp
- step4_fixed_A_compressed_orbit_cache.cpp
- step4_fixed_A_compressed_orbit_cache_ab.cpp
- step4_full_orbit_cache_*.csv
- step4_compressed_cache_*.csv
- step4_cache_scaling_*.csv
- step4_symmetric_cache_scaling_summary.csv
- step4_asymmetric_cache_tradeoff_raw_k32.csv
- step4_asymmetric_cache_tradeoff_summary_k32.csv
- step4_ab_*.csv

REVERSE-TREE / ORBIT-TARGET / FIXED-POINT AUDITS
- step4_reverse_tree_audit.cpp
- step4_reverse_tree_audit_*.csv
- step4_orbit_target_reverse_audit.cpp
- step4_orbit_target_reverse_n2_ell9.csv
- step4_orbit_target_reverse_n3_ell6.csv
- step4_orbit_target_reverse_summary.csv
- step4_fixedpoint_basin_audit.cpp
- step4_fixedpoint_basin_n2_ell9_100.csv
- step4_fixedpoint_basin_n3_ell6_100.csv
- step4_fixedpoint_basin_summary.csv
- step4_analyze_reverse_graph_results.py

INTERPRETATION / LIMITATIONS
- Candidate/control comparisons use matched random mappings conditioned on f(0)=0, because F_A(0)=0.
- Reverse graph experiments are exact on the tested finite domains (k=18), but are not asymptotic proofs.
- The exact product-group-to-integer Subset Sum reduction preserves witnesses.
- The 2026 quantum Subset Sum upper bound uses coherent read-write QRAQM and remains exponential after encoding our preimage problem.
- Some A-dependent input data and walk dictionaries are target-independent, but no amortized multi-target quantum-walk bound is established.
- Step 4 remains IN PROGRESS. No polynomial-resource o(T) endpoint attack and no matching lower bound have been established.
