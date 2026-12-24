# Direction 1: CSP + Single-Survivor Remnant Coupling — Sandbox Pilot

## Executive result

**The target-binding idea works as a uniqueness filter in this toy model, but it does not create demonstrated inversion hardness.** In all four small exact-uniform instances, hundreds of satisfying CSP assignments were reduced to exactly one assignment when the public remnant output was fixed. However, an exact meet-in-the-middle (MITM) attack recovered every preimage of the remnant output, and intersecting those candidates with the hypergraph constraints returned the planted assignment quickly.

Verdict: **INTERESTING STRUCTURAL EFFECT; NO EVIDENCE OF HARDNESS AMPLIFICATION.** The particular toy remnant is weak under a direct MITM attack.

## Scope and caveat

This experiment was run independently in the sandbox while the separate CryptoMiniSat campaign continued on the user's Windows machine.

The historical remnant source files and exact frozen equations were not present in this sandbox. Therefore this is a **new, explicitly simplified prototype reconstructed from the high-level design notes**, not a reproduction of the user's earlier remnant code. It is useful for testing the target-binding hypothesis, but it cannot establish whether the exact historical construction benefits from coupling.

No CryptoMiniSat results from the Windows campaign were used in these measurements.

## 1. CSP instances

Four new exact-uniform regular locked-CSP instances were sampled using the recorded stub-shuffle/rejection procedure:

- Split variables into two equal planted classes.
- Each variable has degree L=5.
- Each factor contains 6 distinct variables from each class, for 12 variables total.
- Each factor requires exactly 6 selected variables.
- Public vertex labels are randomly permuted.
- The experiment retains the planted assignment separately as a hidden evaluation witness.

All four instances passed integrity checks: every factor had 12 distinct variables, every variable had degree 5, the planted assignment was balanced, and every factor had planted sum exactly 6.

## 2. Toy remnant model

The prototype intentionally uses **one initial particle and exactly one final survivor**.

State:

`(plane, x, y, u, decay)`

- `plane` is one of 3 planes.
- `(x,y)` are coordinates modulo 65521.
- `u` is a 24-bit fixed-point logistic state with `Q=2^24-1`.
- `decay` is an integer accumulator.
- Initial state: `(0, 7, 19, floor(0.237 Q), 0)`.

For generation `i`, input bit `z_i` controls the particle:

1. Apply the fixed-point logistic update
   
   `u_next = floor(4*u*(Q-u)/Q)`.

2. Generate three children, one for each public route `r in {0,1,2}`. The decay increment is

   `delta(r) = 1 + ((u_next mod 3 + plane + z_i + r) mod 3)`.

3. Apply the public threshold `delta <= 1`. Exactly one route survives; the other two are pruned. The surviving route is

   `r* = (-(u_next mod 3 + plane + z_i)) mod 3`.

4. Update the plane and coordinates using one of three determinant-1 affine maps modulo 65521. The decay accumulator increases by one.

The public output is the final state of the sole surviving particle.

This deliberately minimal model captures a route choice, plane changes, fixed-point logistic evolution, integer decay, branching and public pruning. It does **not** capture every feature of the historical multiplicity-preserving multi-particle remnant construction.

## 3. Experiments A–D

- **A — Hypergraph alone:** enumerate all parity-kernel assignments and retain every assignment satisfying all exact-6 constraints.
- **B — Remnant alone:** given the target remnant output and public initial state, run an exact MITM inversion attack over all n-bit strings.
- **C — Coupled, no fixed target:** a CSP-valid assignment is passed through the remnant map, but there is no required output. The remnant does not remove any CSP-valid assignment.
- **D — Coupled, fixed target:** require both the exact-6 constraints and equality with the target remnant output generated from the planted assignment. Count all exact CSP assignments satisfying both, then intersect the MITM remnant preimages with the CSP solution set.

The MITM attack splits the input sequence into two halves. It enumerates all prefixes forward from the public initial state and all suffixes backward from the public target state, then joins on the middle state. Every recovered candidate is re-evaluated through the forward map before it is accepted.

## 4. Results

| n | Instance seed | GF(2) nullity | Exact CSP solutions | Distinct remnant outputs over CSP solutions | CSP solutions matching target | Remnant-only MITM preimages | MITM candidates also satisfying CSP | MITM time |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 24 | 20261223024 | 14 | 176 | 176 | 1 | 1 | 1 | 0.057 s |
| 24 | 20261223025 | 14 | 148 | 148 | 1 | 1 | 1 | 0.065 s |
| 36 | 20261223036 | 21 | 352 | 352 | 1 | 3 | 1 | 6.793 s |
| 36 | 20261223037 | 21 | 348 | 348 | 1 | 5 | 1 | 6.112 s |

The GF(2) nullity exactly matched `7n/12` in all four cases.

For each instance, all four conditions held:

- There were many alternative valid CSP assignments.
- Every valid CSP assignment produced a distinct remnant output in this sample.
- Exactly one CSP-valid assignment matched the planted target output.
- The MITM attack recovered the planted assignment among the remnant preimages, and only one MITM candidate also satisfied the hypergraph.

The MITM work was 4,096 prefix candidates plus 4,096 suffix candidates at n=24, and 262,144 plus 262,144 at n=36.

## 5. Interpretation

### Positive observation

The fixed-target requirement is not decorative in this toy model. It changes the task from “find any CSP solution” to “find a CSP solution that produces this particular public remnant output.” It eliminated all alternative CSP solutions in the four tested samples.

### Negative observation

That uniqueness did **not** translate into demonstrated search hardness. The remnant transition was invertible for a fixed input bit, so MITM could enumerate its preimages in roughly `2^(n/2)` work. The hypergraph then served as a filter: among the small remnant-preimage lists found in these tests, only the planted assignment satisfied the CSP.

In this prototype, therefore, the attacker did not need to solve the CSP first. It inverted the target remnant map, then checked the recovered candidates against the public hypergraph.

There is also a representation limitation: for fixed n, `u` and `decay` are input-independent, leaving at most `3 * 65521^2` possible input-dependent outputs, approximately 33.58 bits. This is an obvious warning for any attempt to scale this particular state design. It is not, by itself, a proof about a different constrained-domain construction.

## 6. Verdict and next research implication

**This prototype does not demonstrate hardness amplification.** It demonstrates that target binding can remove alternative satisfying assignments, but a structural MITM attack still inverts the toy remnant layer and makes the hypergraph a final filter.

Do not integrate this prototype into the remnant construction or treat its results as evidence of a post-quantum one-way function.

The next meaningful experiment would need the exact frozen remnant equations, then a target-conditioned inversion attack against that exact system. In particular, we need to test whether its transition structure can be split and joined by MITM, whether its survivor output preserves enough state, and whether the hypergraph constraints can be incorporated into the attack rather than checked only afterward.

**Classification:**

- Target binding reduces CSP solution multiplicity in this toy model: **experimentally supported** (4 small instances).
- This toy remnant resists inversion: **disproven** by the exact MITM attack.
- Coupling the historical remnant with the locked CSP produces hardness: **unresolved / not tested**.
- Post-quantum security: **not established**.
