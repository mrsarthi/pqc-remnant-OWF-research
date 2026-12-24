# Time-remnant six-route diversion diagnostic

This package tests the user's proposed architecture as a small route-selection model:

- One original speedster initially follows a false trail B.
- The original creates five remnants sequentially: Original -> R1 -> R2 -> R3 -> R4 -> R5. Each creator remains active.
- Once five remnants exist, the original takes route A to destination (2, 3, 4).
- R1 continues along B; R2, R3, R4 and R5 branch onto C, D, E and F.
- Five pursuers attempt to choose tracks.

This is a **toy diversion diagnostic**, not a simulation of the previously explored logistic/Möbius particle dynamics and not a cryptographic security experiment. The 3D coordinates are illustrative. The key variable is what information the pursuers can observe and what policy they use.

## Run

```bash
python src/run_diversion_test.py
```

The script uses only the Python standard library and a fixed seed. It writes `data/results.json` and `data/example_routes.json`.
