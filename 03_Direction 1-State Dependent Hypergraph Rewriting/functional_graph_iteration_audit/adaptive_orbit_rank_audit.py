#!/usr/bin/env python3
"""Study GF(2)-linear dependence along F_A orbits.

The theorem predicts that while the already queried binary input vectors are
linearly independent over GF(2), the next output is conditionally uniform.
The first dependence time should therefore match independent random k-bit
vectors. Once a query is in the span, output least-significant bits obey an
exact XOR relation with previous outputs.
"""
from __future__ import annotations
import argparse, json, time
from collections import Counter
from pathlib import Path
import numpy as np


def apply_F(A, x, n, ell):
    k=n*ell; q=1<<ell
    out=0
    for r in range(n):
        acc=0
        for j in range(k):
            if (x>>j)&1:
                acc -= int(A[r,j])
        acc &= q-1
        out |= acc << (r*ell)
    return out


def lsb_projection(x,n,ell):
    p=0
    for r in range(n):
        p |= ((x>>(r*ell))&1)<<r
    return p


def insert_gf2_basis(v, basis, k, idx):
    """Return (independent, coefficient_mask); mutate basis on independence.

    coefficient_mask expresses v as XOR of earlier original vectors if
    dependent. On insertion, basis stores a reduced residual and the original
    vector-index combination producing that residual.
    """
    x=v
    coeff=0
    for bit in range(k-1,-1,-1):
        if (x>>bit)&1 and bit in basis:
            row, mask=basis[bit]
            x ^= row
            coeff ^= mask
    if x==0:
        return False, coeff
    pivot=x.bit_length()-1
    basis[pivot]=(x, coeff ^ (1<<idx))
    return True, 0


def first_dependence_random(k, rng):
    basis={}
    rank=0
    for idx in range(k+1):
        v=int(rng.integers(1,1<<k)) if idx==0 else int(rng.integers(0,1<<k))
        independent,_=insert_gf2_basis(v,basis,k,idx)
        if not independent:
            return idx, rank
        rank+=1
    return k,rank


def run_orbit(A,n,ell,x0,max_steps):
    k=n*ell
    basis={}
    states=[]
    outputs=[]
    first_dep=None
    rank_path=[]
    parity_checks=0
    parity_failures=0
    dependent_count=0
    first_repeat=None
    seen={}
    x=x0
    rank=0
    for t in range(max_steps):
        if x in seen and first_repeat is None:
            first_repeat=t
        else:
            seen[x]=t
        b=x  # packed binary decomposition is the state integer itself.
        independent,coeff=insert_gf2_basis(b,basis,k,t)
        if independent:
            rank+=1
        else:
            dependent_count+=1
            if first_dep is None:
                first_dep=t
            # Check p(F(b)) = XOR of p(F(b_i)) for b = XOR b_i.
            pred=0
            z=coeff
            idx=0
            while z:
                if z&1:
                    pred ^= lsb_projection(outputs[idx],n,ell)
                z >>=1; idx+=1
            parity_checks += 1
            x_next=apply_F(A,x,n,ell)
            if pred != lsb_projection(x_next,n,ell):
                parity_failures += 1
            states.append(x)
            outputs.append(x_next)
            rank_path.append(rank)
            x=x_next
            if rank==k and first_dep is not None:
                # Continue a few steps to validate all future parity relations.
                if t>=first_dep+20:
                    break
            continue
        states.append(x)
        x_next=apply_F(A,x,n,ell)
        outputs.append(x_next)
        rank_path.append(rank)
        x=x_next
    return {
        'first_dependent_query_index':first_dep,
        'rank_at_end':rank,
        'rank_path':rank_path,
        'dependent_queries_checked':dependent_count,
        'parity_relation_checks':parity_checks,
        'parity_relation_failures':parity_failures,
        'first_state_repeat_index':first_repeat,
        'states_recorded':len(states),
    }


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--trials',type=int,default=1000)
    ap.add_argument('--seed',type=int,default=20261229)
    ap.add_argument('--outdir',default='adaptive_orbit_rank_results')
    ap.add_argument('--settings',default='4,4;2,8;4,5;2,10')
    args=ap.parse_args()
    rng=np.random.default_rng(args.seed)
    out=Path(args.outdir); out.mkdir(parents=True,exist_ok=True)
    all_results=[]
    for item in args.settings.split(';'):
        n,ell=map(int,item.split(',')); k=n*ell; q=1<<ell
        print(f'case n={n}, ell={ell}, k={k}, trials={args.trials}',flush=True)
        map_first=[]; random_first=[]; ranks_end=[]; repeats=[]; parity_checks=0; parity_fail=0; dependent=0
        for tr in range(args.trials):
            A=rng.integers(0,q,size=(n,k),dtype=np.int64)
            x0=int(rng.integers(1,1<<k))
            res=run_orbit(A,n,ell,x0,2*k+40)
            if res['first_dependent_query_index'] is not None:
                map_first.append(res['first_dependent_query_index'])
            ranks_end.append(res['rank_at_end'])
            repeats.append(res['first_state_repeat_index'] if res['first_state_repeat_index'] is not None else -1)
            parity_checks += res['parity_relation_checks']
            parity_fail += res['parity_relation_failures']
            dependent += res['dependent_queries_checked']
            rb,_=first_dependence_random(k,rng)
            random_first.append(rb)
        row={
            'n':n,'ell':ell,'k':k,'trials':args.trials,
            'map_first_dependence_mean':float(np.mean(map_first)),
            'map_first_dependence_median':float(np.median(map_first)),
            'random_vector_first_dependence_mean':float(np.mean(random_first)),
            'random_vector_first_dependence_median':float(np.median(random_first)),
            'first_dependence_hist_map':{str(a):int(b) for a,b in sorted(Counter(map_first).items())},
            'first_dependence_hist_random':{str(a):int(b) for a,b in sorted(Counter(random_first).items())},
            'mean_final_rank':float(np.mean(ranks_end)),
            'mean_first_state_repeat_index':float(np.mean([x for x in repeats if x>=0])) if any(x>=0 for x in repeats) else None,
            'parity_relation_checks':parity_checks,
            'parity_relation_failures':parity_fail,
            'dependent_queries_checked':dependent,
        }
        all_results.append(row)
        print(json.dumps(row,indent=2),flush=True)
    result={'metadata':{'seed':args.seed,'trials_per_setting':args.trials,'settings':args.settings,
                        'interpretation':'First-dependence comparison tests the adaptive deferred-decision prediction; parity checks are exact consequences of the XOR identity.'},
            'results':all_results}
    with open(out/'adaptive_orbit_rank_results.json','w') as f: json.dump(result,f,indent=2)

if __name__=='__main__': main()
