# Time-Remnant Original/Decoy Role Audit

This package tests whether the existing compact-population v2 dynamics can represent one protected original particle and one sacrificial remnant, using observational ancestry labels only.

## Important provenance note

The original project source file was not attached to this chat session. The simulator in `src/run_role_audit.py` was reconstructed from the full transition and pairing rules reproduced in the conversation. Its unlabelled output counts match the previously reported GPT/Gemini baseline counts exactly for all four tested configurations. This is a strong cross-check, but GPT should still run the same instrumentation against the authoritative source file in the project before treating this as a final implementation audit.

## Run

```bash
python src/run_role_audit.py --out data/results.json
```

The script uses only the Python standard library.
