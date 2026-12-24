# Time-remnant signal-concealment audit

This is a small, reproducible experiment isolating the signal layer of the proposed six-route diversion model:

- One protected original trajectory.
- Five decoy remnant trajectories.
- Six candidate routes visible to the attacker.
- No changes to the old particle transition rules, because this experiment does not simulate particle dynamics.

## Run

```bash
python src/run_concealment_audit.py
```

The script uses only the Python standard library. It writes raw results to `data/results.json` and a report to `reports/report.md`.

## Important scope limitation

The six-signal cover condition assumes the genuine route also has one apparently ordinary signal, supplied by an extra cover/relay/background signal. This is an observable-layer assumption, not a demonstrated mechanism produced by five remnants.

The experiment tests whether signal count and timing differences reveal the genuine route. It does not test cryptographic one-wayness, key recovery, or post-quantum security.
