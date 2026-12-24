# Quantum preprocessing applicability audit

This folder contains a structural literature audit and a reproducible exact toy experiment for the lattice map

`F_A(x) = -A G^{-1}(x) mod q`.

Files:

- `QUANTUM_PREPROCESSING_APPLICABILITY_AUDIT.md` — the research report and next attack specification.
- `quantum_preprocessing_structure_test.py` — standard-library Python script for the exhaustive Boolean dependency and ANF test.
- `quantum_preprocessing_structure_results.json` — raw results for the default 20-instance run (`n=4`, `q=4`, `k=8`, `T=1..5`).

Run:

```bash
python quantum_preprocessing_structure_test.py --out quantum_preprocessing_structure_results.json
```

This is a small-instance structural diagnostic. It is not a quantum simulator, cryptanalytic break, or lower-bound proof.
