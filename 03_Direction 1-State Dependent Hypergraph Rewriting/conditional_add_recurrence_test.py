#!/usr/bin/env python3
"""Verify a local bit-level recurrence for conditional modular addition.

For s' = s + b*c (mod 2^ell), where b is one bit and c is a public
constant, each bit uses t_i=b*c_i, p_i=s_i XOR t_i, g_i=s_i AND t_i,
carry_{i+1}=g_i XOR (p_i AND carry_i), and sum_i=p_i XOR carry_i.
This validates the arithmetic recurrence only; it does not construct a
quantum-cascade embedding.
"""
from __future__ import annotations
import json, random, argparse
from pathlib import Path


def add_via_local_recurrence(s: int, b: int, c: int, ell: int):
    p = []
    g = []
    t = []
    carry = [0] * (ell + 1)
    out = [0] * ell
    for i in range(ell):
        ci = (c >> i) & 1
        si = (s >> i) & 1
        ti = b & ci
        pi = si ^ ti
        gi = si & ti
        t.append(ti); p.append(pi); g.append(gi)
        carry[i + 1] = gi ^ (pi & carry[i])
        out[i] = pi ^ carry[i]
    y = sum(bit << i for i, bit in enumerate(out))
    expected = (s + (b * c)) & ((1 << ell) - 1)
    if y != expected:
        raise AssertionError((s,b,c,ell,y,expected,carry,p,g))
    return {"sum": y, "carry": carry, "p": p, "g": g, "t": t}


def run(max_ell=12, seed=20261224, random_per_width=10000):
    rows=[]
    for ell in range(1, max_ell+1):
        q=1<<ell
        checked=0
        if ell<=6:
            vals=((s,b,c) for s in range(q) for b in (0,1) for c in range(q))
            mode="exhaustive"
        else:
            rng=random.Random(seed+ell)
            vals=((rng.randrange(q),rng.randrange(2),rng.randrange(q)) for _ in range(random_per_width))
            mode="random"
        for s,b,c in vals:
            add_via_local_recurrence(s,b,c,ell)
            checked += 1
        rows.append({"ell":ell,"q":q,"mode":mode,"cases_checked":checked,"failures":0})
    return {
        "title":"Conditional modular-add local recurrence verification",
        "classification":"exact Boolean recurrence verification; not a quantum circuit synthesis or security proof",
        "recurrence":{
            "t_i":"b AND bit_i(c)",
            "p_i":"bit_i(s) XOR t_i",
            "g_i":"bit_i(s) AND t_i",
            "carry_0":"0",
            "carry_(i+1)":"g_i XOR (p_i AND carry_i)",
            "sum_i":"p_i XOR carry_i",
            "result":"s + b*c mod 2^ell"
        },
        "rows":rows,
        "limitations":[
            "This proves the recurrence computes conditional constant addition for tested widths and all exhaustive cases.",
            "The recurrence has two data outputs per bit position (sum and carry), which still must be embedded into single-target cascade cells.",
            "The control bit b is shared across all bit positions and must be routed/fanned out in a full embedding.",
            "No fixed-dimensional cascade construction is given here."
        ]
    }

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--max-ell',type=int,default=12); ap.add_argument('--random-per-width',type=int,default=10000); ap.add_argument('--out',type=Path,default=Path('conditional_add_results.json'))
    args=ap.parse_args(); res=run(args.max_ell,random_per_width=args.random_per_width); args.out.write_text(json.dumps(res,indent=2)+'\n')
    print(json.dumps(res['rows'],indent=2))
