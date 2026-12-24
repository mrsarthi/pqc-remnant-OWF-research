#!/usr/bin/env python3
"""Uniform-by-rejection sampler for balanced planted regular R-in-K CSPs.

Here K=2q and R=q. The planted set S has n/2 vertices. Every hyperedge
contains q vertices from S and q from its complement. Each variable has fixed
degree L; the number of hyperedges is m=(n/2)*L/q = n*L/K.

For each colour class independently, generate a labelled (L,q)-biregular
incidence graph by the configuration model and reject any sample with a
repeated variable/constraint incidence. Repeated scopes on distinct labelled
constraint nodes are allowed. A uniformly random permutation of distinguishable
variable stubs induces a uniform configuration; conditioned on simplicity,
every labelled simple biregular incidence graph has the same number
(L!)^N (q!)^M of stub realizations.
This therefore samples uniformly from the simple labelled regular incidence
graphs for each colour class. Two independent sides are paired by constraint
index, then all vertices are randomly relabelled.

This distribution is substantially better specified than the earlier
cyclic-start switch chain. The exact correspondence to any particular planted
factor-graph ensemble must still be checked against that ensemble's treatment
of multiple constraints and labels.
"""
from __future__ import annotations
import argparse, csv, json, random, time
from pathlib import Path


def sample_simple_biregular(N: int, M: int, L: int, q: int, rng: random.Random,
                            max_attempts: int = 1_000_000):
    if N * L != M * q:
        raise ValueError('degree totals do not match')
    var_stubs = [v for v in range(N) for _ in range(L)]
    for attempt in range(1, max_attempts + 1):
        perm = var_stubs.copy()
        rng.shuffle(perm)
        edges=[]
        simple=True
        for j in range(M):
            edge=tuple(sorted(perm[j*q:(j+1)*q]))
            if len(set(edge)) != q:
                simple=False
                break
            edges.append(edge)
        if not simple:
            continue
        return edges, attempt
    raise RuntimeError(f'Could not sample a simple biregular graph in {max_attempts} attempts')


def generate_instance(n: int, K: int, degree: int, seed: int, max_attempts: int = 1_000_000):
    if n % 2 or K % 2:
        raise ValueError('n and K must be even')
    q=K//2
    N=n//2
    if (N*degree) % q:
        raise ValueError('n, K and degree must make m=(n/2)*degree/q integral')
    M=N*degree//q
    if N < q or M < 1:
        raise ValueError('dimensions too small')
    rng=random.Random(seed)
    left, attempts_left = sample_simple_biregular(N,M,degree,q,rng,max_attempts)
    right, attempts_right = sample_simple_biregular(N,M,degree,q,rng,max_attempts)
    # Pair labelled factor nodes. Independent uniform labelled sides imply a
    # uniform pairing up to relabelling of the constraint nodes.
    perm=list(range(n)); rng.shuffle(perm)
    planted={perm[i] for i in range(N)}
    edges=[]
    for a,b in zip(left,right):
        edge=tuple(sorted([perm[v] for v in a]+[perm[N+v] for v in b]))
        edges.append(edge)
    deg=[0]*n
    for e in edges:
        if len(e)!=K or sum(v in planted for v in e)!=q:
            raise AssertionError('planted predicate violated')
        for v in e: deg[v]+=1
    if any(d!=degree for d in deg):
        raise AssertionError('regular degree violated')
    return edges, planted, {
        'n':n,'K':K,'R':q,'degree':degree,'m_edges':M,'seed':seed,
        'left_configuration_attempts':attempts_left,
        'right_configuration_attempts':attempts_right,
        'sampler':'configuration model; rejection conditioned only on simple incidence graphs; repeated scopes allowed; paired independent sides'
    }


def solve_milp(n: int, K: int, degree: int, seed: int, time_limit: float):
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, milp
    from scipy.sparse import coo_matrix
    edges, planted, meta=generate_instance(n,K,degree,seed)
    R=K//2
    rr=[];cc=[];dd=[]
    for j,e in enumerate(edges):
        for v in e:
            rr.append(j); cc.append(v); dd.append(1.0)
    A=coo_matrix((dd,(rr,cc)),shape=(len(edges),n)).tocsr()
    cons=LinearConstraint(A,np.full(len(edges),R),np.full(len(edges),R))
    t0=time.perf_counter()
    res=milp(c=np.zeros(n),integrality=np.ones(n,dtype=np.int8),
             bounds=Bounds(np.zeros(n),np.ones(n)),constraints=cons,
             options={'time_limit':float(time_limit),'mip_rel_gap':0.0})
    elapsed=time.perf_counter()-t0
    valid=False; sol=None; pair=False; distance=None
    if res.x is not None:
        z=np.rint(res.x).astype(int)
        valid=bool(np.all((z==0)|(z==1)) and all(sum(z[v] for v in e)==R for e in edges))
        if valid:
            got=set(np.flatnonzero(z)); sol=','.join(map(str,sorted(got)))
            pair=got==planted or got==(set(range(n))-planted)
            distance=len(got.symmetric_difference(planted))
    row={**meta,'status':int(res.status),'message':str(res.message),
         'valid_solution':valid,'solution_is_planted_pair':pair,
         'solution_hamming_distance_from_plant':distance,
         'elapsed_seconds':round(elapsed,6),
         'mip_node_count':None if getattr(res,'mip_node_count',None) is None else int(res.mip_node_count),
         'solution':sol,'planted':','.join(map(str,sorted(planted))),
         'edges':';'.join(','.join(map(str,e)) for e in edges)}
    return row


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--K',type=int,default=12)
    p.add_argument('--degree',type=int,default=5)
    p.add_argument('--sizes',default='36,48,60,72,84,96,120')
    p.add_argument('--trials',type=int,default=2)
    p.add_argument('--seed-base',type=int,default=2026122100)
    p.add_argument('--time-limit',type=float,default=10)
    p.add_argument('--output',default='data/uniform_regular_6in12_L5_milp.csv')
    a=p.parse_args(); rows=[]
    for n in map(int,a.sizes.split(',')):
        for t in range(a.trials):
            seed=a.seed_base+n*10+t
            print(f'generating/attacking n={n}, L={a.degree}, seed={seed}',flush=True)
            row=solve_milp(n,a.K,a.degree,seed,a.time_limit)
            rows.append(row)
            print({k:row.get(k) for k in ('n','degree','seed','left_configuration_attempts','right_configuration_attempts','status','valid_solution','solution_is_planted_pair','solution_hamming_distance_from_plant','elapsed_seconds','mip_node_count')},flush=True)
            path=Path(a.output); path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('w',newline='',encoding='utf-8') as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
    summ={'family':'balanced planted regular 6-in-12 CSP','variable_degree':a.degree,
          'rows':len(rows),'warning':'Finite solver benchmark; a timeout is not a hardness proof.'}
    Path(a.output).with_suffix('.summary.json').write_text(json.dumps(summ,indent=2),encoding='utf-8')

if __name__=='__main__': main()
