#!/usr/bin/env python3
"""Exact finite-domain test of a partial-sum + carry redundant lift.

F_A(x) = -A G^{-1}(x) mod q, q=2**ell, k=n*ell.
For each output row r, store all partial sums S[r,j] and the carry-in bits
for every conditional-constant addition S[r,j+1] = S[r,j] + b_j*(-A[r,j]).
The script validates endpoint correctness, local carry recurrence, and exact
closure of the lifted state. It does NOT synthesize a quantum cascade.
"""
from __future__ import annotations
import argparse, json, random
from pathlib import Path
from typing import Tuple

Vec = Tuple[int, ...]
Matrix = Tuple[Tuple[int, ...], ...]


def bits_of(x: Vec, ell: int) -> Tuple[int, ...]:
    return tuple((v >> i) & 1 for v in x for i in range(ell))


def add_conditional_with_carries(s: int, b: int, c: int, ell: int):
    """Compute s+b*c mod 2**ell and return carry-ins C_1..C_(ell-1)."""
    carry = 0
    out = 0
    carry_ins = []
    for i in range(ell):
        si = (s >> i) & 1
        ti = b & ((c >> i) & 1)
        pi = si ^ ti
        gi = si & ti
        if i > 0:
            carry_ins.append(carry)
        carry_next = gi ^ (pi & carry)
        sum_i = pi ^ carry
        out |= sum_i << i
        carry = carry_next
    return out, tuple(carry_ins)


def F(x: Vec, A: Matrix, q: int, ell: int) -> Vec:
    b = bits_of(x, ell)
    n, k = len(x), len(x) * ell
    return tuple((-sum(A[r][j] * b[j] for j in range(k))) % q for r in range(n))


def lift(x: Vec, A: Matrix, q: int, ell: int):
    b = bits_of(x, ell)
    n, k = len(x), len(x) * ell
    all_sums = []
    all_carries = []
    for r in range(n):
        sums = [0]
        carries = []
        for j in range(k):
            c = (-A[r][j]) % q
            nxt, cin = add_conditional_with_carries(sums[-1], b[j], c, ell)
            sums.append(nxt)
            carries.append(cin)
        all_sums.append(tuple(sums))
        all_carries.append(tuple(carries))
    return tuple(x), tuple(all_sums), tuple(all_carries)


def lift_bits(n: int, ell: int) -> int:
    k = n * ell
    x_bits = k
    sum_bits = n * (k + 1) * ell
    carry_bits = n * k * (ell - 1)  # C_0=0 and final overflow are not stored
    return x_bits + sum_bits + carry_bits


def check_case(n: int, ell: int, instances: int, seed_base: int) -> dict:
    q, k = 1 << ell, n * ell
    domain = q ** n
    rows = []
    for inst in range(instances):
        rng = random.Random(seed_base + inst)
        A = tuple(tuple(rng.randrange(q) for _ in range(k)) for _ in range(n))
        seen = set()
        endpoint_ok = closure_ok = projection_ok = local_steps = local_ok = 0
        for idx in range(domain):
            tmp = idx
            vals = []
            for _ in range(n):
                vals.append(tmp % q)
                tmp //= q
            x = tuple(vals)
            Lx = lift(x, A, q, ell)
            if Lx in seen:
                raise AssertionError("Lift is not injective on tested domain")
            seen.add(Lx)
            fx = F(x, A, q, ell)
            sums = Lx[1]
            carries = Lx[2]
            b = bits_of(x, ell)
            # Verify each local tile: (partial sum bit, b_j, carry-in)
            # generates the next partial-sum bit and next carry.
            for r in range(n):
                for j in range(k):
                    c = (-A[r][j]) % q
                    got, cin = add_conditional_with_carries(sums[r][j], b[j], c, ell)
                    local_steps += 1
                    if got == sums[r][j + 1] and cin == carries[r][j]:
                        local_ok += 1
            if tuple(sums[r][-1] for r in range(n)) == fx:
                endpoint_ok += 1
            # The lift of the next state is recoverable from the current lift
            # by reading the endpoint vector and applying the same recurrence.
            x_next_from_lift = tuple(sums[r][-1] for r in range(n))
            if lift(x_next_from_lift, A, q, ell) == lift(fx, A, q, ell):
                closure_ok += 1
            if Lx[0] == x:
                projection_ok += 1
        rows.append({
            "instance": inst, "seed": seed_base + inst,
            "states_checked": domain, "unique_lifts": len(seen),
            "endpoint_matches": endpoint_ok, "closure_matches": closure_ok,
            "source_projection_matches": projection_ok,
            "local_add_stages": local_steps, "local_add_matches": local_ok,
        })
    return {
        "parameters": {"n": n, "ell": ell, "q": q, "k": k,
                       "instances": instances, "state_space": domain,
                       "seed_base": seed_base},
        "lift_bit_count": lift_bits(n, ell),
        "lift_size_formula": "k + n*(k+1)*ell + n*k*(ell-1) = 2*k^2 + 2*k - n*k",
        "rows": rows,
        "totals": {
            "states_checked": sum(r["states_checked"] for r in rows),
            "endpoint_matches": sum(r["endpoint_matches"] for r in rows),
            "closure_matches": sum(r["closure_matches"] for r in rows),
            "local_add_stages": sum(r["local_add_stages"] for r in rows),
            "local_add_matches": sum(r["local_add_matches"] for r in rows),
        },
    }


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--cases", default="2,2,10;3,2,10;2,3,10")
    ap.add_argument("--seed-base", type=int, default=20261224)
    ap.add_argument("--out", type=Path, default=Path("partial_sum_carry_lift_results.json"))
    args=ap.parse_args()
    all_results=[]
    for i, spec in enumerate(args.cases.split(";")):
        n,ell,inst=map(int,spec.split(","))
        all_results.append(check_case(n,ell,inst,args.seed_base+1000*i))
    out={
        "title":"Partial-sum/carry redundant lift exactness campaign",
        "classification":"exhaustive finite-domain arithmetic verification; not a quantum-circuit or security proof",
        "definition":"Lambda_A(x) = (x, all S[r,j], all carry-in bits for each conditional-add stage)",
        "local_rule":{
            "c":"-A[r,j] mod 2**ell",
            "t_i":"b_j AND bit_i(c)",
            "p_i":"s_i XOR t_i",
            "g_i":"s_i AND t_i",
            "carry_0":"0",
            "carry_(i+1)":"g_i XOR (p_i AND carry_i)",
            "sum_i":"p_i XOR carry_i",
            "word_update":"S[r,j+1] = S[r,j] + b_j*c mod 2**ell"
        },
        "results":all_results,
        "limitations":[
            "Including x makes the lift injective by construction; injectivity is not a hardness result.",
            "Exact closure means the next canonical lift can be recomputed from the endpoint; it does not imply a lower-depth transition.",
            "Each local arithmetic tile has two outputs: next partial-sum bit and next carry bit.",
            "The input bit b_j is shared across all output rows and all accumulator bit positions; its fanout/routing must be counted.",
            "The 2026 d-dimensional cascade extension is stated as an exercise, not a proved theorem in the cited paper.",
            "No fixed-dimensional cascade embedding or o(T)-depth algorithm is established."
        ]
    }
    args.out.write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
    print(json.dumps([{"n":r["parameters"]["n"],"ell":r["parameters"]["ell"],
                       "instances":r["parameters"]["instances"],"states":r["totals"]["states_checked"],
                       "closure":r["totals"]["closure_matches"],"local_adds":r["totals"]["local_add_stages"],
                       "local_add_matches":r["totals"]["local_add_matches"],"lift_bits":r["lift_bit_count"]}
                      for r in all_results],indent=2))

if __name__ == "__main__":
    main()
