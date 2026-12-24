# Nested Future Disclosure — AEAD Protocol-Logic Pilot

**Date:** 2026-12-22  
**Classification:** Toy protocol-logic experiment; not a cryptographic implementation.

## Executive result

The nested future-disclosure idea is structurally plausible, but **only if the complete next-stage TLP instance is hidden** until the previous stage unlocks.

A toy implementation using iterated SHA-256 and AES-256-GCM successfully demonstrated:

- Hidden full-instance chain: all six future seeds were recovered in order, requiring 6 sequential chains.
- Later VDF inputs leaked publicly: the attacker can precompute all six chains in parallel; after the first delay, later stages decrypt without more sequential work.
- Same VDF input reused: one hash chain result derives all stage keys.
- Tampering with the outer ciphertext is rejected by AEAD authentication.

This validates the protocol dependency logic only. SHA-256 iteration is not PaperCraft, not a formally secure VDF, and not evidence of cryptographic sequentiality.

## 1. Important prior art: Chained Time-Lock Puzzles

Abadi and Kiayias introduced **Chained Time-Lock Puzzles (C-TLP)** in *Multi-instance Publicly Verifiable Time-lock Puzzle and its Applications* (Financial Cryptography 2021).

Their construction solves essentially the same scheduling problem: reveal messages one after another without requiring the solver to run all puzzles in parallel. It hides the next stage's random generator inside the current stage's time-locked message. A next-generator-privacy lemma argues that the solver cannot obtain that generator before solving the preceding stage.

Their paper also explicitly describes and rejects a naive chain: if all later puzzle generators are public, the attacker can precompute all repeated-squaring results in parallel before opening the first puzzle. This is exactly the precomputation failure we must avoid.

The concrete C-TLP uses RSA unknown-order groups, factoring hardness, and sequential modular squaring. It is **not post-quantum secure** and should be treated as a design blueprint, not adopted directly.

References:
- Abadi & Kiayias, 2021: https://doi.org/10.1007/978-3-662-64331-0_28
- Full open-access paper: https://www.pure.ed.ac.uk/ws/portalfiles/portal/439405967/AbadiKiayiasSpringer2020Multi-instancePublicyVerifiable.pdf

## 2. Candidate lattice adaptation

The 2025 lattice TLP of Agrawal, Malavolta and Zhang accepts a repeated sequential function and gives a reusable-preprocessing construction under circular small-secret LWE, provided the underlying function is sequential.

A possible adaptation of the C-TLP principle is:

1. Make the first lattice TLP instance public.
2. Encrypt the **entire next TLP instance** under the secret released by the current stage.
3. Include the next stage's complete encoded input, masks, and metadata inside that authenticated ciphertext.
4. On solving stage i, decrypt and expose stage i+1.
5. Use a fresh independent sequential-function input at every stage.

The lattice TLP paper's displayed syntax carries a one-bit secret. A future-route seed requires a multi-bit extension or another proven key-release method. We have not established that extension or the multi-stage security theorem.

References:
- Agrawal, Malavolta & Zhang, *Time-Lock Puzzles from Lattices*, 2025: https://eprint.iacr.org/2025/047
- Lai & Malavolta, *Lattice-Based Timed Cryptography*, 2024: https://eprint.iacr.org/2024/540
- Osadnik et al., *Papercraft*, 2025: https://eprint.iacr.org/2025/879

## 3. Protocol-logic model tested

For stages i = 0,...,R (original plus R Remnants):

- Sample a fresh random VDF input x_i.
- Compute a toy output y_i = SHA256^T(x_i).
- Derive a stage key K_i = SHA256(domain || i || y_i).
- AEAD-encrypt the particle's future seed and the complete next-stage package under K_i.
- Publish only x_0 and the first ciphertext. Later x_i values are encrypted inside earlier stages.

The correct chain therefore reveals one future seed and one new challenge input at each unlock.

## 4. Executed experiment

Parameters:

- 5 Time Remnants + 1 original = 6 stages.
- T = 4,000 toy SHA-256 iterations per stage.
- AES-256-GCM for authenticated wrapping.
- Fresh 256-bit inputs and future seeds.

| Scenario | Total sequential hash work | Ideal parallel depth | Outcome |
|---|---:|---:|---|
| Full future inputs hidden inside prior stages | 24,000 | 24,000 | Sequential recovery of all 6 seeds |
| All future inputs leaked publicly | 24,000 | 4,000 | All stages can be precomputed in parallel; later decryption needs no further hash work |
| Same input reused at every stage | 4,000 | 4,000 | One hash result unlocks every stage |

The parallel-depth numbers are an idealized circuit/worker model. The script also executed the toy SHA-256 and AES-GCM operations locally to validate correctness, full-chain recovery, precomputation reuse, and ciphertext integrity. Local CPU timings are not cryptographic benchmarks.

## 5. Main findings

1. **Hide the full challenge instance.** Hiding only the route seed or message is insufficient if the later VDF input is public.
2. **Fresh input per stage.** Domain-separating the KDF does not repair repeated VDF inputs; the same VDF output can be reused to derive every stage key.
3. **C-TLP is prior art.** The scheduling mechanism is not new. Our research contribution, if any, would be a secure post-quantum/lattice instantiation suitable for the Remnant architecture.
4. **One-bit output is unresolved.** The lattice TLP paper's shown construction encrypts one bit. We need a secure multi-bit future-seed construction and a multi-stage composition proof.
5. **Shared setup and many puzzles need proof.** The single reusable-TLP theorem is not automatically a theorem for our complete nested, correlated, multi-stage protocol.
6. **Visible motion remains a separate problem.** Delaying knowledge of future route seeds does not stop an attacker from observing current positions or intercepting visible movement.

## 6. What remains to be established

- Adapt C-TLP's next-generator-privacy mechanism to the lattice TLP's full encoded-instance input.
- Prove that the whole next-stage instance remains hidden under authenticated encryption until the current stage is solved.
- Design a secure multi-bit route-seed release. The 1-bit construction cannot simply be assumed to encrypt an AES key.
- Prove multi-instance security under a shared reusable setup and correlated nested ciphertexts.
- Analyse precomputation, batch solving, parallel adversaries, and quantum attacks.
- Ensure each stage is fresh and unpredictable at the point it is issued.
- Integrate the chain with the actual Remnant creation schedule without exposing route or identity information through observable movement.

## Verdict

**Promising protocol architecture; not yet a cryptographic construction.** The toy experiment confirms the exact precomputation failure we must prevent. Existing C-TLP work provides a blueprint, but its concrete RSA construction is quantum-vulnerable. Our next mathematical task is a lattice-based C-TLP composition with a secure multi-bit key-release mechanism.
