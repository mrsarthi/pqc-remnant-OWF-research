#!/usr/bin/env python3
"""Parity/nullspace attack on planted regular 2-in-4 hypergraph CSPs.

Every exact 2-in-4 solution z satisfies A z = 0 over GF(2), where A is the
hypergraph incidence matrix (each row has four ones). We row-reduce A over
GF(2), enumerate its nullspace, and retain vectors satisfying the original
integer constraints sum_{v in e} z_v = 2.

This is a concrete structural attack. Enumeration time is O(2^d * m), where
d = n - rank_GF2(A). We stop only after exhaustive enumeration so that the
solution count is known for the tested finite instance.
"""
from __future__ import annotations
import argparse, csv, json, random, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from planted_2in4 import generate_instance


def gf2_affine_basis(n: int, edges: list[tuple[int, ...]], parity: int = 0):
    """Return rank, one particular solution, and a basis of ker(A) over GF(2)
    for A z = parity * 1. Raises ValueError if the system is inconsistent.
    """
    rows = [sum(1 << v for v in e) | ((parity & 1) << n) for e in edges]
    pivots=[]
    r=0
    for col in range(n):
        pivot=next((i for i in range(r, len(rows)) if (rows[i] >> col) & 1), None)
        if pivot is None:
            continue
        rows[r], rows[pivot] = rows[pivot], rows[r]
        for i in range(len(rows)):
            if i != r and ((rows[i] >> col) & 1):
                rows[i] ^= rows[r]
        pivots.append(col)
        r += 1
        if r == len(rows):
            break
    coeff_mask=(1 << n)-1
    for row in rows[r:]:
        if (row & coeff_mask)==0 and ((row >> n) & 1):
            raise ValueError('inconsistent GF(2) affine system')
    pivot_set=set(pivots)
    free=[c for c in range(n) if c not in pivot_set]
    particular=0
    for row_index,pcol in enumerate(pivots):
        if (rows[row_index] >> n) & 1:
            particular |= 1 << pcol
    basis=[]
    for f in free:
        vec=1 << f
        for row_index,pcol in enumerate(pivots):
            if (rows[row_index] >> f) & 1:
                vec |= 1 << pcol
        basis.append(vec)
    return len(pivots), particular, basis


def gf2_nullspace_basis(n: int, edges: list[tuple[int, ...]]):
    rank, _, basis = gf2_affine_basis(n, edges, parity=0)
    return rank, basis


def exhaustive_nullspace_search(n: int, edges: list[tuple[int, ...]], basis: list[int], target: int = 2, offset: int = 0):
    d=len(basis)
    masks=[sum(1 << v for v in e) for e in edges]
    total=1 << d
    v=offset
    prev_gray=0
    solutions=[]
    t0=time.perf_counter()
    for i in range(total):
        gray=i ^ (i >> 1)
        if i:
            changed=(gray ^ prev_gray).bit_length()-1
            v ^= basis[changed]
        prev_gray=gray
        if all((v & mask).bit_count() == target for mask in masks):
            solutions.append(v)
    elapsed=time.perf_counter()-t0
    return solutions, elapsed, total


def bits_to_csv(v: int, n: int) -> str:
    return ",".join(str(i) for i in range(n) if (v >> i) & 1)


def run_case(n: int, degree: int, seed: int):
    edges, planted=generate_instance(n,degree,seed)
    t0=time.perf_counter()
    rank,basis=gf2_nullspace_basis(n,edges)
    elimination_seconds=time.perf_counter()-t0
    sols,enum_seconds,total=exhaustive_nullspace_search(n,edges,basis)
    planted_mask=sum(1 << v for v in planted)
    comp_mask=((1 << n)-1) ^ planted_mask
    return {
        'n':n,'degree':degree,'m_edges':len(edges),'seed':seed,
        'gf2_rank':rank,'nullity':len(basis),'nullspace_candidates':total,
        'solutions_found':len(sols),
        'all_solutions_are_planted_pair':set(sols)=={planted_mask,comp_mask},
        'planted_assignment_found':planted_mask in sols,
        'complement_found':comp_mask in sols,
        'elimination_seconds':round(elimination_seconds,6),
        'enumeration_seconds':round(enum_seconds,6),
        'total_seconds':round(elimination_seconds+enum_seconds,6),
        'solutions':';'.join(bits_to_csv(s,n) for s in sols),
        'planted':bits_to_csv(planted_mask,n),
        'edges':';'.join(','.join(map(str,e)) for e in edges),
    }


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--output',default='data/gf2_attack_results.csv')
    p.add_argument('--cases',default='32:3:3203,48:3:4803,64:3:6403,80:3:8003')
    a=p.parse_args()
    specs=[tuple(int(z) for z in item.split(':')) for item in a.cases.split(',')]
    rows=[]
    for n,d,s in specs:
        print(f'GF2 attack n={n}, degree={d}',flush=True)
        row=run_case(n,d,s); rows.append(row)
        print({k:row[k] for k in ('n','gf2_rank','nullity','nullspace_candidates','solutions_found','all_solutions_are_planted_pair','total_seconds')},flush=True)
        path=Path(a.output); path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
    summary={'attack':'GF(2) row reduction followed by exhaustive affine-coset enumeration and exact cardinality checking',
             'cases':[{k:r[k] for k in ('n','degree','seed','gf2_rank','nullity','nullspace_candidates','solutions_found','all_solutions_are_planted_pair','elimination_seconds','enumeration_seconds','total_seconds')} for r in rows],
             'complexity':'2^(n-rank_GF2(A)) candidates; solve A z = (R mod 2) * 1 first, then check exact cardinality; checking each candidate costs O(m).',
             'warning':'Finite-instance attack measurement only; not an asymptotic lower or upper bound for the best algorithm.'}
    Path(a.output).with_suffix('.summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')

if __name__=='__main__': main()
