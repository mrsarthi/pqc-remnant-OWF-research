#!/usr/bin/env python3
"""Structural diagnostics for the cyclic-start regular hypergraph switch chain.

This is a mixing diagnostic only: short-cycle statistics can reveal persistence
of the cyclic seed, but their stabilization does not prove rapid mixing or
uniform sampling.
"""
from __future__ import annotations
import argparse, csv, random
from collections import Counter
from pathlib import Path
from planted_balanced_k2k import cyclic_regular_edges, local_hyperedge_switch


def stats(N: int, edges: list[tuple[int, ...]]) -> dict:
    co = Counter()
    for e in edges:
        for i, a in enumerate(e):
            for b in e[i+1:]:
                if a > b: a, b = b, a
                co[(a,b)] += 1
    c4 = sum(v*(v-1)//2 for v in co.values())
    hist = Counter(co.values())
    parent = list(range(2*N))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    def union(a,b):
        a,b=find(a),find(b)
        if a != b: parent[b]=a
    for ei,e in enumerate(edges):
        f=N+ei
        for v in e: union(v,f)
    components = len({find(i) for i in range(2*N)})
    return {
        'four_cycles': c4,
        'variable_pairs_codegree_ge2': sum(v>=2 for v in co.values()),
        'max_pair_codegree': max(co.values(), default=0),
        'distinct_variable_pairs': len(co),
        'components': components,
    }


def run_case(n: int, q: int, seed: int, multipliers: list[int]) -> list[dict]:
    N=n//2
    rng=random.Random(seed)
    edges=cyclic_regular_edges(N,q)
    rows=[]
    current_attempts=0
    successful=0
    previous=0
    for mult in multipliers:
        target_attempts=mult*N
        while current_attempts < target_attempts:
            if local_hyperedge_switch(edges,rng): successful += 1
            current_attempts += 1
        row={'n_total':n,'N_per_colour':N,'q':q,'seed':seed,
             'attempts_per_class_edge':mult,'attempts':current_attempts,
             'successful_switches':successful,'rejected_proposals':current_attempts-successful}
        row.update(stats(N,edges))
        rows.append(row)
    return rows


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--output',default='data/6in12_switch_mixing_diagnostics.csv')
    p.add_argument('--cases',default='48:6:61001,48:6:61002,48:6:61003,48:6:61004,48:6:61005,48:6:61006,48:6:61007,48:6:61008,84:6:84001,84:6:84002,84:6:84003,84:6:84004')
    p.add_argument('--multipliers',default='0,1,10,100,500,1000')
    a=p.parse_args()
    multipliers=[int(x) for x in a.multipliers.split(',')]
    rows=[]
    path=Path(a.output); path.parent.mkdir(parents=True,exist_ok=True)
    for item in a.cases.split(','):
        n,q,seed=map(int,item.split(':'))
        batch=run_case(n,q,seed,multipliers)
        rows.extend(batch)
        print({'n':n,'q':q,'seed':seed,'trajectory':[(r['attempts_per_class_edge'],r['four_cycles'],r['components']) for r in batch]},flush=True)
        with path.open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)

if __name__=='__main__': main()
