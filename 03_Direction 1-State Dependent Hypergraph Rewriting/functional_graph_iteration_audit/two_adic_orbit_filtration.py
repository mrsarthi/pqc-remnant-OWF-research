#!/usr/bin/env python3
"""Exact 2-adic conditional-entropy filtration along F_A orbits.

For a fixed transcript of past orbit inputs B=[b_0 ... b_{t-1}] and outputs,
let R_t be the least r in {0,...,ell} such that 2^r b_t lies in
col_Z(B) + 2^ell Z^k. The next output is conditionally uniform on a coset
of 2^(ell-R_t) Z_(2^ell) in each of its n coordinates, so it has exactly
n*R_t bits of conditional entropy.

The lattice-membership test is exact via column Hermite normal form.
"""
from __future__ import annotations
import argparse, json, math, time
from pathlib import Path
import numpy as np
from sympy import Matrix, eye
from sympy.matrices.normalforms import hermite_normal_form


def apply_F(A: np.ndarray, x: int, n: int, ell: int) -> int:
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


def rank_gf2(vectors: list[int], k: int) -> int:
    basis={}
    for v in vectors:
        x=int(v)
        while x:
            p=x.bit_length()-1
            if p in basis: x ^= basis[p]
            else:
                basis[p]=x
                break
    return len(basis)


def hnf_basis(vectors: list[int], k: int, q: int):
    """Column lattice basis for span_Z(vectors) + q Z^k."""
    cols=[]
    for v in vectors:
        cols.append([((int(v)>>i)&1) for i in range(k)])
    M=Matrix(k, len(cols)+k, lambda i,j: cols[j][i] if j<len(cols) else (q if j-len(cols)==i else 0))
    return hermite_normal_form(M)


def conditional_entropy_bits(vectors: list[int], b: int, k: int, ell: int, H=None) -> tuple[int,int]:
    """Return (R, low_bits_fixed_per_output_coordinate).

    If H is the column-HNF basis for col_Z(B)+qZ^k, then the least r
    with 2^r*b in that lattice is max_i log2(denominator((H^-1 b)_i)).
    All denominators are powers of two because det(H) divides q^k.
    """
    q=1<<ell
    if H is None:
        H=hnf_basis(vectors,k,q)
    bv=Matrix([(b>>i)&1 for i in range(k)])
    z=H.inv()*bv
    R=0
    for value in z:
        den=int(value.q)
        if den>1:
            assert den & (den-1) == 0, f"unexpected non-2-power denominator {den}"
            R=max(R, den.bit_length()-1)
    if R>ell: raise AssertionError("2-adic denominator exceeds ell")
    return R, ell-R


def run_trial(A,n,ell,x0,max_steps):
    k=n*ell; q=1<<ell
    past=[]
    x=int(x0)
    rows=[]
    seen={}
    first_repeat=None
    full_rank_time=None
    total_entropy=0
    for t in range(max_steps):
        if x in seen and first_repeat is None: first_repeat=t
        seen.setdefault(x,t)
        rank=rank_gf2(past,k)
        if rank==k and full_rank_time is None: full_rank_time=t
        H=hnf_basis(past,k,q)
        R,fixed=conditional_entropy_bits(past,x,k,ell,H)
        ent=n*R
        total_entropy += ent
        rows.append({"t":t,"gf2_rank_before_query":rank,"R":R,
                     "fixed_low_bits_per_output_coordinate":fixed,
                     "conditional_output_entropy_bits":ent})
        past.append(x)
        x=apply_F(A,x,n,ell)
    if full_rank_time is None and rank_gf2(past,k)==k:
        full_rank_time=max_steps
    return {"trajectory":rows,"first_state_repeat_index":first_repeat,
            "first_full_gf2_rank_query_index":full_rank_time,
            "unique_states":len(seen),"total_conditional_entropy_bits":total_entropy}


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--trials',type=int,default=100)
    ap.add_argument('--seed',type=int,default=20261224)
    ap.add_argument('--settings',default='2,4;3,4;4,4;2,8;4,5;2,10')
    ap.add_argument('--steps-extra',type=int,default=8)
    ap.add_argument('--outdir',default='two_adic_filtration_results')
    args=ap.parse_args()
    rng=np.random.default_rng(args.seed)
    outdir=Path(args.outdir); outdir.mkdir(parents=True,exist_ok=True)
    all_results=[]
    for item in args.settings.split(';'):
        n,ell=map(int,item.split(',')); k=n*ell; q=1<<ell
        steps=k+args.steps_extra
        print(f"setting n={n} ell={ell} k={k}, trials={args.trials}, steps={steps}",flush=True)
        trial_results=[]
        for tr in range(args.trials):
            A=rng.integers(0,q,size=(n,k),dtype=np.int64)
            x0=int(rng.integers(1,1<<k))
            trial_results.append(run_trial(A,n,ell,x0,steps))
            if (tr+1)%10==0: print(f"  {tr+1}/{args.trials}",flush=True)
        # Aggregate by orbit time.
        profile=[]
        for t in range(steps):
            rr=[z['trajectory'][t] for z in trial_results]
            Rs=[v['R'] for v in rr]
            ranks=[v['gf2_rank_before_query'] for v in rr]
            profile.append({
                't':t,
                'mean_gf2_rank':float(np.mean(ranks)),
                'mean_R':float(np.mean(Rs)),
                'R_hist':{str(v):int(Rs.count(v)) for v in sorted(set(Rs))},
                'mean_conditional_entropy_bits':float(np.mean([v['conditional_output_entropy_bits'] for v in rr])),
                'mean_fixed_low_bits_per_coordinate':float(np.mean([v['fixed_low_bits_per_output_coordinate'] for v in rr])),
                'fraction_output_fully_determined':float(np.mean([v['R']==0 for v in rr])),
                'fraction_full_gf2_rank_before_query':float(np.mean([v['gf2_rank_before_query']==k for v in rr])),
            })
        first_full=[z['first_full_gf2_rank_query_index'] for z in trial_results if z['first_full_gf2_rank_query_index'] is not None]
        repeats=[z['first_state_repeat_index'] for z in trial_results if z['first_state_repeat_index'] is not None]
        row={'n':n,'ell':ell,'k':k,'q':q,'N':1<<k,'trials':args.trials,'steps_per_trial':steps,
             'mean_first_full_gf2_rank_index':float(np.mean(first_full)) if first_full else None,
             'fraction_reached_full_gf2_rank':len(first_full)/args.trials,
             'mean_first_state_repeat_index_among_repeats':float(np.mean(repeats)) if repeats else None,
             'repeat_count':len(repeats),'repeat_fraction':len(repeats)/args.trials,
             'mean_total_conditional_entropy_bits':float(np.mean([z['total_conditional_entropy_bits'] for z in trial_results])),
             'profile':profile,
             'sample_trajectories':trial_results[:min(3,args.trials)]}
        all_results.append(row)
        interim={'metadata':{'seed':args.seed,'trials_per_setting':args.trials,'settings':args.settings,
                        'method':'Exact column-HNF membership; theorem gives conditional output support coset 2^(ell-R) Z_(2^ell) per coordinate and entropy nR bits.'},'results':all_results}
        (outdir/'two_adic_filtration_results.json').write_text(json.dumps(interim,indent=2))
        print(json.dumps({k:v for k,v in row.items() if k not in ('profile','sample_trajectories')},indent=2),flush=True)
    result={'metadata':{'seed':args.seed,'trials_per_setting':args.trials,'settings':args.settings,
                        'method':'Exact column-HNF membership; theorem gives conditional output support coset 2^(ell-R) Z_(2^ell) per coordinate and entropy nR bits.'},'results':all_results}
    path=outdir/'two_adic_filtration_results.json'
    path.write_text(json.dumps(result,indent=2))
    print(f"wrote {path}")

if __name__=='__main__': main()
