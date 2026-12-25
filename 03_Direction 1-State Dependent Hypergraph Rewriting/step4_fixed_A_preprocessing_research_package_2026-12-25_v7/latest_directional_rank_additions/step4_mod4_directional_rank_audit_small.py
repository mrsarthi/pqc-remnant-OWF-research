#!/usr/bin/env python3
"""Basis-invariant directional rank profile of the mod-4 MQ polar space.

For the n-dimensional space P(C)={V^T diag(c)V:c in row(A0)}, define
r(v)=rank span{P_i v : i=1..n}. This is invariant under changing the equation
basis. If r(v)=s, an equation-basis change can make n-s equations have
P_i v=0, so only s equations retain quadratic cross-terms in direction v.
We exhaust all nonzero v for small n and compare with random alternating
quadratic-form systems.
"""
import csv,random
from pathlib import Path
import numpy as np
OUT=Path('/mnt/data/step4_mod4_directional_rank_audit_small.csv')
SUM=Path('/mnt/data/step4_mod4_directional_rank_summary_small.csv')

def rref_null(A):
 M=(np.asarray(A,dtype=np.uint8)&1).copy();m,k=M.shape;piv=[];r=0
 for c in range(k):
  p=next((i for i in range(r,m) if M[i,c]),None)
  if p is None:continue
  M[[r,p]]=M[[p,r]]
  for i in range(m):
   if i!=r and M[i,c]:M[i]^=M[r]
  piv.append(c);r+=1
  if r==m:break
 free=[c for c in range(k) if c not in piv]
 V=np.zeros((k,len(free)),dtype=np.uint8)
 for j,c in enumerate(free):
  V[c,j]=1
  for i,p in enumerate(piv):V[p,j]=M[i,c]
 return V,r

def form_rows(c,V):
 d=V.shape[1];rows=[0]*d
 for a in range(d):
  for b in range(a+1,d):
   z=0
   for j in range(len(c)): z ^= int(c[j]&V[j,a]&V[j,b])
   if z:rows[a]|=1<<b;rows[b]|=1<<a
 return rows

def rank_vectors(vecs):
 piv={}
 for x in vecs:
  while x:
   p=x.bit_length()-1
   if p in piv:x^=piv[p]
   else:piv[p]=x;break
 return len(piv)

def apply_form(P,v):
 out=0
 for i,row in enumerate(P):
  if (row&v).bit_count()&1:out|=1<<i
 return out

def random_alt(n,rng):
 rows=[0]*n
 for i in range(n):
  for j in range(i+1,n):
   if rng.randrange(2):rows[i]|=1<<j;rows[j]|=1<<i
 return rows

def profile(forms,n):
 hist={}; mins=n+1; vals=[]
 for v in range(1,1<<n):
  rv=rank_vectors([apply_form(P,v) for P in forms])
  hist[rv]=hist.get(rv,0)+1; vals.append(rv); mins=min(mins,rv)
 return mins,hist,vals

def main():
 rng=random.Random(202612261315)
 configs=[(8,20),(10,12),(12,8),(14,4)]
 rows=[];summary=[]
 for n,reps in configs:
  k=2*n
  for rep in range(reps):
   while True:
    A0=np.array([[rng.randrange(2) for _ in range(k)] for __ in range(n)],dtype=np.uint8)
    V,rr=rref_null(A0)
    if rr==n:break
   cand=[form_rows(A0[i],V) for i in range(n)]
   ctrl=[random_alt(n,rng) for _ in range(n)]
   for label,forms in [('candidate',cand),('random_mq_control',ctrl)]:
    mn,hist,vals=profile(forms,n)
    row={'n':n,'k':k,'rep':rep,'system':label,'min_directional_rank':mn,
         'mean_directional_rank':sum(vals)/len(vals),'median_directional_rank':float(np.median(vals)),
         'directions_total':len(vals)}
    for r in range(15):row[f'directions_rank_{r}']=hist.get(r,0)
    rows.append(row)
   print('done',n,rep,'candidate_min',rows[-2]['min_directional_rank'],'control_min',rows[-1]['min_directional_rank'],flush=True)
  c=[x for x in rows if x['n']==n and x['system']=='candidate']
  q=[x for x in rows if x['n']==n and x['system']=='random_mq_control']
  summary.append({'n':n,'k':k,'matrices':reps,
    'candidate_mean_min_directional_rank':sum(x['min_directional_rank'] for x in c)/len(c),
    'random_control_mean_min_directional_rank':sum(x['min_directional_rank'] for x in q)/len(q),
    'candidate_mean_rank_over_all_directions':sum(x['mean_directional_rank'] for x in c)/len(c),
    'random_control_mean_rank_over_all_directions':sum(x['mean_directional_rank'] for x in q)/len(q),
    'candidate_min_values':';'.join(str(x['min_directional_rank']) for x in c),
    'random_control_min_values':';'.join(str(x['min_directional_rank']) for x in q)})
 for p,data in [(OUT,rows),(SUM,summary)]:
  with p.open('w',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(data[0].keys()));w.writeheader();w.writerows(data)
 print('SUMMARY');[print(x) for x in summary]
 print('wrote',OUT,SUM)
if __name__=='__main__':main()
