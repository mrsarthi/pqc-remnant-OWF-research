# Step 5 Research Package — 2026-12-25

## Final status

**Step 5 is DONE as a conditional security foundation.**

This package formalizes endpoint sequentiality for

    F_A(x) = -A G^{-1}(x) mod q

and establishes a conditional reduction from a uniform all-T endpoint breaker to an exact-binary staircase witness solver.

### Model B

Fresh (A,x) security can be based on exact SIS-Seq for the stated uniform attack class.

### Model A

Fixed public A with preprocessing requires the stronger **OE-SIS-Seq-Exact** (offline-preprocessing exact SIS-Sequentiality) assumption.

### Crucial non-claims

- This is not a proof of sequentiality.
- OE-SIS-Seq-Exact is not reduced to ordinary LWE/SIS.
- Quantum hardness of the fine-grained assumption remains unproven.

## Files

- step5_report.md
- step5_formal_assumptions.md
- step5_reduction_audit.md
- step5_endpoint_to_offline_sisseq_reduction.md
- step5_final_status.md
- step5_context_update_section34.md
- step5_context_update_section35.md
- step5_context_update_section36.md
- step5_sources.md
- step4_base_v8.zip (previous cumulative Step-4 package)
