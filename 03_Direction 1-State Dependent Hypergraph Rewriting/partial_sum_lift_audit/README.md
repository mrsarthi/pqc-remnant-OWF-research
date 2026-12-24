# Partial-Sum / Carry-State Lift Audit

Files:

- `PARTIAL_SUM_CARRY_LIFT_AUDIT.md` — full mathematical report, experimental results, limitations and next step.
- `partial_sum_carry_lift_test.py` — exhaustive finite-domain test of lift identity, endpoint correctness, local conditional-add recurrence and closure.
- `partial_sum_carry_lift_results.json` — initial raw result data.
- `partial_sum_carry_lift_results_extended.json` — extended exhaustive campaign through k=12.
- `partial_sum_lift_test.py` — initial simpler partial-sum-only lift test.
- `partial_sum_lift_results.json` — raw results for the simpler lift.
- `conditional_add_recurrence_test.py` — separate conditional-add recurrence verifier.
- `conditional_add_results.json` — raw recurrence verification results.
- `local_tile_gate_test.py` — exhaustive 16-row one-tile CNOT/Toffoli truth-table verifier.
- `local_tile_gate_results.json` — raw one-tile truth-table rows.
- `propagate_generate_cascade_test.py` — verifies the exact propagate/generate carry-chain cascade, a clean conditional adder, and a clean generic two-variable word adder.
- `propagate_generate_cascade_results.json` — raw results (254,760 conditional-add cases and 167,380 generic-add cases; zero failures).
- `block_target_cascade_test.py` — verifies a clean four-qubit target-block cascade for addition, the alternative 2025 control-cascade representation.
- `block_target_cascade_results.json` — raw block-cascade results (32 target-block basis cases and 167,380 addition cases; zero failures).

Run:

```bash
python partial_sum_carry_lift_test.py
python partial_sum_lift_test.py
python conditional_add_recurrence_test.py
python propagate_generate_cascade_test.py
python block_target_cascade_test.py
```

All experiments are small exact finite-domain checks. The propagate/generate script verifies reversible CNOT/Toffoli basis-state networks for conditional and generic addition, plus the exact cascade wiring; it does not compile the 2026 theorem's parallelized circuit. These are not quantum hardware simulations, cryptanalysis breaks, or security proofs.
