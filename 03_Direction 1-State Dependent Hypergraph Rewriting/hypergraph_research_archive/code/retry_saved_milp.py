#!/usr/bin/env python3
"""Re-run HiGHS on saved instances without regenerating them."""
from __future__ import annotations
import argparse, csv, json, time
from pathlib import Path
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix


def run(row, time_limit):
    n=int(row['n']); K=int(row['K']); R=int(row['R'])
    edges=[tuple(map(int,e.split(','))) for e in row['edges'].split(';') if e]
    rr=[];cc=[];dd=[]
    for j,e in enumerate(edges):
        for v in e: rr.append(j);cc.append(v);dd.append(1.0)
    A=coo_matrix((dd,(rr,cc)),shape=(len(edges),n)).tocsr()
    cons=LinearConstraint(A,np.full(len(edges),R),np.full(len(edges),R))
    t0=time.perf_counter()
    res=milp(c=np.zeros(n),integrality=np.ones(n,dtype=np.int8),
             bounds=Bounds(np.zeros(n),np.ones(n)),constraints=cons,
             options={'time_limit':float(time_limit),'mip_rel_gap':0.0})
    elapsed=time.perf_counter()-t0
    valid=False; dist=None; sol=None
    if res.x is not None:
        z=np.rint(res.x).astype(int)
        valid=bool(np.all((z==0)|(z==1)) and all(sum(z[v] for v in e)==R for e in edges))
        if valid:
            got=set(np.flatnonzero(z)); plant=set(map(int,row['planted'].split(',')))
            dist=len(got.symmetric_difference(plant)); sol=','.join(map(str,sorted(got)))
    return {'n':n,'K':K,'R':R,'degree':row.get('degree'),'seed':row.get('seed'),
            'time_limit_seconds':time_limit,'solver_status':int(res.status),'solver_message':str(res.message),
            'valid_solution':valid,'hamming_distance_from_plant':dist,'elapsed_seconds':round(elapsed,6),
            'mip_node_count':None if getattr(res,'mip_node_count',None) is None else int(res.mip_node_count),
            'solution':sol}

def main():
    p=argparse.ArgumentParser();p.add_argument('input_csv');p.add_argument('--sizes',default='108,120')
    p.add_argument('--time-limit',type=float,default=30);p.add_argument('--output',default='data/retried_saved_milp.csv')
    a=p.parse_args(); wanted=set(map(int,a.sizes.split(','))); rows=[]
    with open(a.input_csv,newline='') as f:
        source=list(csv.DictReader(f))
    for r in source:
        if int(r['n']) not in wanted: continue
        print('retry',r['n'],r['seed'],flush=True)
        out=run(r,a.time_limit);rows.append(out);print(out,flush=True)
        path=Path(a.output);path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    Path(a.output).with_suffix('.summary.json').write_text(json.dumps({'input':a.input_csv,'cases':rows,'warning':'A bounded MILP retry is not a complexity lower bound.'},indent=2))
if __name__=='__main__': main()
