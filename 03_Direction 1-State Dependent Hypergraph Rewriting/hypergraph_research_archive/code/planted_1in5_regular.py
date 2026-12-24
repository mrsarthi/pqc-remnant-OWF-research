#!/usr/bin/env python3
"""Uniform-by-rejection planted regular 1-in-5 locked-CSP sampler + MILP attack.

Parameters tested here are K=5, R=1, variable degree L=4. Each output
hyperedge contains exactly one planted-1 variable and four planted-0 variables.
Every variable occurs in exactly L hyperedges. The public inversion problem is
find any z in {0,1}^n with sum_{v in e} z_v = 1 for every hyperedge e.

This is a known planted locked-CSP family (prior art), not a new cryptographic
construction. The script measures finite instances only.
"""
from __future__ import annotations
import argparse, csv, json, random, time
from pathlib import Path
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix, vstack, csr_matrix

ROOT = Path(__file__).resolve().parents[1]

def sample_simple_biregular(N: int, M: int, L: int, q: int, rng: random.Random, max_attempts: int=1000000):
    if N*L != M*q:
        raise ValueError('degree totals mismatch')
    stubs=[v for v in range(N) for _ in range(L)]
    for attempt in range(1,max_attempts+1):
        perm=stubs.copy(); rng.shuffle(perm)
        edges=[]; good=True
        for j in range(M):
            e=perm[j*q:(j+1)*q]
            if len(set(e)) != q:
                good=False; break
            edges.append(tuple(e))
        if good:
            return edges,attempt
    raise RuntimeError(f'no simple incidence sample in {max_attempts} attempts')

def generate_instance(n:int=50, K:int=5, R:int=1, degree:int=4, seed:int=2026122501, max_attempts:int=1000000):
    if K!=5 or R!=1:
        raise ValueError('This documented test family currently fixes K=5, R=1')
    if n%5:
        raise ValueError('n must be divisible by 5')
    M=n*degree//K
    if n*degree%K:
        raise ValueError('n*degree must be divisible by K')
    n1=n//5; n0=n-n1
    rng=random.Random(seed)
    # A constraint has exactly one selected variable: q=1 on this side.
    one_edges, tries_one=sample_simple_biregular(n1,M,degree,1,rng,max_attempts)
    # It has exactly four unselected variables: q=4 on this side.
    zero_edges, tries_zero=sample_simple_biregular(n0,M,degree,4,rng,max_attempts)
    perm=list(range(n)); rng.shuffle(perm)
    planted=set(perm[:n1])
    edges=[]; deg=[0]*n
    for j in range(M):
        e=tuple(sorted([perm[v] for v in one_edges[j]]+[perm[n1+v] for v in zero_edges[j]]))
        assert len(e)==K and sum(v in planted for v in e)==R
        edges.append(e)
        for v in e: deg[v]+=1
    assert set(deg)=={degree}
    return edges, planted, {
        'n':n,'K':K,'R':R,'degree':degree,'m_edges':M,'seed':seed,
        'planted_weight':n1,'one_side_attempts':tries_one,'zero_side_attempts':tries_zero,
        'sampler':'uniform labelled stub configuration on the one-side and four-side, conditioned on no repeated incidences; random final relabeling'
    }

def build_matrix(n, edges):
    rr=[];cc=[];dd=[]
    for j,e in enumerate(edges):
        for v in e: rr.append(j);cc.append(v);dd.append(1.0)
    return coo_matrix((dd,(rr,cc)),shape=(len(edges),n)).tocsr()

def solve_and_uniqueness(n, edges, planted, time_limit):
    A=build_matrix(n,edges); m=len(edges)
    cons=LinearConstraint(A,np.ones(m),np.ones(m))
    bounds=Bounds(np.zeros(n),np.ones(n)); integ=np.ones(n,dtype=np.int8)
    t0=time.perf_counter()
    first=milp(c=np.zeros(n),integrality=integ,bounds=bounds,constraints=cons,
               options={'time_limit':time_limit,'mip_rel_gap':0.0})
    t_first=time.perf_counter()-t0
    result={'first_status':int(first.status),'first_message':str(first.message),
            'first_seconds':round(t_first,6),'first_nodes':None if getattr(first,'mip_node_count',None) is None else int(first.mip_node_count),
            'first_valid_solution':False,'second_status':None,'second_message':None,
            'second_seconds':None,'second_nodes':None,'second_valid_solution':None,
            'finite_instance_unique_proved':False}
    z=None
    if first.x is not None:
        zi=np.rint(first.x).astype(int)
        if np.all((zi==0)|(zi==1)) and all(int(zi[list(e)].sum())==1 for e in edges):
            z=zi; result['first_valid_solution']=True
    if z is None:
        return result
    result['first_solution_weight']=int(z.sum())
    result['first_solution_indices']=np.flatnonzero(z).astype(int).tolist()
    result['first_solution_hamming_distance_from_planted']=int(sum(int(z[i]) != (1 if i in planted else 0) for i in range(n)))
    # Exclude exactly z: sum_{z_i=1}(1-x_i)+sum_{z_i=0}x_i >= 1.
    ones=np.flatnonzero(z==1); zeros=np.flatnonzero(z==0)
    row=np.zeros(n); row[ones]=-1.0; row[zeros]=1.0
    rhs=1.0-len(ones)
    A2=vstack([A,csr_matrix(row.reshape(1,-1))],format='csr')
    lo=np.concatenate([np.ones(m),[rhs]])
    hi=np.concatenate([np.ones(m),[np.inf]])
    t0=time.perf_counter()
    second=milp(c=np.zeros(n),integrality=integ,bounds=bounds,
                constraints=LinearConstraint(A2,lo,hi),
                options={'time_limit':time_limit,'mip_rel_gap':0.0})
    t_second=time.perf_counter()-t0
    result.update({'second_status':int(second.status),'second_message':str(second.message),
                   'second_seconds':round(t_second,6),
                   'second_nodes':None if getattr(second,'mip_node_count',None) is None else int(second.mip_node_count)})
    if second.x is not None:
        zi=np.rint(second.x).astype(int)
        result['second_valid_solution']=bool(np.all((zi==0)|(zi==1)) and all(int(zi[list(e)].sum())==1 for e in edges))
        if result['second_valid_solution']:
            result['second_solution_weight']=int(zi.sum())
    elif int(second.status)==2:
        result['finite_instance_unique_proved']=True
    return result

def main():
    p=argparse.ArgumentParser();p.add_argument('--sizes',default='50,75,100,125')
    p.add_argument('--seed-base',type=int,default=2026122500);p.add_argument('--time-limit',type=float,default=15)
    p.add_argument('--max-attempts',type=int,default=1000000)
    p.add_argument('--outdir',default='data/planted_1in5_L4')
    a=p.parse_args(); out=ROOT/a.outdir;out.mkdir(parents=True,exist_ok=True); rows=[]
    for n in map(int,a.sizes.split(',')):
        seed=a.seed_base+n
        print(f'generate n={n} L=4 1-in-5 seed={seed}',flush=True)
        t0=time.perf_counter();edges,planted,meta=generate_instance(n,5,1,4,seed,a.max_attempts); gen=time.perf_counter()-t0
        stem=f'1in5_L4_n{n}_seed{seed}'
        inst={'edges':[list(e) for e in edges],'planted':sorted(planted),**meta}
        (out/(stem+'.json')).write_text(json.dumps(inst,indent=2))
        attack=solve_and_uniqueness(n,edges,planted,a.time_limit)
        row={**meta,'generation_seconds':round(gen,6),**attack,'instance_file':stem+'.json'}
        rows.append(row); print(row,flush=True)
        with (out/'summary.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
