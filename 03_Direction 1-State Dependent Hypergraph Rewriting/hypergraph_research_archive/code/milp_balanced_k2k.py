#!/usr/bin/env python3
"""HiGHS MILP attack for regular planted K-in-2K hypergraph CSPs."""
from __future__ import annotations
import argparse, csv, time
from pathlib import Path
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix
from planted_balanced_k2k import generate_instance


def solve(n, K, degree, seed, switches, time_limit):
    edges, planted, succ, rej = generate_instance(n,K,degree,seed,switches)
    rows=[];cols=[];data=[]
    R=K//2
    for j,e in enumerate(edges):
        for v in e: rows.append(j);cols.append(v);data.append(1.0)
    A=coo_matrix((data,(rows,cols)),shape=(len(edges),n)).tocsr()
    cons=LinearConstraint(A,np.full(len(edges),R),np.full(len(edges),R))
    t0=time.perf_counter()
    res=milp(c=np.zeros(n),integrality=np.ones(n,dtype=np.int8),
             bounds=Bounds(np.zeros(n),np.ones(n)),constraints=cons,
             options={'time_limit':float(time_limit),'mip_rel_gap':0.0})
    elapsed=time.perf_counter()-t0
    valid=False;sol=None;pair=False
    if res.x is not None:
        z=np.rint(res.x).astype(int)
        valid=bool(np.all((z==0)|(z==1)) and all(sum(z[v] for v in e)==R for e in edges))
        if valid:
            got=set(np.flatnonzero(z));sol=','.join(map(str,sorted(got)))
            pair=got==planted or got==(set(range(n))-planted)
    return {'n':n,'K':K,'R':R,'degree':degree,'m_edges':len(edges),'seed':seed,'switches':switches,
            'successful_switches':succ,'rejected_switches':rej,'time_limit_seconds':time_limit,
            'status':int(res.status),'message':str(res.message),'success':bool(res.success),
            'valid_solution':valid,'solution_is_planted_pair':pair,'elapsed_seconds':round(elapsed,6),
            'mip_node_count':None if getattr(res,'mip_node_count',None) is None else int(res.mip_node_count),
            'mip_gap':None if getattr(res,'mip_gap',None) is None else float(res.mip_gap),
            'solution':sol,'planted':','.join(map(str,sorted(planted))),
            'edges':';'.join(','.join(map(str,e)) for e in edges)}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--output',default='data/milp_balanced_k2k_results.csv')
    p.add_argument('--sizes',default='40,60,80,100')
    p.add_argument('--K',type=int,default=10,help='Hyperedge size; R=K/2 and degree=K/2')
    p.add_argument('--seed-base',type=int,default=50000)
    p.add_argument('--time-limit',type=float,default=10.0)
    p.add_argument('--switch-multiplier',type=int,default=100)
    a=p.parse_args();rows=[]
    if a.K % 2:
        raise SystemExit('--K must be even')
    R=a.K//2
    for n in map(int,a.sizes.split(',')):
        seed=a.seed_base+n
        row=solve(n,a.K,R,seed,n//2*a.switch_multiplier,a.time_limit)
        rows.append(row)
        print({k:row[k] for k in ('n','status','valid_solution','solution_is_planted_pair','elapsed_seconds','mip_node_count','mip_gap','message')},flush=True)
        path=Path(a.output);path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
    return rows

if __name__=='__main__': main()
