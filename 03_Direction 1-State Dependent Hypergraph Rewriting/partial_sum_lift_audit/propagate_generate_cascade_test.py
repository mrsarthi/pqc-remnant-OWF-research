#!/usr/bin/env python3
"""Exhaustive/random verifier for the propagate-generate carry cascade.

For addition S + b*C mod 2**ell, with b in {0,1} and C public:
  t_i = b * C_i
  p_i = s_i XOR t_i
  g_i = s_i AND t_i
  c_{i+1} = g_i XOR (p_i AND c_i)
  s'_i = p_i XOR c_i, with c_0=0.

The carry recurrence is implemented as a cascade of Toffoli gates:
  z_i starts as g_i, then z_i ^= p_i AND z_{i-1}.
Each z_i is a distinct target and becomes the primary carry control
for the next stage. After the carry chain, its carry wires are reused to
store sum bits by one parallel CNOT layer. The script also simulates the
full clean reversible computation, including uncomputation of all work.

No quantum simulator is used: equality on every computational-basis
input establishes equality of these reversible classical gate networks.
"""
from __future__ import annotations

import argparse
import json
import random
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Tuple


@dataclass
class WidthResult:
    ell: int
    modulus: int
    exhaustive: bool
    cases_checked: int
    formula_failures: int
    clean_circuit_failures: int
    cascade_targets: int
    side_controls_per_stage: int
    max_controls_per_cascade_gate: int
    generic_add_cases_checked: int
    generic_add_failures: int


def formula_add(s: int, cword: int, b: int, ell: int) -> Tuple[int, List[int], List[int]]:
    """Return sum, p bits, and carry-out z bits using propagate/generate."""
    p: List[int] = []
    g: List[int] = []
    for i in range(ell):
        si = (s >> i) & 1
        ai = (cword >> i) & 1
        ti = ai & b
        p.append(si ^ ti)
        g.append(si & ti)

    z = g.copy()  # z[i] is carry out of bit i.
    for i in range(1, ell):
        z[i] ^= p[i] & z[i - 1]

    out = 0
    for i in range(ell):
        carry_in = 0 if i == 0 else z[i - 1]
        out |= (p[i] ^ carry_in) << i
    return out, p, z


def clean_reversible_simulation(s: int, cword: int, b: int, ell: int) -> Tuple[int, bool]:
    """Simulate a clean reversible basis-state circuit.

    Registers: original s,b; t,p,z work arrays; out output array.
    The original inputs are never modified. Work arrays must return to 0.
    """
    t = [0] * ell
    p = [0] * ell
    z = [0] * ell
    out = [0] * ell

    # Prepare t_i = a_i*b, p_i = s_i XOR t_i, z_i = g_i = s_i*t_i.
    for i in range(ell):
        si = (s >> i) & 1
        ai = (cword >> i) & 1
        if ai:
            t[i] ^= b                       # CNOT b -> t_i
        p[i] ^= si                          # CNOT s_i -> p_i
    for i in range(ell):
        ai = (cword >> i) & 1
        si = (s >> i) & 1
        if ai:
            p[i] ^= t[i]                    # CNOT t_i -> p_i
            z[i] ^= (si & t[i])             # Toffoli(s_i,t_i; z_i)

    # Carry cascade: stage i has target z_i and controls z_(i-1), p_i.
    for i in range(1, ell):
        z[i] ^= (p[i] & z[i - 1])            # Toffoli(p_i,z_(i-1); z_i)

    # Reuse the carry targets as sum wires. For i>=1, z[i-1] is c_i;
    # CNOT p_i into it changes it to s'_i = p_i XOR c_i. The p_0 wire
    # already equals s'_0 because c_0=0.
    for i in range(1, ell):
        z[i - 1] ^= p[i]                    # CNOT p_i -> z_(i-1)

    # Copy the sum word to a clean output register in one disjoint layer.
    out[0] ^= p[0]
    for i in range(1, ell):
        out[i] ^= z[i - 1]

    # Restore carry wires, reverse the carry cascade, then uncompute g,p,t.
    for i in range(1, ell):
        z[i - 1] ^= p[i]                    # inverse sum-wire reuse CNOT
    for i in range(ell - 1, 0, -1):
        z[i] ^= (p[i] & z[i - 1])            # inverse Toffoli
    for i in range(ell):
        ai = (cword >> i) & 1
        si = (s >> i) & 1
        if ai:
            z[i] ^= (si & t[i])              # uncompute g_i
            p[i] ^= t[i]                     # uncompute t contribution to p_i
    for i in range(ell):
        si = (s >> i) & 1
        p[i] ^= si                           # uncompute copied s_i
        ai = (cword >> i) & 1
        if ai:
            t[i] ^= b                        # uncompute copied b

    out_word = sum(bit << i for i, bit in enumerate(out))
    clean = all(v == 0 for arr in (t, p, z) for v in arr)
    # Original s and b are represented by untouched function arguments.
    return out_word, clean


def clean_reversible_generic_add(s: int, y: int, ell: int) -> Tuple[int, bool]:
    """Clean reversible circuit for two fully variable ell-bit operands.

    It uses p_i = s_i XOR y_i and g_i = s_i AND y_i, then the same
    Toffoli carry cascade. Both input words are preserved.
    """
    p = [0] * ell
    z = [0] * ell
    out = [0] * ell

    # Prepare propagate and generate into clean work registers.
    for i in range(ell):
        si = (s >> i) & 1
        yi = (y >> i) & 1
        p[i] ^= si                         # CNOT s_i -> p_i
        p[i] ^= yi                         # CNOT y_i -> p_i
        z[i] ^= (si & yi)                  # Toffoli(s_i,y_i; z_i)

    # Carry cascade: z_i ^= p_i AND z_(i-1).
    for i in range(1, ell):
        z[i] ^= (p[i] & z[i - 1])

    # Reuse the carry wires to store the sum bits.
    for i in range(1, ell):
        z[i - 1] ^= p[i]

    out[0] ^= p[0]
    for i in range(1, ell):
        out[i] ^= z[i - 1]

    # Uncompute sum-wire reuse, carry cascade, and p/g preparation.
    for i in range(1, ell):
        z[i - 1] ^= p[i]
    for i in range(ell - 1, 0, -1):
        z[i] ^= (p[i] & z[i - 1])
    for i in range(ell):
        si = (s >> i) & 1
        yi = (y >> i) & 1
        z[i] ^= (si & yi)
        p[i] ^= yi
        p[i] ^= si

    out_word = sum(bit << i for i, bit in enumerate(out))
    clean = all(v == 0 for arr in (p, z) for v in arr)
    return out_word, clean


def run_width(ell: int, exhaustive: bool, random_cases: int, rng: random.Random) -> WidthResult:
    q = 1 << ell
    cases = 0
    formula_failures = 0
    clean_failures = 0
    generic_cases = 0
    generic_failures = 0

    if exhaustive:
        test_inputs = ((s, cword, b) for s in range(q) for cword in range(q) for b in (0, 1))
    else:
        test_inputs = ((rng.randrange(q), rng.randrange(q), rng.randrange(2)) for _ in range(random_cases))

    for s, cword, b in test_inputs:
        cases += 1
        got, p, z = formula_add(s, cword, b, ell)
        want = (s + b * cword) % q
        if got != want:
            formula_failures += 1
        got_clean, ancillas_clean = clean_reversible_simulation(s, cword, b, ell)
        if got_clean != want or not ancillas_clean:
            clean_failures += 1

    # Separate generic-adder test: both operands are variable inputs.
    if exhaustive:
        generic_inputs = ((s, y) for s in range(q) for y in range(q))
    else:
        generic_inputs = ((rng.randrange(q), rng.randrange(q)) for _ in range(random_cases))
    for s, y in generic_inputs:
        generic_cases += 1
        got, clean = clean_reversible_generic_add(s, y, ell)
        if got != ((s + y) % q) or not clean:
            generic_failures += 1

    return WidthResult(
        ell=ell,
        modulus=q,
        exhaustive=exhaustive,
        cases_checked=cases,
        formula_failures=formula_failures,
        clean_circuit_failures=clean_failures,
        cascade_targets=max(0, ell - 1),
        side_controls_per_stage=1,
        max_controls_per_cascade_gate=2,
        generic_add_cases_checked=generic_cases,
        generic_add_failures=generic_failures,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--exhaustive-max-ell", type=int, default=8)
    parser.add_argument("--random-widths", default="9,16,32,64")
    parser.add_argument("--random-cases", type=int, default=20000)
    parser.add_argument("--seed", type=int, default=20261224)
    parser.add_argument("--out", default="propagate_generate_cascade_results.json")
    args = parser.parse_args()

    if args.exhaustive_max_ell < 1:
        raise SystemExit("--exhaustive-max-ell must be >= 1")
    widths = list(range(1, args.exhaustive_max_ell + 1))
    if args.random_widths.strip():
        widths.extend(int(v.strip()) for v in args.random_widths.split(",") if v.strip())
    if any(w < 1 for w in widths):
        raise SystemExit("all widths must be >= 1")

    rng = random.Random(args.seed)
    results = []
    for ell in widths:
        exhaustive = ell <= args.exhaustive_max_ell
        result = run_width(ell, exhaustive, args.random_cases, rng)
        results.append(asdict(result))

    payload: Dict[str, object] = {
        "test": "propagate_generate_carry_cascade",
        "seed": args.seed,
        "exhaustive_max_ell": args.exhaustive_max_ell,
        "random_cases_per_width": args.random_cases,
        "total_cases_checked": sum(r["cases_checked"] for r in results),
        "total_formula_failures": sum(r["formula_failures"] for r in results),
        "total_clean_circuit_failures": sum(r["clean_circuit_failures"] for r in results),
        "total_generic_add_cases_checked": sum(r["generic_add_cases_checked"] for r in results),
        "total_generic_add_failures": sum(r["generic_add_failures"] for r in results),
        "interpretation": (
            "Exact finite-domain checks of the arithmetic identity and a clean reversible "
            "CNOT/Toffoli basis-state circuit. This is not a quantum circuit simulation, "
            "depth benchmark, or security result."
        ),
        "cascade_shape": {
            "target_sequence": "z_1,...,z_(ell-1)",
            "stage_i_gate": "Toffoli controls=(z_(i-1),p_i), target=z_i",
            "side_controls_per_stage": 1,
            "main_control": "previous carry target z_(i-1)",
            "distinct_targets": True,
        },
        "results": results,
    }
    out = Path(args.out)
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: payload[k] for k in (
        "total_cases_checked", "total_formula_failures", "total_clean_circuit_failures",
        "total_generic_add_cases_checked", "total_generic_add_failures", "cascade_shape"
    )}, indent=2))
    print(f"Wrote {out.resolve()}")


if __name__ == "__main__":
    main()
