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

Run:

```bash
python partial_sum_carry_lift_test.py
python partial_sum_lift_test.py
python conditional_add_recurrence_test.py
```

All experiments are small exact finite-domain checks. They are not quantum circuit synthesis, cryptanalysis breaks, or security proofs.
