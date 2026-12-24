# Time Remnant Experiment 3 — Realistic Key Binding

This experiment separates two questions:

- **Known candidate histories:** if the attacker already has candidate histories, can the registered public key select the genuine candidate?
- **Hidden history:** if the attacker only has a public signal and the registered public key, how much history search must happen before candidate checking can be performed?

Ed25519 is used as a realistic *classical* public-key derivation control. It is not being proposed as the new primitive and is not post-quantum secure.

## Run

Python 3.10+ and `cryptography` are required.

```bash
python -m pip install cryptography
python src/run_experiment3.py
```

Results are written to `data/results.json`.

## Important scope limitation

This is not yet connected to the original time-remnant transition rules. The hidden-history signal is an explicit prefix-leakage control. The experiment tells us what the public-key check does once candidate histories are available, and how direct signal leakage shrinks the search space. It does not establish that the original remnant mechanism hides histories or provides one-wayness.
