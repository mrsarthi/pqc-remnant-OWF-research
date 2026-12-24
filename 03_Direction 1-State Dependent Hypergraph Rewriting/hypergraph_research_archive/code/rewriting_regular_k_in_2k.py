#!/usr/bin/env python3
"""Generate balanced planted regular K=2q hypergraphs via local incidence rewrites.

Each colour class is represented by a simple bipartite incidence graph with
N=n/2 variable vertices of degree L and M=nL/K factor vertices of degree q.
A bipartite 2-switch replaces (u,a),(v,b) with (u,b),(v,a), provided both
cross edges are absent. This preserves all variable/factor degrees and the
planted q-in-2q condition after the two colour classes are paired per factor.

This is a controlled sampler experiment, not a proposed cryptographic primitive.
"""
from __future__ import annotations
import argparse, json, random, time
from pathlib import Path
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix
from gf2_attack import gf2_affine_basis
ROOT=Path(__file__).resolve().parents[1]

def circulant_biregular(N:int,M:int,L:int,q:int):
    if N*L != M*q or L>M or q<=0:
        raise ValueError('invalid biregular dimensions')
    var_to_fac=[set() for _ in range(N)]
    fac_to_var=[set() for _ in range(M)]
    edge_list=[]
    # Consecutive stub indices are assigned cyclically to factor nodes.
    for v in range(N):
        for a in range(L):
            f=(v*L+a)%M
            if f in var_to_fac[v]: raise AssertionError('duplicate initial incidence')
            var_to_fac[v].add(f); fac_to_var[f].add(v); edge_list.append((v,f))
    assert all(len(x)==L for x in var_to_fac)
    assert all(len(x)==q for x in fac_to_var)
    return var_to_fac,fac_to_var,edge_list

def switch_once(var_to_fac,fac_to_var,edge_list,rng):
    # Uniformly choose two distinct incidence edges. A valid 2-switch is
    # symmetric: the reverse move chooses the corresponding swapped pair.
    m=len(edge_list)
    i,j=rng.sample(range(m),2)
    v1,f1=edge_list[i]; v2,f2=edge_list[j]
    if v1==v2 or f1==f2: return False
    if f2 in var_to_fac[v1] or f1 in var_to_fac[v2]: return False
    var_to_fac[v1].remove(f1); var_to_fac[v2].remove(f2)
    var_to_fac[v1].add(f2); var_to_fac[v2].add(f1)
    fac_to_var[f1].remove(v1); fac_to_var[f2].remove(v2)
    fac_to_var[f1].add(v2); fac_to_var[f2].add(v1)
    edge_list[i]=(v1,f2); edge_list[j]=(v2,f1)
    return True

def generate(n,K,L,seed,proposal_steps_per_side):
    q=K//2; N=n//2; M=N*L//q
    if N*L != M*q: raise ValueError('incompatible degrees')
    rng=random.Random(seed)
    left=circulant_biregular(N,M,L,q)
    right=circulant_biregular(N,M,L,q)
    successful=[0,0]; rejected=[0,0]; attempts=[0,0]
    for side_idx,side in enumerate((left,right)):
        # Fixed proposal count includes rejected moves as self-loops; this
        # preserves the uniform stationary distribution of the symmetric chain.
        for _ in range(proposal_steps_per_side):
            attempts[side_idx]+=1
            if switch_once(side[0],side[1],side[2],rng): successful[side_idx]+=1
            else: rejected[side_idx]+=1
    # Use an independent relabeling stream so switch count does not change labels.
    relabel_rng=random.Random(seed ^ 0x5A17C9E3)
    perm=list(range(n)); relabel_rng.shuffle(perm)
    planted=set(perm[:N])
    edges=[]
    for f in range(M):
        scope=[perm[v] for v in left[1][f]]+[perm[N+v] for v in right[1][f]]
        edges.append(sorted(scope))
    deg=[0]*n
    for e in edges:
        assert len(set(e))==K and sum(v in planted for v in e)==q
        for v in e: deg[v]+=1
    assert set(deg)=={L}
    return edges,planted,{'n':n,'K':K,'R':q,'degree':L,'m_edges':M,'seed':seed,
      'proposal_steps_per_side':proposal_steps_per_side,
      'successful_switches_left':successful[0],'successful_switches_right':successful[1],
      'rejected_proposals_left':rejected[0],'rejected_proposals_right':rejected[1],
      'attempts_left':attempts[0],'attempts_right':attempts[1],
      'sampler':'cyclic biregular incidence start; symmetric bipartite 2-switch Markov chain run for a fixed number of proposals (rejections are self-loops); uniform stationary distribution on the connected realization space; finite-step output is not asserted mixed'}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--n',type=int,default=60); ap.add_argument('--K',type=int,default=12)
    ap.add_argument('--degree',type=int,default=7); ap.add_argument('--seed',type=int,default=2026122307)
    ap.add_argument('--proposals',default='0,3500,35000')
    ap.add_argument('--time-limit',type=float,default=30)
    ap.add_argument('--outdir',default='data/rewriting_regular')
    args=ap.parse_args(); outdir=ROOT/args.outdir; outdir.mkdir(parents=True,exist_ok=True)
    rows=[]
    for s in map(int,args.proposals.split(',')):
        t0=time.perf_counter(); edges,planted,meta=generate(args.n,args.K,args.degree,args.seed,s)
        gen_time=time.perf_counter()-t0
        n=args.n; R=args.K//2
        rr=[];cc=[];vv=[]
        for j,e in enumerate(edges):
            for v in e: rr.append(j);cc.append(v);vv.append(1.0)
        A=coo_matrix((vv,(rr,cc)),shape=(len(edges),n)).tocsr()
        t0=time.perf_counter()
        res=milp(c=np.zeros(n),integrality=np.ones(n,dtype=np.int8),bounds=Bounds(np.zeros(n),np.ones(n)),
          constraints=LinearConstraint(A,np.full(len(edges),R),np.full(len(edges),R)),
          options={'time_limit':args.time_limit,'mip_rel_gap':0.0})
        milp_time=time.perf_counter()-t0
        valid=False; dist=None
        if res.x is not None:
            z=np.rint(res.x).astype(int)
            valid=bool(all(int(z[e].sum())==R for e in edges))
            if valid: dist=int(sum(int(z[i]) != (1 if i in planted else 0) for i in range(n)))
        rank,offset,basis=gf2_affine_basis(n,[tuple(e) for e in edges],0)
        exact=None; exact_time=None
        if n<=63 and len(basis)<=26:
            masks=[sum(1<<v for v in e) for e in edges]
            stem=f'L{args.degree}_n{n}_proposals{s}_seed{args.seed}'
            inst=outdir/(stem+'.gf2.txt')
            with inst.open('w') as f:
                f.write(f'{n} {len(edges)} {len(basis)} {R}\n')
                f.write(' '.join(map(str,basis))+'\n')
                f.write(' '.join(map(str,masks))+'\n')
            import subprocess
            binary=ROOT/'code'/'exact_gf2_count_cpp'
            tt=time.perf_counter(); cp=subprocess.run([str(binary),str(inst)],check=True,capture_output=True,text=True)
            exact_time=time.perf_counter()-tt
            exact=int(cp.stdout.split('exact_solutions=')[1].splitlines()[0])
        stem=f'L{args.degree}_n{n}_proposals{s}_seed{args.seed}'
        instance={'n':n,'K':args.K,'R':R,'degree':args.degree,'m_edges':len(edges),'seed':args.seed,
          'planted':sorted(planted),'edges':edges,**meta}
        (outdir/(stem+'.json')).write_text(json.dumps(instance,indent=2))
        row={**meta,'generation_seconds':round(gen_time,6),'milp_status':int(res.status),
          'milp_message':str(res.message),'public_only_valid_preimage_found':valid,
          'milp_seconds':round(milp_time,6),'milp_nodes':None if getattr(res,'mip_node_count',None) is None else int(res.mip_node_count),
          'solution_hamming_distance_from_plant_posthoc':dist,'gf2_rank':rank,'gf2_nullity':len(basis),
          'gf2_candidate_count':str(1<<len(basis)),'exact_solution_count':exact,'exact_count_seconds':None if exact_time is None else round(exact_time,6),
          'instance_file':stem+'.json'}
        rows.append(row)
        print(json.dumps(row),flush=True)
    import csv
    out=outdir/'summary.csv'
    with out.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
