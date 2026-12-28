# L1×L2 Hybrid State-Dependent Algebraic Audit — 2026-12-28

## Status

**EXPERIMENTAL-TESTED-REPRODUCIBLE / HYBRID FALSIFICATION RESULT**

This experiment asks whether L2-style state evolution can repair L1's structural weakness by changing the algebraic instance over time, without merely moving the attack surface into an easy finite-state/history problem.

The result is a split decision:

1. **State transformations that only relabel/rebasis L1 do not repair L1.**
2. **State-dependent additive changes can destroy persistence of the exact L1 rank spectrum in small experiments, but they do not establish hardness and are indistinguishable at this stage from introducing a sequence of fresh public algebraic instances.**
3. **The L2 history mechanism remains an independent attack surface; if the state trajectory is recoverable by finite-state/MITM methods, the attacker obtains the corresponding L1 instances.**

Therefore the tested hybrid does **not** currently rescue L1 or reopen L2 as an independent hardness foundation.

---

## 1. Research question

The proposed hybrid was:

[
S_{t+1}=R(S_t,r_t),
]

with the L2 state controlling the algebraic instance used at step (t),

[
A_t=Phi(A_0,S_t),
]

and the L1 transformation applied using (A_t).

The key question was:

[
oxed{
	ext{Can L2 state evolution destroy L1's low-rank/code structure without becoming an easier attack surface?}
}
]

This is deliberately stronger than asking whether two individually weak systems can be concatenated.

---

## 2. L1 structural feature being attacked

L1's principal structural concern is the relation between the binary code induced by (A) and the low-rank quadratic pencil

[
P_s=V^Toperatorname{diag}(A^Ts)V,
]

where (V) spans (ker(A)).

The low-rank spectrum is coupled to low-weight words in the row-space code.

A useful hybrid would therefore need to do more than change labels. It would need to break this persistent structure in a way that does not simply introduce a new, easier state-reconstruction problem.

---

## 3. Hybrid classes tested

### 3.1 Static L1

[
A_t=A_0.
]

This is the control.

### 3.2 L2 state selecting invertible row operations

[
A_t=R_tA_0,
]

where each (R_t) is an invertible binary matrix.

This models a state-dependent relabelling/mixing of the equation space.

### 3.3 L2 state selecting coordinate permutations

[
A_t=A_0Pi_t,
]

where (Pi_t) is a permutation matrix.

This models state-dependent rearrangement of algebraic coordinates.

### 3.4 State-dependent additive perturbation

[
A_t=A_0oplus B_t,
]

with (B_t) selected by the state.

This is the first class capable of genuinely changing the underlying code rather than merely relabelling it.

### 3.5 Fresh random control

Each (A_t) is an independent full-row-rank random binary matrix.

This is not proposed as a construction. It provides a control for the strongest possible loss of structural persistence in the toy experiment.

---

## 4. Toy experiment

Parameters:

- (n=8)
- (k=16)
- (Ainmathbb F_2^{8	imes16})
- (A) constrained to full row rank
- 8 state steps
- 20 independent trials
- complete enumeration of all (2^8-1=255) nonzero coefficient vectors (s)
- exact binary rank computation for every resulting (P_s)

For each state we recorded:

1. minimum nonzero row-space codeword weight;
2. number of quadratic forms with rank (le2);
3. number with rank (le4);
4. mean quadratic rank;
5. exact rank-spectrum distribution;
6. total-variation distance between the initial and state-dependent rank spectra.

The experiment is intentionally small enough that no sampling approximation is needed for the rank spectrum.

---

## 5. Result: row operations do not help

For every tested instance,

[
A_t=R_tA_0
]

produced exactly the same rank-spectrum multiset as (A_0).

This is expected algebraically: invertible row operations merely reparameterize the coefficient vector (s). They do not remove the underlying row-space/kernel structure.

Observed over 20 trials × 8 states:

- rank-spectrum total-variation distance: **0.0 in every case**;
- low-rank counts were unchanged;
- row-space minimum distance was unchanged.

Therefore an L2 state that merely changes the equation basis cannot repair L1.

### Conclusion

**REJECTED as a repair mechanism.**

---

## 6. Result: coordinate permutations do not help

For

[
A_t=A_0Pi_t,
]

the rank spectrum was again exactly preserved.

Observed over 20 trials × 8 states:

- rank-spectrum total-variation distance: **0.0 in every case**;
- low-rank counts unchanged;
- row-space minimum distance unchanged.

Coordinate permutation is therefore another form of concealment rather than structural repair.

### Conclusion

**REJECTED as a repair mechanism.**

---

## 7. Result: additive state changes can destroy persistence

The additive model

[
A_t=A_0oplus B_t
]

does genuinely change the algebraic instance.

Across the 20-trial experiment:

| Model | P[d_min ≤ 2] | mean # rank≤2 | mean # rank≤4 | mean rank |
|---|---:|---:|---:|---:|
| Static / row / permutation | 0.500 | 12.4 | 88.1 | 5.458 |
| Additive state | 0.375 | 14.4 | 87.7 | 5.433 |
| Fresh random | 0.463 | 13.1 | 84.5 | 5.490 |

The exact rank-spectrum distance from the initial state was:

| Model | mean TV distance | median | maximum |
|---|---:|---:|---:|
| Row operations | 0.000 | 0.000 | 0.000 |
| Coordinate permutations | 0.000 | 0.000 | 0.000 |
| Additive state | 0.096 | 0.071 | 0.549 |
| Fresh random | 0.100 | 0.071 | 0.376 |

Thus additive perturbation can remove exact persistence of the original rank spectrum.

However, it does **not** show a disappearance of low-rank forms at this toy size. The low-rank statistics remain broadly comparable to a fresh random control.

### Conclusion

**Structural persistence is weakened, but no hardness result follows.**

The hybrid has moved from "same L1 object under a disguise" to "a sequence of changing algebraic objects."

That is a meaningful change, but it creates a new question rather than solving the old one.

---

## 8. The critical attack: eliminate the L2 state

Suppose

[
A_t=Phi(A_0,S_t)
]

and the state trajectory (S_t) is recoverable from the public dynamics.

Then the attacker can simply compute

[
A_0,A_1,ldots,A_T
]

and attack each L1 instance directly.

The L2 component has then provided no cryptographic protection.

This is the same structural failure already observed in L2:

> history that is represented by a compact public state can often be attacked through the state representation rather than through the original history.

Therefore state concealment is not enough.

---

## 9. The second attack: MITM the state trajectory

If the L2 state is not directly recoverable, the attacker can attempt a bidirectional search on the state evolution.

For a finite state space (S), a (T)-step trajectory can be split at (T/2).

The attacker searches:

[
S_0ightarrow S_{T/2}
]

and

[
S_Tleftarrow S_{T/2}.
]

If compatible midpoint states can be enumerated efficiently, the hidden L2 trajectory becomes an ordinary finite-state reconstruction problem.

Once a candidate trajectory is recovered, the corresponding (A_t) sequence is known.

This means the hybrid has to defeat both:

1. algebraic attacks on the (A_t) sequence;
2. state-trajectory reconstruction.

---

## 10. The third attack: algebraic elimination of the state

A stronger hybrid could have

[
A_t=A_0oplus B(S_t).
]

If the state is encoded with a small number of Boolean variables, an attacker may attempt to introduce those variables directly into the algebraic system.

The target then becomes a larger coupled MQ system rather than a hidden dynamic history.

This is exactly the type of attack that must be tested before claiming that state-dependent evolution has created hardness.

No target-scale claim is made here; this report identifies the attack surface that must be evaluated.

---

## 11. What would actually constitute a successful hybrid?

The hybrid would need all three properties:

### A. L2 must destroy L1's persistent structure

The low-rank spectrum and low-weight-codeword structure must not remain invariant under the state evolution.

### B. The L2 trajectory must not have an efficient reconstruction

Otherwise the attacker simply learns the sequence (A_t).

### C. The combined system must not collapse into one algebraic system

Otherwise the attacker can eliminate the state variables and attack the resulting MQ instance.

Therefore the required condition is:

[
oxed{
	ext{Hybrid inversion}

otequiv
	ext{L1 inversion}
+
	ext{L2 inversion}
}
]

and also

[
oxed{
	ext{Hybrid inversion}

otequiv
	ext{one larger efficiently attackable algebraic system}.
}
]

---

## 12. Important negative result

A particularly important distinction emerged.

There are two fundamentally different kinds of state dependence:

### Type I — Representation state dependence

The state changes labels, basis, ordering, or other invertible representations.

This does **not** repair L1.

### Type II — Instance-changing state dependence

The state actually changes the algebraic instance.

This can destroy persistent L1 structure, but it turns the problem into reconstruction of a sequence of algebraic instances.

Only Type II is worth further investigation, and even that is currently unproven.

---

## 13. Decision

**L1×L2 HYBRID: NOT VALIDATED.**

The first proposed repair mechanisms fail:

- row-space/state relabelling: **fails exactly**;
- coordinate permutation: **fails exactly**;
- generic state-dependent additive changes: **changes the structure, but does not establish hardness**.

The hybrid therefore does **not** rescue L1 at present.

It also does not justify reopening L2 as a standalone hardness source.

### Current classification

- **L1:** FROZEN / NOT A SECURITY CANDIDATE.
- **L2:** REJECTED AS AN INDEPENDENT HARDNESS PARADIGM.
- **L1×L2:** FALSIFICATION-TESTED; NO SECURITY CLAIM.
- **L3:** remains the next independent mathematical direction.

A future hybrid experiment is justified only if it introduces a principled Type-II state transformation with a compact state, no efficient state reconstruction, and no obvious algebraic elimination.

---

## 14. Research lesson

The hybrid experiment sharpens the earlier L2 lesson:

[
oxed{
	ext{Hiding an algebraic instance is not the same as making algebraic inversion hard.}
}
]

And it sharpens the L1 lesson:

[
oxed{
	ext{Changing an algebraic instance is useful only if the mechanism that changes it is itself not an easier attack surface.}
}
]

The composition therefore does not currently provide the missing hardness argument.
