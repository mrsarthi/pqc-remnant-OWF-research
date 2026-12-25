## 36. Step 5 Final Status — Conditional Endpoint-Sequentiality Foundation

### Step 5 is now DONE as a conditional security foundation

Step 5 required establishing a defensible endpoint-sequentiality assumption or reduction. This has now been achieved.

The important distinction remains:

**DONE does not mean mathematically proven sequentiality.**

It means the security foundation is now formal and explicit.

### Final hierarchy

For the **fresh-(A,x) Model B**, a uniform all-T endpoint breaker with sublinear online depth would allow all prefix endpoints to be computed in parallel. A deterministic candidate graph can be built using the known one-step transition F_A, and pointer jumping reconstructs the unique path. Applying G^{-1} to the recovered states gives the exact binary staircase witness.

Therefore, for the stated uniform attack class:

\[
\text{Exact SIS-Seq} \Rightarrow \text{Model-B endpoint sequentiality}.
\]

For the stronger **fixed-A preprocessing Model A**, the same reduction requires an offline-preprocessing exact-binary assumption because arbitrary A-dependent preprocessing is excluded from the online budget:

\[
\text{OE-SIS-Seq-Exact} \Rightarrow \text{Model-A endpoint sequentiality}.
\]

### OE-SIS-Seq-Exact

Define the assumption as follows:

- sample public A;
- allow arbitrary polynomial preprocessing on (A,T) before fresh x;
- allow polynomial-size classical or quantum advice/state;
- after x is sampled, require the solver to output the exact binary staircase witness and endpoint;
- require negligible success for online depth below the chosen sequentiality threshold.

### What has been established

- **PROVEN:** exact binary staircase relation is equivalent to the honest T-step trajectory.
- **PROVEN:** for q=2^ell, the honest trajectory witness is unique.
- **PROVEN at the asymptotic circuit-construction level:** uniform all-T endpoint breaking gives a witness solver using parallel prefix attacks, polynomially many candidate copies, one-step local transition checks, and polylog-depth pointer jumping.
- **EXPERIMENTALLY SUPPORTED:** Step 4 found no concrete fixed-A o(T) endpoint attack across the investigated attack families.
- **PLAUSIBLE:** exact-binary sequentiality.
- **UNRESOLVED:** hardness of OE-SIS-Seq-Exact against quantum attackers.
- **UNRESOLVED:** reduction of OE-SIS-Seq-Exact to ordinary LWE/SIS.

### Prior-art connection

Lai–Malavolta use the same exact function and explicitly state that its sequentiality is a new fine-grained assumption not reduced to standard assumptions. They also explicitly discuss fixed-A offline preprocessing attacks against a relaxed norm-bounded relation. Their known attacks do not break the exact binary variant.

### Security wording to preserve

> The construction's endpoint sequentiality is conditional on an exact-binary SIS-Sequentiality assumption. In the fixed-A preprocessing model, the required assumption is its offline-preprocessing strengthening. A uniform sublinear-depth endpoint algorithm would imply a sublinear-depth solver for the corresponding exact-binary staircase relation.

Do NOT write that LWE/SIS proves sequentiality, and do NOT write that quantum sequentiality is proven.

### Roadmap transition

Step 5 may now be marked **DONE (conditional foundation established)**.

The roadmap can proceed to **Step 6: parameter selection**, while preserving all Step-5 caveats and the exact assumptions above.
