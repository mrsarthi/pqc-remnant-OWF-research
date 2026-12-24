# Stage 9I.1 handoff for the project LLM

This package contains an independent clean-room attack audit of the documented Stage 9I v2 model. It is not a run of the user's Windows implementation.

## Most important finding
The reproduced model evolves each initial particle independently. The final two-particle output is the multiset union of the two per-particle descendant outputs; additive compact statistics are sums of per-particle statistics. This enables an exact meet-in-the-middle any-preimage attack: precompute each one-particle input's output, then find a complementary second output.

The attack reduces a two-particle domain of M^2 ordered inputs to O(M) candidate-complement checks after a one-particle table is built. This is a square-root reduction, not a polynomial-time attack in the one-particle bit length when M is exponential. Therefore it is a structural weakness and an important security-cost floor, but does not alone establish asymptotic breakage.

## Mandatory verification in the project
1. Inspect the actual Stage 9I source and confirm whether there are true cross-particle interactions.
2. Verify whether a particle's future depends only on its own current state and public graph rules.
3. If independent, implement this meet-in-the-middle attack against the exact project serializer and all output modes.
4. If not independent, identify the coupling and derive a different attack model.
5. Re-run candidate verification using the project's canonical state encoding.
6. Do not call the system secure because the attack fails at larger sizes; compare all complexity to the formal input bit length.

## Files
- `stage9i1_attack_audit.py`: self-contained Python 3.10+ reproduction and attack.
- `stage9i1_attack_results.json`: machine-readable results.
- `stage9i1_attack_summary.csv`: attack comparison table.
- `stage9i1_attack_report.md`: human-readable analysis.
- `STAGE9I1_HANDOFF.md`: this context note.

No encryption, keys, random secret seeds, cryptographic hash, or quantum-resistance claim is introduced.
