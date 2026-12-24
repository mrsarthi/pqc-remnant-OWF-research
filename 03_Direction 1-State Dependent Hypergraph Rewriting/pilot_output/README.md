# Direction-1 coupling sandbox pilot

This folder contains a reproducible small-instance experiment of a **simplified one-survivor remnant toy model coupled to exact-uniform L=5, 6-in-12 locked CSP instances**.

Important: this is not the historical remnant implementation and is not a cryptographic construction. Read `REPORT.md` before interpreting the results.

## Files

- `run_single_survivor_coupling.py` — full sampler, GF(2) kernel enumeration, forward remnant map, MITM inverse attack, validation, and report data generation.
- `pilot_output/results.json` — machine-readable results.
- `pilot_output/summary.csv` — compact table.
- `pilot_output/public_instance_*.json` — public hypergraph constraints only.
- `pilot_output/public_challenge_*.json` — public target output and remnant parameters.
- `pilot_output/hidden_witness_*.json` — planted assignments, kept separate from public challenge data.

## Re-run

```bash
python run_single_survivor_coupling.py
```

The script writes output under `pilot_output/` and checkpoints results after each instance.

## Reproducibility and trust boundaries

The instance seeds are laboratory reproduction metadata. They are not part of the attack input. The public instance files intentionally omit the planted assignment and seed. The hidden witness files are for evaluator validation only.

The MITM attack uses the public target and public remnant parameters. It does not read the hidden witness. The witness is consulted only to verify that the recovered input is the planted one.
