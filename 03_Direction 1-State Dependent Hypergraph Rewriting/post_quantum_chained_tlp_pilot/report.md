# Post-Quantum Chained TLP Pilot — Results

## Summary

A C-TLP-inspired wrapper was modelled using a toy repeated-SHA-256 delay function and AES-256-GCM. It is **not** a lattice cryptographic implementation.

## Run configuration

- 5 stages.
- 1,000 SHA-256 iterations per one-bit challenge.
- 256 independent one-bit challenges per stage key.
- AES-256-GCM authenticates each stage payload.

## Results

- All five future messages were recovered correctly through the protected chain.
- The modeled stage dependency depth was 5 × 1,000 = 5,000 iterations.
- Total hash work was 5 × 256 × 1,000 = 1,280,000 hash evaluations.
- If all stage challenge vectors are public, sufficiently many workers can evaluate stages in parallel: depth falls to 1,000 iterations.
- Reusing one challenge vector for all stages lets a single solved key decrypt every stage.
- Deterministic/predictable future challenge seeds allow precomputation and parallel evaluation.
- Modifying a ciphertext was rejected by AES-GCM authentication.

## Interpretation

The dependency structure works as intended in the toy model: a later challenge is inaccessible until the prior stage key is recovered. The controls also show exactly why fresh, unpredictable, hidden next-stage challenges are necessary.

This does not prove the post-quantum lattice composition secure. In particular, the experiment does not implement the lattice TLP, PaperCraft, SIS-Seq, circular small-secret LWE, reusable garbling, or a multi-instance security proof.

See `CANDIDATE_PROTOCOL.md` for the exact proposed construction and outstanding proof obligations.
