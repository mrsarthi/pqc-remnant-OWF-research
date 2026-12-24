# Time-Remnant Option A Audit

This package tests the binary-history version of the time-remnant idea.

## Contents

- `src/run_option_a_audit.py` — complete reproducible experiment source (Python standard library only).
- `data/results.json` — structured raw results.
- `data/run_stdout.txt` — console output from the completed run.
- `reports/report.md` — interpretation and verdict.
- `MANIFEST.md` — file inventory.

## Run

From this folder:

```bash
python src/run_option_a_audit.py
```

The script writes updated results to `data/results.json`.

## Scope and limitations

This is an isolated Option A experiment. It does not modify or execute the original two-particle population model. It tests idealized signal-indistinguishability controls and several binary-history transformations. It is not a cryptographic implementation, signature scheme, or security proof.
