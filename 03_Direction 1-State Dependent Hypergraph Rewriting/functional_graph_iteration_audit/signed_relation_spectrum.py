#!/usr/bin/env python3
"""Measure low-support signed kernel relations and their weighted C2 contribution.

For F_A(b)=-A b mod q, b in {0,1}^k, each signed relation v=b-c in
{-1,0,1}^k/{+/-1} with support w and Av=0 contributes exactly 2^(k-w)
unordered colliding input pairs to C2.

The script enumerates all sign classes up to max_weight, computes the exact
full map for each fresh A, and compares the partial relation spectrum with
full C2 and image size. It is a structural diagnostic, not a security test.
"""
from __future__ import annotations
import argparse, itertools, json, math, time
from pathlib import Path
import numpy as np
from numba import njit

@njit(cache=True)
def build_map(n, ell, A):
    k=n*ell; N=1<<k; q=1<<ell
    out=np.empty(N,dtype=np.int32)
    for x in range(N):
        code=0
        for r in range(n):
            acc=0
            for j in range(k):
                if (x>>j)&1:
                    acc -= A[r,j]
            code |= (acc & (q-1)) << (r*ell)
        out[x]=code
    return out


def support_relation_counts(A: np.ndarray, k: int, ell: int, max_weight: int):
    q=1<<ell; n=A.shape[0]
    records=[]
    for w in range(1,max_weight+1):
        total=0; zero=0; multi_supports=0; max_relations_in_support=0
        # A signed class fixes the first nonzero sign to +1, quotienting v~-v.
        sign_count=1<<(w-1)
        signs=np.ones((sign_count,w),dtype=np.int16)
        for j in range(1,w):
            bit=(np.arange(sign_count)>>(j-1))&1
            signs[:,j]=1-2*bit
        for cols in itertools.combinations(range(k),w):
            coeff=A[:,cols].T  # w x n
            vals=signs.astype(np.int64) @ coeff.astype(np.int64)  # patterns x n
            hits=int(np.count_nonzero(np.all((vals % q)==0,axis=1)))
            total += sign_count; zero += hits
            if hits:
                multi_supports += 1
                max_relations_in_support=max(max_relations_in_support,hits)
        weight=1<<(k-w)
        records.append({
            'support_weight':w,
            'candidate_signed_classes':total,
            'kernel_relations':zero,
            'kernel_relation_rate':zero/total,
            'theoretical_expected_relations':total/(1<<k),
            'C2_contribution':zero*weight,
            'theoretical_expected_C2_contribution':math.comb(k,w)/2,
            'supports_with_at_least_one_relation':multi_supports,
            'max_relations_on_one_support':max_relations_in_support,
        })
    return records


def exact_support_variance(n,k,w):
    N=1<<k; m=1<<(w-1); g=1<<(k-w); c=math.comb(k,w)
    diag=(N-1)/(N*N)*c*m*g*g
    cov=2*(2**n-1)/(N*N)*c*math.comb(m,2)*g*g
    return diag+cov,diag,cov


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--n',type=int,default=4)
    ap.add_argument('--ell',type=int,default=5)
    ap.add_argument('--reps',type=int,default=16)
    ap.add_argument('--max-weight',type=int,default=6)
    ap.add_argument('--seed',type=int,default=20261227)
    ap.add_argument('--out',default='signed_relation_spectrum_results.json')
    args=ap.parse_args()
    n,ell=args.n,args.ell; k=n*ell; q=1<<ell; N=1<<k
    if args.max_weight>k: raise ValueError('max-weight cannot exceed k')
    rng=np.random.default_rng(args.seed)
    rows=[]
    t0=time.perf_counter()
    for rep in range(args.reps):
        A=rng.integers(0,q,size=(n,k),dtype=np.int64)
        # convert coefficients to int16 for small exact dot products
        A16=A.astype(np.int16)
        t1=time.perf_counter()
        spectrum=support_relation_counts(A16,k,ell,args.max_weight)
        f=build_map(n,ell,A)
        indeg=np.bincount(f,minlength=N)
        indeg64=indeg.astype(np.int64,copy=False)
        c2=int(np.sum(indeg64*(indeg64-1)//2,dtype=np.int64))
        image=int(np.count_nonzero(indeg))
        c2_from_hist=int(sum(int(d)*(int(d)-1)//2 for d in indeg if d>1))
        if c2!=c2_from_hist: raise AssertionError('C2 mismatch')
        partial=sum(x['C2_contribution'] for x in spectrum)
        rows.append({'rep':rep,'A':A.tolist(),'image_size':image,'image_ratio':image/N,
                     'C2':c2,'partial_C2_up_to_max_weight':partial,
                     'partial_C2_fraction':partial/c2 if c2 else None,
                     'support_spectrum':spectrum,'seconds':time.perf_counter()-t1})
        print(f"rep {rep+1}/{args.reps}: image={image/N:.6f}, C2={c2:,}, low-w C2={partial:,} ({partial/c2:.1%})",flush=True)
    # Exact variance decomposition by support weight.
    variance_rows=[]
    total_var=0.0
    for w in range(1,k+1):
        v,d,c=exact_support_variance(n,k,w)
        total_var+=v
        variance_rows.append({'support_weight':w,'variance':v,'diagonal_component':d,'same_support_covariance_component':c})
    for x in variance_rows:
        x['fraction_total_variance']=x['variance']/total_var
        x['fraction_total_diagonal']=x['diagonal_component']/sum(y['diagonal_component'] for y in variance_rows)
        x['fraction_total_same_support_covariance']=x['same_support_covariance_component']/sum(y['same_support_covariance_component'] for y in variance_rows) if sum(y['same_support_covariance_component'] for y in variance_rows)>0 else 0.0
    c2_vals=np.array([r['C2'] for r in rows],dtype=float)
    img_vals=np.array([r['image_ratio'] for r in rows],dtype=float)
    low_vals=np.array([r['partial_C2_up_to_max_weight'] for r in rows],dtype=float)
    result={'metadata':{'n':n,'ell':ell,'k':k,'q':q,'N':N,'reps':args.reps,
                        'max_weight':args.max_weight,'seed':args.seed,
                        'method':'exact enumeration of all signed classes up to support weight; exact full-domain map per A',
                        'runtime_seconds':time.perf_counter()-t0},
            'theory':{'expected_C2':(N-1)/2,'variance_C2':total_var,
                      'variance_decomposition_by_support':variance_rows,
                      'same_support_covariance_fraction':sum(y['same_support_covariance_component'] for y in variance_rows)/total_var},
            'sample_summary':{'C2_mean':float(c2_vals.mean()),'C2_sd':float(c2_vals.std(ddof=1)),
                              'image_ratio_mean':float(img_vals.mean()),'image_ratio_sd':float(img_vals.std(ddof=1)),
                              'partial_C2_mean':float(low_vals.mean()),
                              'partial_C2_fraction_mean':float(np.mean([r['partial_C2_fraction'] for r in rows])),
                              'corr_partial_C2_vs_total_C2':float(np.corrcoef(low_vals,c2_vals)[0,1]) if len(rows)>1 else None,
                              'corr_total_C2_vs_image_ratio':float(np.corrcoef(c2_vals,img_vals)[0,1]) if len(rows)>1 else None},
            'instances':rows}
    Path(args.out).write_text(json.dumps(result,indent=2))
    print(json.dumps({'metadata':result['metadata'],'theory':{'variance_C2':total_var,'same_support_covariance_fraction':result['theory']['same_support_covariance_fraction'],
          'top_variance_supports':sorted(variance_rows,key=lambda x:-x['variance'])[:8]},'sample_summary':result['sample_summary']},indent=2))

if __name__=='__main__': main()
