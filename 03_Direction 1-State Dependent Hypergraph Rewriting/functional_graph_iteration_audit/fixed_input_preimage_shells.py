#!/usr/bin/env python3
"""Full-map and sampled fixed-input preimage audit for F_A(b)=-A b mod 2^ell.

Enumerates all 2^k subset sums using vectorized DP, computes exact image/fiber
statistics, then samples starting states and measures distances to their other
preimages. This avoids an O(N) Python loop over every fiber.
"""
from __future__ import annotations
import argparse, json, math, time
from collections import Counter
from pathlib import Path
import numpy as np


def enumerate_codes(n: int, ell: int, seed: int):
    k=n*ell; q=1<<ell; N=1<<k
    rng=np.random.default_rng(seed)
    A=rng.integers(0,q,size=(n,k),dtype=np.int64)
    C=(-A)%q
    vals=np.zeros((N,n),dtype=np.uint16)
    for j in range(k):
        lo=1<<j; hi=lo<<1
        vals[lo:hi]=(vals[:lo].astype(np.uint32)+C[:,j].astype(np.uint32))%q
    codes=np.zeros(N,dtype=np.int64); mul=1
    for r in range(n):
        codes += vals[:,r].astype(np.int64)*mul; mul*=q
    return A,codes


def summarize(codes: np.ndarray, k: int, seed: int, sample_n: int):
    N=len(codes)
    uniq,counts=np.unique(codes,return_counts=True)
    image_size=len(uniq)
    fiber_state_hist=Counter()
    for d,c in zip(counts,counts): fiber_state_hist[int(d)]+=int(c)
    unordered_pairs=int(np.sum(counts.astype(object)*(counts.astype(object)-1)//2))
    rng=np.random.default_rng(seed ^ 0x5A5A5A5A)
    samples=rng.integers(0,N,size=min(sample_n,N),dtype=np.int64)
    sampled_fibers=Counter(); any_alt=0; shell_hits=Counter(); shell_neighbor_counts=Counter()
    # Sort once, then retrieve each sampled fiber by binary search.
    order=np.argsort(codes,kind='stable'); sc=codes[order]
    for b in samples:
        y=codes[int(b)]
        lo=int(np.searchsorted(sc,y,'left')); hi=int(np.searchsorted(sc,y,'right'))
        d=hi-lo; sampled_fibers[d]+=1
        if d>1:
            others=order[lo:hi]
            ds=[(int(b)^int(c)).bit_count() for c in others if int(c)!=int(b)]
            if ds:
                any_alt+=1
                for w in ds: shell_hits[w]+=1
                for w in set(ds): shell_neighbor_counts[w]+=1
    return {
      'N':N,'image_size':int(image_size),'image_ratio':image_size/N,
      'max_fiber':int(counts.max()),'fiber_size_state_weighted_histogram':{str(d):int(c) for d,c in sorted(fiber_state_hist.items())},
      'total_unordered_collision_pairs':unordered_pairs,
      'sample_size':len(samples),'sampled_fiber_size_histogram':{str(d):int(c) for d,c in sorted(sampled_fibers.items())},
      'sample_fraction_with_any_alternate_preimage':any_alt/len(samples),
      'sample_fraction_with_alternate_at_distance':{str(w):c/len(samples) for w,c in sorted(shell_neighbor_counts.items())},
      'sample_mean_alternate_preimages_by_distance':{str(w):c/len(samples) for w,c in sorted(shell_hits.items())},
      'exact_fixed_b_expected_alternate_preimages_by_distance':{str(w):math.comb(k,w)/N for w in range(1,k+1)},
      'exact_fixed_b_variance_by_distance':{str(w):(math.comb(k,w)/N)*(1-1/N) for w in range(1,k+1)},
      'exact_fixed_b_covariance_between_distinct_distances':0,
      'expected_total_alternate_preimages_fixed_b':(N-1)/N,
    }


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--cases',default='2,8,3;4,4,3;2,9,2;4,5,2')
    ap.add_argument('--sample-n',type=int,default=20000)
    ap.add_argument('--random-baselines',type=int,default=2)
    ap.add_argument('--out',default='fixed_input_preimage_shells_results.json')
    args=ap.parse_args(); results={'method':'full vectorized subset-sum map; exact fiber counts; sampled fixed-input shell distances','cases':[]}
    for ci,item in enumerate(args.cases.split(';')):
        n,ell,reps=map(int,item.split(',')); k=n*ell
        for r in range(reps):
            seed=20261240+ci*1000+r; t=time.time(); A,codes=enumerate_codes(n,ell,seed)
            st=summarize(codes,k,seed,args.sample_n)
            results['cases'].append({'kind':'lattice','n':n,'ell':ell,'k':k,'seed':seed,'seconds':time.time()-t,'A':A.tolist(),**st})
            print('lattice',n,ell,'image',round(st['image_ratio'],6),'sample_any_alt',round(st['sample_fraction_with_any_alternate_preimage'],5),'maxfiber',st['max_fiber'],flush=True)
            del A,codes
        for r in range(args.random_baselines):
            seed=30261240+ci*1000+r; rng=np.random.default_rng(seed); N=1<<k
            codes=rng.integers(0,N,size=N,dtype=np.int64); t=time.time(); st=summarize(codes,k,seed,args.sample_n)
            results['cases'].append({'kind':'uniform_random_mapping','n':n,'ell':ell,'k':k,'seed':seed,'seconds':time.time()-t,**st})
            print('random',n,ell,'image',round(st['image_ratio'],6),'sample_any_alt',round(st['sample_fraction_with_any_alternate_preimage'],5),'maxfiber',st['max_fiber'],flush=True)
            del codes
    out=Path(args.out); out.write_text(json.dumps(results,indent=2)); print('Wrote',out)

if __name__=='__main__': main()
