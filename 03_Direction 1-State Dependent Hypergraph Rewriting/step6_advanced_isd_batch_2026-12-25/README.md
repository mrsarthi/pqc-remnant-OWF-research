# Step 6 current-batch deliverables

This folder contains only the newly completed advanced-ISD literature and rate-envelope audit for Step 6.

- `REPORT.md` — full research report, corrected assumptions, literature audit, interpretation and next tasks.
- `CONTEXT_UPDATE_SECTION39.md` — paste-ready addition for the user's local `CONTEXT.md`.
- `SOURCES.md` — bibliography and reading cautions.
- `rate_envelope_screen.py` — reproducible standard-library-only calculation script.
- `current_candidate_advanced_isd_envelope.csv` — candidate rows with the Kachigar–Tillich global exponent envelope.
- `nominal_128bit_global_envelope_lengths.csv` — bookkeeping threshold only; not a parameter recommendation.
- `li_2026_rate_specific_result.csv` — the Li–Wang–Pan 2026 rate-specific result, kept separate because it does not match our candidate rates.
- `SHA256SUMS.txt` — file integrity manifest.

No historical Step 4/5 files, previous Step 6 package, or prior-batch CSVs are included.

Run:

```bash
python rate_envelope_screen.py
```

The script regenerates the three CSV calculation outputs. It does not implement a rate-matched optimizer for the quantum ISD papers; that is the next research task.
