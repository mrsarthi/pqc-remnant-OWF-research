#!/usr/bin/env python3
"""Verify the exact block-sum Four-Russians decomposition for one F_A step.

For the base map, G^-1(x) is a bit vector u and F_A(x)=-A u mod q.
Partition u into blocks of b bits and precompute each block's contribution
vector. The output is the modular sum of those contribution vectors.
This is a one-step lookup optimization; it does not give an iteration shortcut.
"""
from __future__ import annotations
import argparse, json, random, math
from pathlib import Path


def run(n: int, ell: int, b: int, seed: int) -> dict:
    q = 1 << ell
    k = n * ell
    rng = random.Random(seed)
    A = [[rng.randrange(q) for _ in range(k)] for _ in range(n)]
    blocks = [(start, min(start+b, k)) for start in range(0,k,b)]
    tables=[]
    for lo,hi in blocks:
        tab=[]
        for pattern in range(1 << (hi-lo)):
            vec=[]
            for i in range(n):
                total=0
                for local,j in enumerate(range(lo,hi)):
                    total += A[i][j] * ((pattern >> local) & 1)
                vec.append((-total) % q)
            tab.append(vec)
        tables.append(tab)

    exact=True
    for x in range(1 << k):
        got=[0]*n
        for (lo,hi),tab in zip(blocks,tables):
            pattern=0
            for local,j in enumerate(range(lo,hi)):
                pattern |= ((x>>j)&1)<<local
            vec=tab[pattern]
            for i in range(n):
                got[i]=(got[i]+vec[i])%q
        expected=[]
        for i in range(n):
            total=sum(A[i][j]*((x>>j)&1) for j in range(k))
            expected.append((-total)%q)
        if got != expected:
            exact=False
            break

    table_entries=sum(len(t) for t in tables)
    value_bits=n*ell
    stored_bits=table_entries*value_bits
    full_truth_table_bits=(1<<k)*k
    return {
        "parameters":{"n":n,"ell":ell,"q":q,"k_bits":k,"block_bits_b":b,"seed":seed},
        "block_ranges":[list(x) for x in blocks],
        "tables_entries_per_block":[len(t) for t in tables],
        "table_entry_bits":value_bits,
        "total_table_entries":table_entries,
        "stored_table_bits":stored_bits,
        "full_map_truth_table_bits":full_truth_table_bits,
        "memory_ratio_block_table_over_full_truth_table":stored_bits/full_truth_table_bits,
        "all_inputs_recombined_exactly":exact,
        "interpretation":"Exact additive block decomposition of one application F_A only. It does not provide F_A^2 or F_A^T without applying the map again."
    }


def main():
    p=argparse.ArgumentParser(); p.add_argument('--n',type=int,default=4); p.add_argument('--ell',type=int,default=3); p.add_argument('--block-bits',type=int,default=3); p.add_argument('--seed',type=int,default=284224); p.add_argument('--out',type=Path,default=Path('four_russians_results.json'))
    a=p.parse_args(); r=run(a.n,a.ell,a.block_bits,a.seed); a.out.write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8'); print(json.dumps(r,indent=2))
if __name__=='__main__':main()
