# Post-Quantum Chained TLP — Research Pilot

This package contains:

- `CANDIDATE_PROTOCOL.md` — proposed lattice-based chained time-lock protocol and security questions.
- `post_quantum_chained_tlp_pilot.py` — small dependency-structure simulation.
- `results.json` — output from a 5-stage, 1,000-iteration, 256-bit-key toy run.

## Run

Requires Python 3.10+ and `cryptography`:

```bash
python -m pip install cryptography
python post_quantum_chained_tlp_pilot.py --stages 5 --iterations 1000 --out results.json
```

## Critical limitation

The simulation uses repeated SHA-256 as a stand-in for a sequential function. It does **not** implement PaperCraft, the Agrawal–Malavolta–Zhang lattice TLP, SIS-Seq, circular small-secret LWE, reusable garbling, or a quantum-secure construction. The results validate only the chain's dependency logic and the listed shortcut controls.
