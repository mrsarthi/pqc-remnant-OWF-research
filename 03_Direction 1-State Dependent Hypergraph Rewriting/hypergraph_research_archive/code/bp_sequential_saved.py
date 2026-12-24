#!/usr/bin/env python3
"""Asynchronous random-order sum-product BP on saved balanced R-in-K instances.

The update order follows the random sequential factor-message schedule described
by Zdeborova & Krzakala (2011). This is a baseline algorithm, not a hardness proof.
"""
from __future__ import annotations
import argparse,csv,json,math,time,random
from pathlib import Path
import numpy as np

def poly_coeffs(probs,upto):
    dp=[0.0]*(upto+1);dp[0]=1.0
    for p in probs:
        nxt=[0.0]*(upto+1)
        for k in range(upto+1):
            nxt[k]+=dp[k]*(1.0-p)
            if k>0:nxt[k]+=dp[k-1]*p
        dp=nxt
    return dp

def logit(p):
    p=min(1-1e-12,max(1e-12,p));return math.log(p/(1-p))
def sigmoid(z):
    if z>=0:return 1/(1+math.exp(-min(z,700)))
    ez=math.exp(max(z,-700));return ez/(1+ez)

def run(edges,planted,n,K,seed,max_sweeps,damping,init_noise,tolerance):
    R=K//2;var_inc=[[] for _ in range(n)];edge_inc=[];var_of=[]
    for e in edges:
        ids=[]
        for v in e:
            idx=len(var_of);var_of.append(v);ids.append(idx);var_inc[v].append(idx)
        edge_inc.append(ids)
    E=len(var_of);rng=random.Random(seed)
    f2v=[min(1-1e-9,max(1e-9,0.5+rng.uniform(-init_noise,init_noise))) for _ in range(E)]
    order=list(range(E));converged=False;max_delta=float('inf');t0=time.perf_counter()
    idx_to_edge=[0]*E
    for a,ids in enumerate(edge_inc):
        for idx in ids:idx_to_edge[idx]=a
    for sweep in range(1,max_sweeps+1):
        rng.shuffle(order);max_delta=0.0
        for idx in order:
            eids=edge_inc[idx_to_edge[idx]]
            probs=[]
            for other_idx in eids:
                if other_idx==idx:continue
                v=var_of[other_idx]
                total=0.0
                for jdx in var_inc[v]:
                    if jdx!=other_idx:total+=logit(f2v[jdx])
                probs.append(sigmoid(total))
            dp=poly_coeffs(probs,R)
            w1=dp[R-1] if R-1<len(dp) else 0.0
            w0=dp[R] if R<len(dp) else 0.0
            den=w0+w1;new=0.5 if den<=1e-300 else w1/den
            updated=damping*f2v[idx]+(1-damping)*new
            delta=abs(updated-f2v[idx]);
            if delta>max_delta:max_delta=delta
            f2v[idx]=updated
        if max_delta<tolerance:converged=True;break
    elapsed=time.perf_counter()-t0
    marg=[]
    for ids in var_inc:
        marg.append(sigmoid(sum(logit(f2v[idx]) for idx in ids)))
    rounded=np.array([1 if p>=0.5 else 0 for p in marg],dtype=np.int8)
    plant=np.zeros(n,dtype=np.int8);plant[list(planted)]=1
    hamming=int(np.sum(rounded!=plant));dist=min(hamming,n-hamming)
    valid=all(int(sum(int(rounded[v]) for v in e))==R for e in edges)
    return {'seed':seed,'sweeps':sweep,'converged':converged,'max_delta':max_delta,
      'elapsed_seconds':round(elapsed,6),'assignment_valid':bool(valid),
      'rounded_weight':int(rounded.sum()),'hamming_to_planted':hamming,
      'complement_invariant_distance':dist,'complement_invariant_overlap':round(1-dist/n,6),
      'mean_abs_marginal_bias':round(float(np.mean(np.abs(np.array(marg)-.5))),9),
      'max_abs_marginal_bias':round(float(np.max(np.abs(np.array(marg)-.5))),9)}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('instances',nargs='+');ap.add_argument('--seeds',default='101,202,303')
    ap.add_argument('--max-sweeps',type=int,default=400);ap.add_argument('--damping',type=float,default=.5)
    ap.add_argument('--init-noise',type=float,default=.03);ap.add_argument('--tolerance',type=float,default=1e-10)
    ap.add_argument('--output',default='data/bp_L7_sequential.csv');a=ap.parse_args();rows=[]
    for path in a.instances:
        d=json.load(open(path))
        for seed in map(int,a.seeds.split(',')):
            r=run(d['edges'],d['planted'],d['n'],d['K'],seed,a.max_sweeps,a.damping,a.init_noise,a.tolerance)
            row={'instance':Path(path).name,'n':d['n'],'degree':d['degree'],'m_edges':d['m_edges'],**r}
            rows.append(row);print(row,flush=True)
            out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True)
            with out.open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
