#!/usr/bin/env python3
"""Run random-initialized sum-product BP on an already-saved public instance."""
from __future__ import annotations
import argparse,csv,json,math,time
from pathlib import Path
import numpy as np

def poly_coeffs(probs,upto):
    dp=np.zeros(upto+1,dtype=float);dp[0]=1.0
    used=0
    for p in probs:
        nxt=np.zeros_like(dp);nxt += dp*(1.0-p)
        if used+1<=upto:nxt[1:]+=dp[:-1]*p
        dp=nxt;used+=1
    return dp

def run(edges,planted,n,K,seed,max_iter,damping,init_noise,tolerance):
    R=K//2; var_inc=[[] for _ in range(n)]; edge_inc=[]; var_of=[]
    for a,e in enumerate(edges):
        ids=[]
        for v in e:
            idx=len(var_of);var_of.append(v);ids.append(idx);var_inc[v].append(idx)
        edge_inc.append(ids)
    E=len(var_of);rng=np.random.default_rng(seed)
    v2f=np.clip(0.5+rng.uniform(-init_noise,init_noise,size=E),1e-9,1-1e-9)
    f2v=np.full(E,0.5,dtype=float);converged=False;max_delta=float('inf')
    t0=time.perf_counter()
    for it in range(1,max_iter+1):
        new_f2v=np.empty(E,dtype=float)
        for ids in edge_inc:
            vals=v2f[ids]
            for pos,idx in enumerate(ids):
                other=np.delete(vals,pos);dp=poly_coeffs(other,R)
                w1=dp[R-1] if R-1<len(dp) else 0.0
                w0=dp[R] if R<len(dp) else 0.0
                den=w0+w1;new_f2v[idx]=0.5 if den<=1e-300 else w1/den
        f2v=damping*f2v+(1-damping)*new_f2v
        logits=np.log(np.clip(f2v,1e-12,1-1e-12)/np.clip(1-f2v,1e-12,1))
        new_v2f=np.empty(E,dtype=float)
        for v,ids in enumerate(var_inc):
            total=float(np.sum(logits[ids]))
            for idx in ids:
                z=total-logits[idx]
                if z>=0:p=1/(1+math.exp(-min(z,700)))
                else:
                    ez=math.exp(max(z,-700));p=ez/(1+ez)
                new_v2f[idx]=p
        max_delta=float(np.max(np.abs(new_v2f-v2f)))
        v2f=damping*v2f+(1-damping)*new_v2f
        if max_delta<tolerance:converged=True;break
    elapsed=time.perf_counter()-t0
    marg=np.empty(n,dtype=float)
    for v,ids in enumerate(var_inc):
        z=float(np.sum(np.log(np.clip(f2v[ids],1e-12,1-1e-12)/np.clip(1-f2v[ids],1e-12,1))))
        if z>=0:marg[v]=1/(1+math.exp(-min(z,700)))
        else:
            ez=math.exp(max(z,-700));marg[v]=ez/(1+ez)
    rounded=(marg>=0.5).astype(np.int8)
    valid=all(int(np.sum(rounded[list(e)]))==R for e in edges)
    plant=np.zeros(n,dtype=np.int8);plant[list(planted)]=1
    hamming=int(np.sum(rounded!=plant));dist=min(hamming,n-hamming)
    return {'seed':seed,'iterations':it,'converged':converged,'max_delta':max_delta,
      'elapsed_seconds':round(elapsed,6),'assignment_valid':bool(valid),
      'rounded_weight':int(rounded.sum()),'hamming_to_plant':hamming,
      'complement_invariant_distance':dist,
      'complement_invariant_overlap':round(1-dist/n,6),
      'mean_abs_marginal_bias':round(float(np.mean(np.abs(marg-.5))),9),
      'max_abs_marginal_bias':round(float(np.max(np.abs(marg-.5))),9)}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('instances',nargs='+')
    ap.add_argument('--seeds',default='1,2,3');ap.add_argument('--max-iter',type=int,default=400)
    ap.add_argument('--damping',type=float,default=.5);ap.add_argument('--init-noise',type=float,default=.03)
    ap.add_argument('--tolerance',type=float,default=1e-10);ap.add_argument('--output',default='data/bp_saved_instances.csv')
    a=ap.parse_args();rows=[]
    for path in a.instances:
        d=json.load(open(path));
        for seed in map(int,a.seeds.split(',')):
            r=run(d['edges'],d['planted'],d['n'],d['K'],seed,a.max_iter,a.damping,a.init_noise,a.tolerance)
            row={'instance':Path(path).name,'n':d['n'],'degree':d['degree'],'m_edges':d['m_edges'],**r}
            rows.append(row);print(row,flush=True)
            out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True)
            with out.open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
