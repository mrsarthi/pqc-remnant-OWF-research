# Reversible arithmetic / cascade audit

This package contains:

- `REVERSIBLE_ARITHMETIC_AND_2D_CASCADE_AUDIT.md` — findings, theorem mapping, resource tables and limitations.
- `reversible_lattice_arithmetic.py` — CNOT/Toffoli circuit builder and basis-state verifier for ripple/prefix modular adders and the full one-step `F_A` oracle.
- `quantum_arithmetic_results_ell8.json`, `quantum_arithmetic_results_ell16.json`, `quantum_arithmetic_results_ell32.json` — raw runs.
- `carry_cascade_mapping_test.py` — checks the exact 1D cascade structure of the ripple carry recurrence.
- `carry_cascade_mapping_results.json` — its raw verification summary.

These are exploratory reversible circuit experiments. They are not full quantum-state simulations, fault-tolerant compilations, quantum lower bounds or security proofs.

Run examples:

```bash
python reversible_lattice_arithmetic.py --out results.json --n 2 --ell 16 --instances 1 --f-exhaustive-width-limit 0 --f-random-samples 32 --max-adder-ell 32
python carry_cascade_mapping_test.py
```
