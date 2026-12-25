#!/usr/bin/env python3
"""Efficient exact rank diagnostics for F_A^T (GF(2)).

Measures two restrictive representation classes for selected output bits:
  (1) truth-table communication-matrix rank for a balanced input split,
      a lower bound on width of an OBDD / fixed variable-order deterministic
      read-once branching program;
  (2) ANF coefficient-matrix rank across a split, a lower bound on width of
      an ordered read-once oblivious algebraic branching program (ROABP).
Also measures rank(P^T)=|Im(F_A^T)| for the deterministic transition matrix.
These are finite-instance, restricted-model diagnostics, not general circuit
or quantum lower bounds.
"""
from __future__ import annotations
import argparse,csv,random,statistics,math
import numpy as np

def build_map(n,ell,A):
    # Stream one input bit at a time to avoid an N-by-k materialized bit matrix.
    k=n*ell; N=1<<k; mask=(1<<ell)-1
    xs=np.arange(N,dtype=np.uint64)
    out=np.zeros(N,dtype=np.uint64)
    for r in range(n):
        acc=np.zeros(N,dtype=np.int64)
        for j,coef in enumerate(A[r]):
            if coef:
                acc -= (((xs>>j)&1).astype(np.int64) * int(coef))
        out |= (acc & mask).astype(np.uint64) << (r*ell)
    return out.astype(np.int64)

def random_map(k,seed):
    N=1<<k; rng=np.random.default_rng(seed)
    f=rng.integers(0,N,size=N,dtype=np.int64); f[0]=0
    return f

def anf_coeff(values,k,bit):
    c=((values>>bit)&1).astype(np.uint8).copy()
    step=1
    for i in range(k):
        a=c.reshape(-1,2*step)
        a[:,step:] ^= a[:,:step]
        step*=2
    return c

def gf2_rank_matrix(M):
    # Pack rows as Python ints; elimination is over GF(2).
    packed=np.packbits(M.astype(np.uint8),axis=1,bitorder='little')
    basis={}
    for row in packed:
        v=int.from_bytes(row.tobytes(),'little')
        while v:
            p=v.bit_length()-1
            old=basis.get(p)
            if old is None:
                basis[p]=v; break
            v ^= old
    return len(basis)

def partition_grid(k,order):
    h=k//2; left=order[:h]; right=order[h:]
    nl=1<<h; nr=1<<(k-h)
    li=np.zeros(nl,dtype=np.int64); ri=np.zeros(nr,dtype=np.int64)
    L=np.arange(nl,dtype=np.int64); R=np.arange(nr,dtype=np.int64)
    for t,bit in enumerate(left): li |= ((L>>t)&1)<<bit
    for t,bit in enumerate(right): ri |= ((R>>t)&1)<<bit
    return li[:,None] | ri[None,:]

def gen_orders(k,count,seed,exhaustive=False):
    h=k//2
    if exhaustive:
        import itertools
        # One order for every distinct left subset; order within halves fixed.
        orders=[]
        for left in itertools.combinations(range(k),h):
            L=list(left); S=set(L); R=[i for i in range(k) if i not in S]
            orders.append(L+R)
        return orders
    rng=random.Random(seed); orders=[list(range(k)),list(range(0,k,2))+list(range(1,k,2))]
    seen={tuple(x) for x in orders}
    while len(orders)<count:
        p=list(range(k)); rng.shuffle(p)
        if tuple(p) not in seen: seen.add(tuple(p)); orders.append(p)
    return orders

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--configs',default='2,6;2,8;3,6')
    ap.add_argument('--matrices',type=int,default=2)
    ap.add_argument('--max-t',type=int,default=3)
    ap.add_argument('--orders',type=int,default=6)
    ap.add_argument('--seed',type=int,default=20261225)
    ap.add_argument('--anf-max-k',type=int,default=16)
    ap.add_argument('--all-partitions-max-k',type=int,default=12)
    ap.add_argument('--out',default='/mnt/data/step4_global_representation_rank_audit.csv')
    a=ap.parse_args(); configs=[tuple(map(int,z.split(','))) for z in a.configs.split(';')]
    rows=[]
    for n,ell in configs:
        k=n*ell
        if k>20: continue
        q=1<<ell; N=1<<k
        for case in range(a.matrices):
            rng=random.Random(a.seed+100003*case+1009*k+17*n)
            A=[[rng.randrange(q) for _ in range(k)] for _ in range(n)]
            funcs=[('candidate',build_map(n,ell,A)),('random_fixed_zero',random_map(k,a.seed+900001+100003*case+1009*k+17*n))]
            for typ,f in funcs:
                exhaustive=(k<=a.all_partitions_max_k)
                orders=gen_orders(k,a.orders,a.seed+case*77+k*13+(0 if typ=='candidate' else 99991),exhaustive)
                cur=np.arange(N,dtype=np.int64)
                for t in range(1,a.max_t+1):
                    cur=f[cur]
                    im=int(np.unique(cur).size)
                    bits=sorted(set([0,k//2,k-1]))
                    for ob in bits:
                        c=anf_coeff(cur,k,ob) if k<=a.anf_max_k else None
                        comm=[]; coef=[]
                        for oi,order in enumerate(orders):
                            grid=partition_grid(k,order)
                            cm=gf2_rank_matrix(((cur[grid]>>ob)&1))
                            comm.append(cm)
                            if c is not None:
                                coef.append(gf2_rank_matrix(c[grid]))
                        # Save individual ranks, enough to reconstruct min over sampled/exhaustive partitions.
                        for oi,order in enumerate(orders):
                            rows.append(dict(map_type=typ,n=n,ell=ell,k=k,case=case,T=t,output_bit=ob,
                                             partition_id=oi,partition_count=len(orders),exhaustive_partitions=int(exhaustive),
                                             transition_rank=im,transition_rank_fraction=im/N,
                                             truth_comm_rank=comm[oi],truth_comm_rank_max=1<<(k//2),
                                             anf_coeff_rank=(coef[oi] if coef else ''),anf_coeff_rank_max=(1<<(k//2) if coef else '')))
                    print(f'{typ} n={n} ell={ell} k={k} case={case} T={t} image={im}/{N} partitions={len(orders)}')
    with open(a.out,'w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print('wrote',a.out,'rows',len(rows))
    for typ in ('candidate','random_fixed_zero'):
      rr=[r for r in rows if r['map_type']==typ]
      print('\n',typ)
      for t in range(1,a.max_t+1):
        z=[r for r in rr if r['T']==t]
        if z:
          by=[]
          keys=set((r['n'],r['ell'],r['case'],r['output_bit']) for r in z)
          for key in keys:
            zz=[r for r in z if (r['n'],r['ell'],r['case'],r['output_bit'])==key]
            by.append((min(x['truth_comm_rank'] for x in zz),min([int(x['anf_coeff_rank']) for x in zz if x['anf_coeff_rank']!=''] or [0])))
          print('T',t,'mean min truth-rank fraction',round(statistics.mean(x[0]/(1<<(int(z[0]['k'])//2)) for x in by),4),
                'mean min ANF-rank fraction',round(statistics.mean(x[1]/(1<<(int(z[0]['k'])//2)) for x in by if x[1]),4) if any(x[1] for x in by) else 'n/a')
if __name__=='__main__': main()
