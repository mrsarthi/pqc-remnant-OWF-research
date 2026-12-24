# Trillion-remnant scaling audit

This package scales the previous ideal concealment model to one genuine trajectory plus up to one trillion decoy trajectories.

## Run

```bash
python src/run_scale_audit.py
```

The script writes `data/results.json` and `reports/report.md`.

## Model

- `D` decoys plus one genuine route, giving `N = D + 1` apparent routes.
- `q` pursuers.
- Under perfect concealment, every route is assumed equally plausible to the attacker.
- The main calculation assigns `q` distinct routes uniformly without replacement.
- A second calculation lets pursuers choose independently with replacement.
- A small Monte Carlo run checks the formula at a feasible toy size. The trillion-route values are calculated analytically; no trillion objects are created.

## Scope and limitations

This is a probability calculation, not a simulation of the particle dynamics. It assumes perfect signal concealment and random route choice. It does not show that the current remnant rules can produce a trillion distinct, independently useful, indistinguishable trajectories. It also does not model an attacker that can inspect every candidate computationally or exploit structure in the generation process.
