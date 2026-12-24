# Candidate: Lattice-Based Chained Time-Lock Puzzle for Remnant Futures

**Status:** Research proposal; not a proven construction.

## 1. Objective

Reveal particle-specific future seeds in a strictly staged order. The attacker should not be able to start stage j+1 until stage j has been solved. The Speedster already knows its own future seeds; the attacker sees only the public puzzle chain.

This is a delayed-information mechanism. It does not, by itself, hide a particle's current position or prove that the attacker cannot identify the Speedster by some other observation.

## 2. Base lattice TLP candidate

Use the preprocessing-model lattice TLP of Agrawal, Malavolta and Zhang (CRYPTO 2024 / ePrint 2025/047), instantiated with a sequential function candidate from the lattice timed-cryptography literature.

The paper's base TLP has:

- `PSetup(1^lambda, T) -> pp`: reusable public preprocessing for delay parameter T.
- `PGen(pp, s) -> Z`: puzzle generation for a **one-bit** secret s.
- `PSolve(pp, Z) -> s`: puzzle solving.

Its theorem states that the TLP is reusable-secure assuming a reusable garbling scheme and that the repeated function `f^T` is sequential. The construction also relies on circular small-secret LWE for its lattice components.

Candidate lattice sequential function family:

`f_A(x) = G^{-1}(A x) mod q`

with parameters chosen so input and output domains coincide. The TLP paper explicitly identifies this lattice function as a candidate sequential function. Its output-only sequentiality is a conjectured assumption, not a proven theorem.

PaperCraft is related but distinct: it implements a lattice VDF whose accepted proof establishes a sequential computation trace under SIS-Seq and a depth-preserving knowledge-sound argument. Its proof-based guarantee must not be silently treated as the output-only sequentiality assumption required by the TLP compiler. A proof-gated TLP would be a separate construction needing its own proof.

## 3. Multi-bit stage key

The base TLP in the paper is written for a one-bit secret. For a stage key `K_j` of kappa bits, define:

`Z_j = (PGen(pp, K_j[1]), ..., PGen(pp, K_j[kappa]))`.

The kappa puzzles use independent randomness and can be solved in parallel. The intended delay per stage remains T, while puzzle size and total work grow by kappa.

A formal multi-instance confidentiality proof is required. The intended route is a hybrid argument over the kappa bits, using reusable security of the base TLP and independent puzzle randomness. Do not assume this extension is automatically covered by the paper's single-bit notation without writing the reduction.

## 4. Chaining wrapper

For L stages:

1. Sample independent random 256-bit stage keys `K_1, ..., K_L`.
2. Generate `Z_j`, a kappa-bit lattice-TLP encryption of `K_j`.
3. Let `M_j` be the future seed or future description associated with stage j.
4. For each j, create:

   `C_j = AEAD.Enc(K_j, Encode(chain_id, j, M_j, Z_{j+1}))`

   where `Z_{L+1} = empty`.
5. Publish `pp`, `Z_1`, and all ciphertext records `C_1, ..., C_L`.
6. Keep `Z_2, ..., Z_L` hidden inside the preceding AEAD ciphertexts.

Solver:

1. Solve `Z_1` to recover `K_1`.
2. Decrypt `C_1` to recover `M_1` and `Z_2`.
3. Solve `Z_2`, recover `K_2`, and decrypt `C_2`.
4. Continue until stage L.

The next puzzle itself, not merely its message, remains inaccessible until the previous stage key is recovered. This is intended to block the naive parallel-precomputation attack against ordinary independent puzzles.

Use a post-quantum-appropriate symmetric security level. A 256-bit AEAD key is a conservative starting point against generic Grover key search, but this does not compensate for weaknesses in the lattice sequentiality assumption.

## 5. What this construction would claim (if proven)

Under the required assumptions, a solver that wants to obtain stage L's future information must unlock the stages in order. If each stage requires T sequential depth, the intended chain depth is approximately L*T, while the kappa bits inside a single stage may be processed in parallel.

This is **not** a claim that all work scales as L*T for every attacker objective. An attacker who only wants an early stage's message may stop early. The chain only delays later-stage information.

## 6. Required security assumptions and proof obligations

1. **Output-only sequentiality:** The exact lattice function `f_A` must resist computing `f_A^T(x)` in depth o(T), including public preprocessing. This is conjectural.
2. **Fixed-matrix/preprocessing resistance:** The matrix A is public and fixed by setup. Analyze the precomputation attacks known for relaxed bounded-norm variants. Prefer the exact binary sequential relation; do not use the relaxed relation without re-analysis.
3. **Reusable / multi-instance TLP security:** Prove security when polynomially many one-bit puzzles use the same public setup, or use independent setups per stage.
4. **Multi-bit key secrecy:** Prove the kappa-parallel-bit extension by a hybrid argument.
5. **AEAD security:** Prove that hiding the next puzzle object under the previous stage key prevents early recovery, including chosen-ciphertext and tampering attacks.
6. **Quantum security:** The circular small-secret LWE and sequentiality assumptions, plus PRG/PRF/AEAD, must be analyzed for quantum adversaries. The lattice assumptions are plausible post-quantum foundations, not proof against all quantum algorithms.
7. **Correctness failures:** If the chosen sequential function can output failure (`bottom`), define robust rerandomization/restart semantics and prove they do not create shortcuts or alter the delay guarantee.
8. **Puzzle issuance timing:** Define exactly when each stage becomes public and when the next challenge seed is generated. No future challenge may be predictable from earlier public values.

## 7. Shared setup versus fresh setup

Two variants should be compared:

- **Shared `pp` / shared A:** Efficient and matches reusable preprocessing, but requires a strong multi-instance sequentiality argument for many independent inputs under one fixed public function.
- **Fresh `pp_j` / fresh A_j per stage:** Better isolation against cross-stage precomputation, but setup cost may grow with L. A later stage's setup and puzzle must themselves remain encrypted until the preceding stage is solved.

The pilot does not choose between these variants.

## 8. Relationship to existing C-TLP

Abadi and Kiayias (Financial Cryptography 2021) give a C-TLP pattern in which each stage hides the next stage's random generator in the previous stage's time-lock plaintext. Their proof relies on the base TLP, symmetric encryption, and commitments. Their concrete base uses RSA-style repeated squaring, so that instantiation is not our post-quantum choice.

The protocol above is a **new wrapper adaptation**: it encrypts the entire next lattice-TLP puzzle object, rather than reusing their RSA generator mechanism. Its security requires a new reduction; it is not covered automatically by the 2021 theorem.

A 2025 smaller-puzzle C-TLP by Kumar and Padhye explicitly relies on integer factorization and is also not suitable for the post-quantum target.

## 9. Relation to the Speedster / Time Remnant architecture

Candidate use:

- Each stage message M_j contains one particle's future seed (or a compact description of its next future).
- Future seeds are independent and domain-separated.
- The Speedster knows its own future seeds and can move without solving the public puzzles.
- Time Wraths receive only the public chain and must solve stages to learn the corresponding future information.

Important limitation: the chain is linear. Our particle creation process branches (parent remains active while a child creates a different future). We must define a serial release order for all branch-future records, and analyze whether revealing one record lets the attacker infer the genuine particle or eliminate candidates without opening all stages.

The chain does not prevent tracking of a particle's currently observable position. It only delays information placed inside the future-seed messages.

## 10. Toy pilot findings

The accompanying script uses 256 independent SHA-256 iteration chains per 256-bit stage key and AES-256-GCM to model the wrapper. For five stages and 1,000 toy iterations per one-bit challenge:

- Protected chain recovered all five future messages correctly.
- Modelled sequential depth: 5,000 iteration units.
- Total one-bit hash work: 1,280,000 evaluations.
- If all challenge vectors are public, the stages can be evaluated in parallel with depth 1,000 (given enough workers).
- If the challenge vector is reused across stages, one delayed computation unlocks all stages.
- If future challenge vectors are deterministically predictable from public data, the attacker can precompute them and parallelize.
- AES-GCM tampering was rejected.

These measurements validate only the dependency logic. SHA-256 iteration is not a lattice TLP, the timings are not a delay guarantee, and no cryptographic hardness claim follows.

## 11. Current verdict

**Worth pursuing as a protocol design candidate; not yet a secure post-quantum construction.**

The best next work is a proof-oriented analysis of:

1. The multi-instance reusable security of the lattice TLP under one shared setup.
2. The multi-bit key extension.
3. The AEAD chaining reduction.
4. The fixed-A output-only sequentiality assumption and its precomputation attacks.
5. How the linear chain maps to the branching Speedster/Remnant future tree.

Do not integrate with the hypergraph yet. First establish that the chained future-disclosure layer has a defensible security model.
