# Step 5 — Endpoint Sequentiality: Research Report
Date: 2026-12-25

## 1. Step 5 objective

Step 5 asks whether the lack of a known `o(T)` attack from Step 4 can be converted into a defensible security statement for the exact iteration

    F_A(x) = -A G^{-1}(x) mod q,
    q = 2^ell,
    k = n ell.

The desired statement is stronger than ordinary one-wayness or collision resistance:

> A polynomial-resource adversary, even with preprocessing for a fixed public A and with quantum computation online, cannot compute the exact endpoint F_A^T(x) in sublinear sequential depth for a fresh random x.

This is a fine-grained / depth assumption, not a conventional polynomial-time hardness assumption.

## 2. Critical prior-art identity

The exact core function is already present in Lai–Malavolta, `Lattice-Based Timed Cryptography` (CRYPTO 2023; ePrint 2024/540). They define

    f_A(x) = -A G^{-1}(x) mod q

and study T-fold iteration. Their exact version uses binary witnesses and conjectures that finding the output/witness pair for random (A,x) requires sequential depth roughly T. They explicitly state that this is only heuristic evidence and cannot be reduced to a standard computational assumption such as LWE.

This means our research is not establishing a new sequential-function primitive from scratch. The mathematical core has prior art. Potential novelty must therefore come from our exact security game, parameterization, signature construction, composition, performance, proof system, or another genuinely new component.

## 3. What Step 5 can and cannot prove

### 3.1 Standard lattice hardness is insufficient

LWE/SIS-style assumptions support ordinary cryptographic properties of the base function, such as collision resistance or one-wayness under appropriate parameters. They do not normally distinguish a circuit of depth T from one of depth o(T) when both are polynomial size.

Therefore there is no honest reduction of endpoint sequentiality directly to ordinary LWE/SIS known from the literature.

Status: UNRESOLVED / not a valid Step-5 reduction.

### 3.2 Exact SIS-Sequentiality is close, but not identical

Lai–Malavolta formulate an exact sequential relation whose witness is the full binary trajectory

    u = (u_0, ..., u_{T-1})

and whose staircase linear system encodes the chain. For q = p^ell, the exact binary decomposition makes the trajectory witness unique for a fixed input and endpoint.

Their exact SIS-Seq assumption is therefore extremely close to our problem.

However, their formal assumption is fundamentally phrased as hardness of producing a valid output/witness relation, while our target is strictly endpoint-only:

    given x, output y = F_A^T(x).

A y-only algorithm is not automatically a witness-producing algorithm. Extracting the whole trajectory from y without paying essentially the sequential work is itself an unresolved problem.

Therefore:

    Endpoint hardness  ->  SIS-Seq hardness

is not presently a depth-preserving theorem.

Status: REDUCTION GAP / UNRESOLVED.

### 3.3 Proof-system reductions do exist

SALSAA (2025/2124) demonstrates an important conditional route for VDFs: a depth-preserving knowledge-extraction framework can reduce a successful insufficient-depth prover to an SIS-Seq solver. The extractor increases depth only by a polynomial in the security parameter.

This is a real reduction, but it applies to a VDF/proof-system wrapper with a knowledge extractor. It is not a direct reduction from pure endpoint computation to SIS-Seq.

Status: PROVEN for the cited proof-system setting, but not yet a proof for our bare endpoint function.

## 4. Exact binary relation

Let x_0 = x and define the honest binary trajectory

    u_i = G^{-1}(x_i),
    x_{i+1} = -A u_i mod q.

Then the complete trajectory satisfies the staircase system

    G u_0          = x_0
    A u_0 + x_1    = 0
    G u_1          = x_1
    A u_1 + x_2    = 0
    ...
    G u_{T-1} - x_{T-1} = 0
    A u_{T-1} - x_T     = 0

up to the sign convention used in the chosen stacked matrix.

Because q is a power of two and G^{-1} is exact binary decomposition, the honest witness is uniquely determined by the successive states.

This gives a clean correctness relation, but uniqueness does not by itself imply that a fast endpoint algorithm can be converted to a fast witness extractor.

## 5. Proposed security assumption for our research

### Q-FAS-Endpoint: Quantum Fixed-A Endpoint Sequentiality

For security parameter lambda, let A be sampled uniformly from Z_q^(n x k), with q = 2^ell and k = n ell.

A preprocessing algorithm P receives (1^lambda, A, T) and may be classical or quantum, with polynomial total time, size, memory, and polynomial-size quantum advice/state.

It outputs preprocessing state s.

A fresh challenge x is sampled uniformly from Z_q^n.

An online quantum algorithm Q receives (1^lambda, A, T, x, s) and must output

    y = F_A^T(x).

The online circuit may use polynomial width, polynomial total gate count, polynomial ancilla, and arbitrary parallelism.

The assumption states that for every polynomial-resource preprocessing algorithm P and every polynomial-resource quantum online algorithm Q whose sequential/round-equivalent depth is o(T),

    Pr[Q outputs F_A^T(x)] = negl(lambda).

The probability is over A, x, preprocessing randomness/measurements, and the internal quantum execution.

### Round-equivalent versus raw gate depth

The honest reversible implementation has a nonconstant gate-depth cost per round. Our current construction gives an upper bound of approximately

    d_step(k,ell) = O(log k * log ell)

for a suitable balanced arithmetic implementation, with polynomial workspace.

Therefore the cleanest security statement should be normalized in two ways:

1. Round model: no online algorithm using o(T) sequential transition rounds.
2. Circuit model: no algorithm with depth o(T * d_step(k,ell)) up to the chosen normalization.

We must not silently equate T rounds with T elementary gates.

## 6. Model hierarchy

There are three increasingly strong statements:

### S1 — Random-instance exact sequentiality

For random (A,x), no polynomial-size quantum circuit computes F_A^T(x) in sublinear depth.

This is closest to the original Lai–Malavolta conjecture.

### S2 — Fixed-A preprocessing sequentiality

A is fixed and publicly known. A preprocessing algorithm may perform polynomial work on A before the fresh x is sampled. The online algorithm must still compute F_A^T(x) in sublinear depth.

This matches our frozen Model A and is strictly more explicit about preprocessing.

### S3 — Endpoint-only fixed-A quantum sequentiality

Same as S2, but the required output is only the endpoint y, with no trajectory witness required.

This is the actual security statement we need.

Thus the hierarchy is approximately

    ordinary SIS/LWE hardness
          < exact SIS-Seq
          < fixed-A endpoint sequentiality
          < any stronger adversarial model we choose to support.

The arrows are conceptual strength relationships, not proven reductions.

## 7. Why the exact-binary condition matters

The major attacks against the original lattice sequentiality proposal target relaxed norm-bounded witnesses rather than the exact binary trajectory. Peikert–Tang completely broke the bounded-norm sequentiality assumption with sublinear-depth attacks, while Lai–Malavolta explicitly note that the exact binary variant was not affected by those attacks.

Therefore binary exactness is not a cosmetic detail. It is presently a central security boundary.

Removing the exact binary constraint would invalidate the Step-5 foundation unless a new proof were found.

## 8. Quantum status

The original Lai–Malavolta work explicitly intended its sequentiality conjecture to cover quantum circuits, but also states that a formal quantum security proof for its PoSW construction remained open. In particular, a generic collapsing/special-soundness argument was not enough because the relevant extractor depth could scale polynomially with T.

Therefore we cannot claim a published proof of quantum sequentiality for the bare endpoint function.

Our situation is stronger experimentally because Step 4 independently investigated a broad collection of fixed-A classical and quantum-preprocessing routes and found no concrete o(T) endpoint shortcut.

That evidence strengthens plausibility but does not convert the assumption into a theorem.

## 9. Step-5 conclusion

The strongest defensible statement at this point is:

> The exact-binary function F_A is a prior-art lattice sequential-function candidate. For our stronger fixed-A, preprocessing-allowed, endpoint-only quantum game, no depth-preserving reduction to standard LWE/SIS is known, and the existing SIS-Seq assumption does not automatically imply endpoint-only hardness because witness extraction from a fast endpoint algorithm is unresolved. Therefore the required security foundation remains a new explicit fine-grained assumption, supported by prior art and our Step-4 attack evidence, but not proven.

Evidence label:

    PLAUSIBLE / EXPERIMENTALLY SUPPORTED

Not:

    PROVEN

## 10. Step-5 tasks still remaining

Before declaring Step 5 complete, we should:

1. Formalize the exact preprocessing/advice game mathematically, including classical and quantum preprocessing.
2. Prove the exact endpoint-to-staircase equivalence and identify precisely where witness extraction is needed.
3. Attempt a depth-preserving endpoint-to-witness reduction; if impossible with current tools, preserve the obstruction explicitly.
4. Compare Model A with the random-(A,x) SIS-Seq formulation and determine whether any nonuniform/advice transformation is sound.
5. Define the sequentiality threshold as a function of T, k, ell, and the honest per-round depth.
6. State a final conditional theorem: if Q-FAS-Endpoint holds, what exact security properties of the later TLP/signature construction follow?
7. Determine whether a proof-system wrapper can inherit a formal reduction to SIS-Seq, while keeping bare endpoint security as a separate assumption.

Only after these are complete should Step 5 be marked done.
