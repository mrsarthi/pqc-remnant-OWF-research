#!/usr/bin/env python3
"""Exact finite-domain test of a partial-sum redundant lift for F_A.

Target: F_A(x) = -A G^{-1}(x) mod q, q=2**ell.
This checks algebraic correctness and exact closure of the lift. It does NOT
synthesize a quantum circuit or prove a cascade embedding / depth advantage.
"""
from __future__ import annotations
import argparse, json, random
from pathlib import Path
from typing import List, Tuple

Vec = Tuple[int, ...]
Matrix = Tuple[Tuple[int, ...], ...]


def bits_of(x: Vec, ell: int) -> Tuple[int, ...]:
    return tuple((v >> i) & 1 for v in x for i in range(ell))


def F(x: Vec, A: Matrix, q: int, ell: int) -> Vec:
    b = bits_of(x, ell)
    n = len(x)
    k = n * ell
    return tuple((-sum(A[r][j] * b[j] for j in range(k))) % q for r in range(n))


def conditional_add_local(s: int, b: int, c: int, ell: int) -> int:
    """Return s + b*c mod 2**ell using bit-local carry recurrence."""
    carry = 0
    out = 0
    for i in range(ell):
        si = (s >> i) & 1
        ti = b & ((c >> i) & 1)
        pi = si ^ ti
        gi = si & ti
        carry_next = gi ^ (pi & carry)
        sum_i = pi ^ carry
        out |= (sum_i << i)
        carry = carry_next
    return out


def prefix_sums(x: Vec, A: Matrix, q: int, ell: int) -> Tuple[Tuple[int, ...], ...]:
    b = bits_of(x, ell)
    n = len(x)
    k = n * ell
    rows = []
    for r in range(n):
        s = [0]
        for j in range(k):
            s.append((s[-1] - A[r][j] * b[j]) % q)
        rows.append(tuple(s))
    return tuple(rows)


def lift(x: Vec, A: Matrix, q: int, ell: int):
    return (tuple(x), prefix_sums(x, A, q, ell))


def lift_bit_count(n: int, ell: int) -> int:
    k = n * ell
    # x (k bits) + n*(k+1) prefix words of ell bits
    return k + n * (k + 1) * ell


def check_case(n: int, ell: int, instances: int, seed_base: int) -> dict:
    q = 1 << ell
    k = n * ell
    domain = q ** n
    rows_out = []
    total_states = 0
    for inst in range(instances):
        rng = random.Random(seed_base + inst)
        A = tuple(tuple(rng.randrange(q) for _ in range(k)) for _ in range(n))
        seen = set()
        checked = 0
        endpoint_ok = 0
        closure_ok = 0
        recovery_ok = 0
        local_add_stages = 0
        local_add_ok = 0
        # Exhaustively enumerate x in Z_q^n.
        for idx in range(domain):
            tmp = idx
            vals = []
            for _ in range(n):
                vals.append(tmp % q)
                tmp //= q
            x = tuple(vals)
            Lx = lift(x, A, q, ell)
            if Lx in seen:
                raise AssertionError("lift collision despite including x")
            seen.add(Lx)
            fx = F(x, A, q, ell)
            pref = Lx[1]
            bvec = bits_of(x, ell)
            for r in range(n):
                for j in range(k):
                    got = conditional_add_local(pref[r][j], bvec[j], (-A[r][j]) % q, ell)
                    local_add_stages += 1
                    if got == pref[r][j + 1]:
                        local_add_ok += 1
            if tuple(pref[r][-1] for r in range(n)) == fx:
                endpoint_ok += 1
            # Reconstruct next lift using ONLY the current lifted state:
            # x' is read from current prefix endpoints, then its prefixes are
            # computed by the exact recurrence.
            x_next_from_lift = tuple(pref[r][-1] for r in range(n))
            Lnext_from_lift = lift(x_next_from_lift, A, q, ell)
            if Lnext_from_lift == lift(fx, A, q, ell):
                closure_ok += 1
            # The x component is retained explicitly, so the lift projects
            # back exactly to its source state.
            if Lx[0] == x:
                recovery_ok += 1
            checked += 1
        total_states += checked
        rows_out.append({
            "instance": inst,
            "seed": seed_base + inst,
            "A": A,
            "states_checked": checked,
            "unique_lift_states": len(seen),
            "endpoint_matches": endpoint_ok,
            "closure_matches": closure_ok,
            "source_recovery_matches": recovery_ok,
            "local_conditional_add_stages": local_add_stages,
            "local_conditional_add_matches": local_add_ok,
        })
    return {
        "title": "Partial-sum redundant lift exactness test",
        "classification": "exact exhaustive algebraic sanity check; not a quantum circuit or security proof",
        "parameters": {"n": n, "ell": ell, "q": q, "k_bits": k,
                       "instances": instances, "seed_base": seed_base,
                       "state_space_per_instance": domain},
        "lift_definition": "Lambda_A(x) = (x, S[r,j] for r=0..n-1,j=0..k), S[r,0]=0, S[r,j+1]=S[r,j]-A[r,j]*bit_j(x) mod q",
        "lift_bit_count": lift_bit_count(n, ell),
        "closed_form_bit_count": "k + n*(k+1)*ell = k^2 + 2*k, where k=n*ell",
        "per_instance": rows_out,
        "totals": {"states_checked": total_states,
                   "endpoint_matches": sum(x["endpoint_matches"] for x in rows_out),
                   "closure_matches": sum(x["closure_matches"] for x in rows_out),
                   "source_recovery_matches": sum(x["source_recovery_matches"] for x in rows_out),
                   "local_conditional_add_stages": sum(x["local_conditional_add_stages"] for x in rows_out),
                   "local_conditional_add_matches": sum(x["local_conditional_add_matches"] for x in rows_out)},
        "limitations": [
            "The lift explicitly stores x, so injectivity is immediate and is not a hardness result.",
            "The closure check verifies the prefix-sum identity, not an optimized update circuit.",
            "The update still has to compute the next set of prefixes from the current endpoint bits.",
            "No mapping to the exact 2D or d-dimensional quantum-cascade definition is constructed here.",
            "No online o(T) depth algorithm or quantum lower bound is established."
        ]
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", default="2,2,10;3,2,10;2,3,10")
    ap.add_argument("--seed-base", type=int, default=20261224)
    ap.add_argument("--out", type=Path, default=Path("partial_sum_lift_results.json"))
    args = ap.parse_args()
    all_results = []
    for i, spec in enumerate(args.cases.split(";")):
        n, ell, inst = map(int, spec.split(","))
        all_results.append(check_case(n, ell, inst, args.seed_base + i * 1000))
    out = {"campaign": "partial-sum redundant lift", "results": all_results}
    args.out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(args.out),
        "cases": [{"n": r["parameters"]["n"], "ell": r["parameters"]["ell"],
                   "instances": r["parameters"]["instances"],
                   "states_checked": r["totals"]["states_checked"],
                   "endpoint_matches": r["totals"]["endpoint_matches"],
                   "closure_matches": r["totals"]["closure_matches"],
                   "local_add_stages": r["totals"]["local_conditional_add_stages"],
                   "local_add_matches": r["totals"]["local_conditional_add_matches"],
                   "lift_bits": r["lift_bit_count"]} for r in all_results]
    }, indent=2))

if __name__ == "__main__":
    main()
