# Step 7 — Exact-Binary F_A Compatibility with the Lattice TLP Compiler

Date: 2026-12-26

## 1. Scope

Roadmap Step 7 asks whether the exact-binary sequential function

F_A(x) = -A G^{-1}(x) mod q

can be used as the sequential function inside the Agrawal–Malavolta–Zhang lattice TLP compiler.

Working research parameters from Step 6:

- n = 320
- ell = 2
- q = 4
- k = n*ell = 640
- A in Z_4^(320 x 640)
- state encoding = 640 bits = 80 bytes

These parameters are a temporary research candidate, not a final security claim.

## 2. Compatibility theorem

Define the bit encoding

Enc_2 : Z_4^320 -> {0,1}^640

by writing each coordinate x_i in its unique 2-bit binary decomposition. Let Dec_2 be its inverse.

Define

f_A = Enc_2 o F_A o Dec_2.

Then

f_A : {0,1}^640 -> {0,1}^640.

For every T and every encoded input x,

f_A^T(Enc_2(x)) = Enc_2(F_A^T(x)).

This follows immediately because Enc_2 and Dec_2 are exact inverses and are applied between iterations.

Therefore an endpoint-only adversary for the bit-string function is exactly an endpoint-only adversary for the original q-ary function, up to reversible encoding/decoding overhead that is polynomial in the security parameter and independent of T.

## 3. Why the orientation difference is not a blocker

The Agrawal–Malavolta–Zhang compiler is generic. Its theorem requires an efficiently computable sequential function f : X -> X and does not require the particular candidate f_A(x)=G^{-1}(Ax) listed in its preliminaries.

Our exact-binary map can therefore be supplied as the function f, provided the corresponding endpoint sequentiality assumption holds.

This resolves the old "PaperCraft / lattice-TLP function orientation" concern at the compiler-interface level. The two mathematical functions should still not be conflated; we are using our own f as a black-box sequential function.

## 4. Output-only requirement

This is the crucial match.

Agrawal–Malavolta–Zhang define sequentiality directly as hardness of computing the endpoint f^T(x) from a uniformly sampled x using a polynomial-size circuit of depth o(T).

Their TLP theorem then reduces a successful sublinear-depth puzzle solver to a sublinear-depth computation of f^T(x).

Our Step-5 assumption is explicitly endpoint-only:

  given the public instance parameters and fresh x,
  compute F_A^T(x) in o(T) online depth.

Thus the security property needed by the compiler and our endpoint-sequentiality assumption are aligned. No SIS-Seq trace-recovery assumption is needed for this compiler reduction.

## 5. Complete compiler mapping

The reusable compiler can be instantiated abstractly as follows.

PSetup(1^kappa,T):
  - sample/fix the public A according to the selected model;
  - build the one-step circuit C_A that maps the encoded state x to f_A(x);
  - construct the T-fold circuit C_A^T with the compiler's control state;
  - run the reusable garbling/SRE setup;
  - publish pp.

PGen(pp,s):
  - sample uniform x in {0,1}^640;
  - sample a 640-bit random mask m;
  - sample a 640-bit Goldreich–Levin challenge r;
  - encode the compiler input (0,x,m,0,1);
  - publish the encoded input plus r and r·m xor s.

PSolve(Z):
  - evaluate the encoded T-fold circuit;
  - recover the masked message m;
  - compute r·m and recover s.

The actual rGC/SRE object is not implemented in this research batch; the supplied Python file is only a functional interface model.

## 6. Correctness

The compiler circuit has two terminal branches. The honest PGen branch starts with control bit 0, so after T iterations it returns the original mask m.

Thus the Goldreich–Levin predicate recovers the protected bit exactly, assuming correct SRE/rGC evaluation.

Separately, the exact-binary function itself has unique binary decomposition at every state because q=2^ell and m=n*ell. Hence the underlying iteration has a unique exact binary trace, although trace uniqueness is not required by the generic TLP compiler.

## 7. Hiding and security composition

The compiler's security proof uses privacy of the randomized encoding/garbled input and a depth-preserving Goldreich–Levin reduction. Any sublinear-depth puzzle solver that recovers the protected message with non-negligible probability yields, after the reduction, a sublinear-depth endpoint computation of f_A^T(x).

Therefore, conditionally:

  endpoint sequentiality of f_A
  + secure reusable rGC / SRE
  => reusable TLP security.

For the plain model, the same compiler argument applies with the paper's sublinear randomized encoding instead of reusable garbling.

## 8. Quantum-security caveat

The compiler paper describes the construction as plausibly post-quantum and bases the encoding machinery on circular small-secret LWE, but the paper's generic compiler theorem is stated with a standard sequential-function assumption and the encoding primitive's security.

For a quantum-secure claim we must instantiate every underlying indistinguishability/encoding assumption against QPT adversaries, not merely cite the word "lattice" or the classical theorem. This remains an explicit assumption/instantiation obligation.

## 9. Fixed-A versus fresh-A

Two deployment modes are possible.

### Reusable setup / fixed A

A is fixed in the public circuit and the same setup can protect many puzzles. This aligns naturally with the reusable TLP compiler.

Security then relies on our Model-A sequentiality assumption, including preprocessing and repeated challenges under the same A.

### Fresh A per puzzle

A is freshly sampled for each puzzle. This aligns better with Model B and prevents a single matrix-specific preprocessing table from being reused across all puzzles.

However, the circuit itself changes with A, so reusable setup cannot simply be shared across puzzles. The plain/sublinear-encoding route is the cleaner match if fresh-A puzzles are required.

This is a protocol choice, not a mathematical incompatibility.

## 10. Parameterization issue discovered in Step 7

The compiler paper writes the security parameter and function input length using the same symbol lambda. Our working candidate has:

  cryptographic target: kappa = 128 bits
  function state length: L = 640 bits = 5*kappa.

A clean final treatment should therefore use a two-parameter formulation:

  f_A : {0,1}^{L(kappa)} -> {0,1}^{L(kappa)}.

The compiler proof only uses polynomial-size inputs and circuits, but this generalized notation should be written formally before claiming a literal theorem instantiation. It is a parameterization cleanup, not a mathematical incompatibility.

## 11. Reference implementation checks

The batch contains:

- Python reference implementation of the q=4 exact-binary map.
- Packed-mask optimization.
- C++ KAT verifier.
- Deterministic 320x640 A test vector.
- A packed 2-bit matrix (51,200 bytes).
- Exact input/output state vectors (80 bytes each).
- C++ timing harness.

The deterministic KAT passed.

A packed-mask implementation on the available container measured approximately 33.9 microseconds per one-step iteration for n=320, ell=2, k=640 over 20,000 iterations. This is a model-environment benchmark, not a benchmark of the user's machine and not yet a cryptographic implementation benchmark.

The packed optimization uses, for each output row,

  sum_j A[r,j] b_j mod 4

as three disjoint bit-mask popcount sums for coefficients 1, 2, and 3. This preserves exactly the same function.

## 12. Step-7 conclusion

### PROVEN / ESTABLISHED

- The encoded exact-binary F_A is a function X -> X with the correct input/output shape for the generic lattice-TLP compiler.
- Repeated bit-encoded F_A is exactly equivalent to repeated q-ary F_A.
- The compiler's output-only sequentiality requirement matches our Step-5 endpoint assumption.
- The generic TLP reduction therefore applies conditionally to our function.
- The exact binary relation has a unique trace, although the compiler does not need to expose that trace.

### EXPERIMENTALLY VERIFIED

- Reference implementation and deterministic KAT for n=320, ell=2, q=4.
- Packed optimization agrees with the direct definition.

### UNRESOLVED / REQUIRED BEFORE A FULL QUANTUM-TLP CLAIM

- Concrete reusable rGC/SRE instantiation and implementation.
- Formal two-parameter security theorem with cryptographic parameter kappa=128 and state length L=640.
- Explicit QPT security formulation for the encoding/garbling assumptions.
- Final decision between fixed-A reusable setup and fresh-A plain-model puzzles.
- Concrete TLP puzzle size, generation cost, and evaluation cost.

### Step-7 status

STEP 7 — COMPATIBILITY PROVED AT THE COMPILER-INTERFACE / REDUCTION LEVEL; CONCRETE INSTANTIATION REMAINS OPEN.

This is enough to proceed to Step 8, while carrying the above explicit caveats.


> **Scope warning (`tlp_interface.py`):** `toy_psolve` ignores `endpoint` and is strictly a shape/interface check. Do **not** cite `tlp_interface.py` as cryptographic TLP testing in `CONTEXT.md` or any external summary.
