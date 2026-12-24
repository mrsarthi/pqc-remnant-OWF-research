# Stage 8A — Polynomial Dynamical Systems and Algebraic Inversion

Status: initial implementation complete; small exact-field campaign run.

## Mathematical model

Let `F_q` initially be a prime field with exact arithmetic. The hidden input is
`x in F_q^n`, sampled from an explicit distribution. Public coefficients define

```text
x_(t+1) = F(x_t)
y = H(F^T(x))
```

The attacker receives `q`, `n`, `T`, all coefficients, and `H`. The any-preimage
task is to find any `x'` satisfying `H(F^T(x'))=y`; original-state recovery
requires `x'=x`.

The implementation must preserve sequential evaluation. If `T` grows with the
security parameter, expanding `F^T` symbolically can be exponentially larger
than evaluating it step by step and must be costed separately.

## Track A — dynamics-derived systems

The first track will encode only explicitly justified pieces of the existing
particle systems. A faithful finite-field encoding must state how Möbius side
orientation, collision predicates, and modular position updates are represented.
If a Boolean/equality condition is represented with indicator polynomials, the
degree and auxiliary variables will be recorded. A model will not be called
Möbius-derived unless its correspondence is demonstrated; otherwise it is
labelled a generic comparison.

## Track B — generic polynomial systems

Generic linear, quadratic, cubic, sparse, dense, coupled, iterated, and
polynomial-observation maps will be labelled MQ baselines. They are not new
cryptographic constructions. Coefficient distributions, term counts, input
distribution, and output distribution are part of every manifest.

## Small coupled polynomial example

Work over `F_5` with state `(x,y)` and one transition:

```text
F(x,y) = (x+y+1, xy+y+1)
H(a,b) = (a,b)
T = 1
```

Given output `(a,b)`, inversion is the system

```text
x + y + 1 - a = 0
xy + y + 1 - b = 0       over F_5.
```

Eliminate `x` using `x=a-y-1`. The second equation becomes

```text
−y² + (a−1)y + (1−b) = 0 mod 5.
```

Thus the inverse reduces to a univariate quadratic, solvable by testing the five
field elements or by the finite-field quadratic algorithm. Forward evaluation
uses two multiplications and additions. The map is therefore a useful coupled
example, but not a hard inverse.

For example, input `(2,3)` gives output `(1,0)` in `F_5`:

```text
a = 2+3+1 = 1 mod 5
b = 2*3+3+1 = 0 mod 5
```

The same derivation applies regardless of whether the output has one or multiple
preimages; any-preimage success is the relevant first benchmark.

## Controls

1. Triangular map: `F(x,y)=(x+y, y+1)`, directly inverted by `y'=y+1`, `x'=x+y`.
2. Canonical many-to-one map: `F(x,y)=(x²,y)` with a canonical square-root witness when one exists.
3. Generic random MQ system with public coefficients.
4. Dynamics-derived coupled map, only after faithful encoding is established.

## Algebraic analysis

For each instance record:

- variables and equations;
- formal degree and degree after reduction modulo `x_i^q-x_i`;
- number of nonzero terms;
- algebraic dependencies and rank;
- solution count;
- degree growth under iteration;
- whether the system is triangular, sparse, structured MQ, or generic MQ.

Formal polynomial expressions and polynomial functions over `F_q` will remain
distinct. Relations `x_i^q=x_i` are used only when explicitly analysing the
finite-field function.

## Attack methodology

Small instances: exhaustive search, predecessor enumeration, and Buchberger
Groebner bases. Larger instances: linearization/XL where applicable, hybrid
guessing, SAT/SMT only for a justified encoding, and structured elimination.
Each attack reports success probability, time, memory, equation evaluations,
and whether it found an original or merely valid preimage. Failure of a solver
will never be treated as hardness evidence.

## Security parameter and scaling

The manifest will define `lambda` and specify scaling of `q`, `n`, `m`, `T`,
degree, term count, and coefficient bit length. It will record:

```text
input_bits, output_bits, public_parameter_bits,
forward_time(lambda), forward_memory(lambda), precision (none for F_q),
sequential_cost, expanded-equation cost
```

Enumeration is reported as exponential in `lambda` when `q` is binary encoded.
Output size must remain polynomial in `lambda`.

## Initial conclusion

The worked coupled example reduces to a quadratic equation and is analytically
invertible. Generic MQ baselines are known mathematical structures and must be
reported as such. The initial implementation found the coupled example
many-to-one with 15 outputs from 25 inputs over F5; the maximum preimage count
was 2 and exhaustive any-preimage recovery succeeded. Generic quadratic and
cubic controls were also exhaustively searchable at this size. Results are in
`data/stage8a.json`; no hardness conclusion follows from these small instances.
