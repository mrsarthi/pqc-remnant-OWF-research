Step 4 Fixed-A Preprocessing Research Package — v3
Date: 2026-12-25

This package contains the full v2 experimental archive plus the latest multi-target
quantum Subset Sum preprocessing audits. It is a research record, not a security proof.

MAIN REPORT
- step4_fixed_A_preprocessing_research_update_2026-12-25_v4.md
  Consolidated report, including the full earlier Step 4 work and new sections 21–22.

NEW MULTI-TARGET QRAQM AUDIT (2026 PAPER)
- step4_qss_multi_target_amortization_2026-12-25.md
- step4_qss_multi_target_audit.py
- step4_qss_multi_target_costs.csv
- step4_qss_target_shift_verification.txt

NEW MULTI-TARGET DP AUDIT (2022 PAPER)
- step4_dp_fixed_A_multi_target_amortization_2026-12-25.md
- step4_dp_fixed_A_multi_target_audit.py
- step4_dp_fixed_A_multi_target_audit.csv
- step4_dp_fixed_A_multi_target_audit.txt

PRIOR ARCHIVE
- All v2 reports, scripts, raw CSVs, C++ audit programs, and README artifacts are retained.
- See the earlier README_step4_fixed_A_preprocessing_package_v2.txt for the prior archive map.

INTERPRETATION
- The 2026 QRAQM 7-SUM algorithm permits some A-only/target-independent setup reuse,
  but its target-specific checking remains the same asymptotic order per target.
- The 2022 DP Subset Sum algorithm has an explicitly target-independent residue table,
  reusable across polynomially many challenge-independent targets with polynomial overhead.
  It still requires exponential target-specific quantum search.
- Neither audited method provides a polynomial-resource o(T) endpoint fast-forwarding attack.
- No general lower bound excluding other batched quantum algorithms has been proved.
- Step 4 remains IN PROGRESS. The next planned subtask is reversible pebbling and
  history-storage trade-offs for the complete endpoint circuit.
