# Singleton-survivor diagnostic

This package instruments the unchanged compact-population v2 model. It does
not alter transitions, pairing, branching, pruning, decay, or parameters in
the requested baseline configurations. It also runs a separate sensitivity
sweep over `D_MAX` and `T` using the same frozen rules.

Run:

```text
python src/run_diagnostic.py
```
