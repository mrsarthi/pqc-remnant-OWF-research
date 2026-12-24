#!/usr/bin/env python3
"""Compare GF(2) span-completion along F_A orbit vs iid binary vectors."""
import argparse,json
from collections import Counter
from pathlib import Path
import numpy as np


def rank_insert(v,basis):
    x=int(v)
    while x:
        p=x.bit_length()-1
        if p in basis: x ^= basis[p]
        else: basis[p]=x; return True
    return False


def F(A,x,n,ell):
    k=n*ell; q=1<<ell; out=0
    for r in range(n):
        a=0
        for j in range(k):
            if (x>>j)&1: a -= int(A[r,j])
        out |= (a & (q-1)) << (r*ell)
    return out


def first_rank_full_orbit(A,x,n,ell,limit):
    k=n*ell; basis={}; x=int(x); seen=set(); first_dep=None
    for t in range(limit):
        if x in seen: return {'full':None,'dep':first_dep,'repeat':t}
        seen.add(x)
        independent=rank_insert(x,basis)
        if not independent and first_dep is None: first_dep=t
        if len(basis)==k: return {'full':t,'dep':first_dep,'repeat':None}
        x=F(A,x,n,ell)
    return {'full':None,'dep':first_dep,'repeat':None}


def first_rank_full_iid(k,rng,limit):
    basis={}; first_dep=None
    for t in range(limit):
        x=int(rng.integers(1,1<<k)) if t==0 else int(rng.integers(0,1<<k))
        independent=rank_insert(x,basis)
        if not independent and first_dep is None: first_dep=t
        if len(basis)==k: return {'full':t,'dep':first_dep}
    return {'full':None,'dep':first_dep}


def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--trials',type=int,default=1000); ap.add_argument('--seed',type=int,default=20261224); ap.add_argument('--settings',default='4,4;2,8;4,5'); ap.add_argument('--out',default='orbit_rank_completion_results.json'); args=ap.parse_args()
    rng=np.random.default_rng(args.seed); rows=[]
    for item in args.settings.split(';'):
        n,ell=map(int,item.split(',')); k=n*ell; q=1<<ell; lim=2*k+20
        actual_full=[]; actual_dep=[]; repeats=0
        iid_full=[]; iid_dep=[]
        for _ in range(args.trials):
            A=rng.integers(0,q,size=(n,k),dtype=np.int64); x0=int(rng.integers(1,1<<k))
            r=first_rank_full_orbit(A,x0,n,ell,lim)
            if r['full'] is not None: actual_full.append(r['full'])
            if r['dep'] is not None: actual_dep.append(r['dep'])
            repeats += r['repeat'] is not None
            ri=first_rank_full_iid(k,rng,lim)
            if ri['full'] is not None: iid_full.append(ri['full'])
            if ri['dep'] is not None: iid_dep.append(ri['dep'])
        row={'n':n,'ell':ell,'k':k,'trials':args.trials,
             'orbit_full_rank_mean':float(np.mean(actual_full)),'orbit_full_rank_median':float(np.median(actual_full)),
             'iid_full_rank_mean':float(np.mean(iid_full)),'iid_full_rank_median':float(np.median(iid_full)),
             'orbit_first_dependence_mean':float(np.mean(actual_dep)),'iid_first_dependence_mean':float(np.mean(iid_dep)),
             'orbit_repeat_count':repeats,
             'orbit_full_rank_hist':dict(Counter(map(int,actual_full))),
             'iid_full_rank_hist':dict(Counter(map(int,iid_full))),
             'orbit_first_dependence_hist':dict(Counter(map(int,actual_dep))),
             'iid_first_dependence_hist':dict(Counter(map(int,iid_dep)))}
        rows.append(row); print(json.dumps(row,indent=2),flush=True)
    Path(args.out).write_text(json.dumps({'metadata':{'seed':args.seed,'trials_per_setting':args.trials,'max_steps_factor':2},'results':rows},indent=2))
if __name__=='__main__': main()
