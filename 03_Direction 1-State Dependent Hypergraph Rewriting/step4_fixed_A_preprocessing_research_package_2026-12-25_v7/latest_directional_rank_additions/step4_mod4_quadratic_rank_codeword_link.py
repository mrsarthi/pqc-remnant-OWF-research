#!/usr/bin/env python3
"""Fast Gray-code link between polar-form combination rank and row-code weight."""
from __future__ import annotations
import csv, random
from pathlib import Path
import numpy as np
OUT=Path('/mnt/data/step4_mod4_quadratic_rank_codeword_link.csv')
SUM=Path('/mnt/data/step4_mod4_quadratic_rank_codeword_summary.csv')

def null_basis(A):
    A=(np.array(A,dtype=np.uint8)&1).copy();m,k=A.shape;piv=[];r=0
    for c in range(k):
        p=next((i for i in range(r,m) if A[i,c]),None)
        if p is None:continue
        A[[p,r]]=A[[r,p]]
        for i in range(m):
            if i!=r and A[i,c]:A[i]^=A[r]
        piv.append(c);r+=1
        if r==m:break
    free=[c for c in range(k) if c not in piv]
    V=np.zeros((k,len(free)),dtype=np.uint8)
    for j,c in enumerate(free):
        V[c,j]=1
        for i,pcol in enumerate(piv):V[pcol,j]=A[i,c]
    return V,len(piv)

def bitrank(rows):
    piv={}
    for x in rows:
        while x:
            p=x.bit_length()-1
            if p in piv:x^=piv[p]
            else:piv[p]=x;break
    return len(piv)

def matrix_rows(a,V):
    d=V.shape[1];out=[0]*d
    for r in range(d):
        for c in range(r+1,d):
            v=0
            for j in range(len(a)):
                if a[j] and V[j,r] and V[j,c]:v^=1
            if v:out[r]|=1<<c;out[c]|=1<<r
    return out

def arr_to_int(a):
    z=0
    for i,v in enumerate(a):
        if v:z|=1<<i
    return z

def main():
    rng=random.Random(20261226)
    configs=[(8,40),(10,25),(12,12),(14,4),(16,1)]
    out=[];summ=[]
    for n,reps in configs:
        k=2*n;d=n;minw_all=[];minr_all=[]
        for rep in range(reps):
            while True:
                A0=np.array([[rng.randrange(2) for _ in range(k)] for __ in range(n)],dtype=np.uint8)
                V,rA=null_basis(A0)
                if rA==n:break
            rowints=[arr_to_int(A0[i]) for i in range(n)]
            Pi=[matrix_rows(A0[i],V) for i in range(n)]
            cur_a=0;curP=[0]*d;best_w=k+1;best_r=d+1;at_min=[];arg=0
            prev_gray=0
            for t in range(1,1<<n):
                gray=t^(t>>1);diff=gray^prev_gray;i=(diff&-diff).bit_length()-1
                cur_a ^= rowints[i]
                for r in range(d):curP[r]^=Pi[i][r]
                w=cur_a.bit_count();rr=bitrank(curP)
                if w<best_w:best_w=w;at_min=[rr]
                elif w==best_w:at_min.append(rr)
                if rr<best_r:best_r=rr;arg=gray
                prev_gray=gray
            out.append({'n':n,'k':k,'rep':rep,'min_rowcode_weight':best_w,
                        'min_polar_combination_rank':best_r,
                        'minrank_at_minweight':min(at_min),
                        'mean_rank_at_minweight':sum(at_min)/len(at_min),
                        'num_minweight_codewords':len(at_min),'num_nonzero_combinations':(1<<n)-1,
                        'lambda_minrank':arg})
            minw_all.append(best_w);minr_all.append(best_r)
        summ.append({'n':n,'k':k,'d':d,'matrices':reps,
          'mean_min_rowcode_weight':sum(minw_all)/reps,
          'mean_min_polar_rank':sum(minr_all)/reps,
          'min_polar_rank_values':';'.join(map(str,minr_all)),
          'mean_relative_min_code_distance':sum(minw_all)/(reps*k)})
    for p,data in [(OUT,out),(SUM,summ)]:
        with p.open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(data[0].keys()));w.writeheader();w.writerows(data)
    print('SUMMARY')
    for x in summ:print(x)
    print('wrote',OUT,SUM)
if __name__=='__main__':main()
