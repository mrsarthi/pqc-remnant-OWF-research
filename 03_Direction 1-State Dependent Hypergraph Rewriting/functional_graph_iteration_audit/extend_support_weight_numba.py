#!/usr/bin/env python3
from numba import njit
import numpy as np

@njit(cache=True)
def count_relations_weight(A,k,ell,w):
    n=A.shape[0]; q=1<<ell; sign_count=1<<(w-1)
    zero=0; supports_nonzero=0; max_per_support=0; total=0
    for mask in range(1,1<<k):
        tmp=mask; pc=0
        while tmp:
            tmp &= tmp-1; pc += 1
        if pc!=w: continue
        idx=np.empty(w,dtype=np.int64); p=0
        for j in range(k):
            if (mask>>j)&1:
                idx[p]=j; p+=1
        hits=0
        for s in range(sign_count):
            allzero=True
            for r in range(n):
                acc=A[r,idx[0]]
                for j in range(1,w):
                    sign=1 if ((s>>(j-1))&1)==0 else -1
                    acc += sign*A[r,idx[j]]
                if acc%q != 0:
                    allzero=False; break
            if allzero: hits+=1
        zero+=hits; total+=sign_count
        if hits>0:
            supports_nonzero+=1
            if hits>max_per_support: max_per_support=hits
    return total,zero,supports_nonzero,max_per_support

if __name__=='__main__':
    import json, math, time
    from pathlib import Path
    base=Path(__file__).parent
    p6=json.load(open(base/'signed_relation_spectrum_k20.json'))
    p7=json.load(open(base/'signed_relation_spectrum_k20_w7.json'))
    rows=[]
    t=time.time()
    for r in p6['instances']:
        A=np.array(r['A'],dtype=np.int64)
        total,zero,ns,mx=count_relations_weight(A,20,5,7)
        w7={'support_weight':7,'candidate_signed_classes':total,'kernel_relations':zero,
            'kernel_relation_rate':zero/total,'theoretical_expected_relations':total/(1<<20),
            'C2_contribution':zero*(1<<13),'theoretical_expected_C2_contribution':math.comb(20,7)/2,
            'supports_with_at_least_one_relation':ns,'max_relations_on_one_support':mx}
        nr=dict(r); nr['support_spectrum']=r['support_spectrum']+[w7]
        nr['partial_C2_up_to_max_weight']=sum(s['C2_contribution'] for s in nr['support_spectrum'])
        nr['partial_C2_fraction']=nr['partial_C2_up_to_max_weight']/nr['C2']
        rows.append(nr)
        print('extended',r['rep'],zero,'relations; elapsed',round(time.time()-t,1),flush=True)
    for r in p7['instances']: rows.append(r)
    import numpy as np
    from collections import Counter
    C2=np.array([r['C2'] for r in rows],float); img=np.array([r['image_ratio'] for r in rows],float)
    part=np.array([r['partial_C2_up_to_max_weight'] for r in rows],float)
    byw={}
    for w in range(1,8):
        vals=np.array([next(s['C2_contribution'] for s in r['support_spectrum'] if s['support_weight']==w) for r in rows],float)
        byw[str(w)]={'sample_mean':float(vals.mean()),'theoretical_mean':math.comb(20,w)/2,
                     'sample_sd':float(vals.std(ddof=1)),'corr_with_total_C2':float(np.corrcoef(vals,C2)[0,1]),
                     'corr_with_image_ratio':float(np.corrcoef(vals,img)[0,1]),'nonzero_instances':int(np.count_nonzero(vals))}
    mins=[next((s['support_weight'] for s in r['support_spectrum'] if s['kernel_relations']>0),None) for r in rows]
    hist=Counter(mins)
    merged={'metadata':{'n':4,'ell':5,'k':20,'q':32,'N':1<<20,'instances':len(rows),'max_weight':7,
                        'source_campaigns':['16 original matrices seeded 20261227 (extended to w=7)','8 matrices seeded 20261228'],
                        'method':'exact support-spectrum enumeration through w=7; full domain map exactly evaluated'},
            'summary':{'C2_mean':float(C2.mean()),'C2_sd':float(C2.std(ddof=1)),'image_ratio_mean':float(img.mean()),'image_ratio_sd':float(img.std(ddof=1)),
                       'partial_C2_mean':float(part.mean()),'partial_C2_expected':sum(math.comb(20,w)/2 for w in range(1,8)),
                       'partial_C2_mean_fraction':float(np.mean(part/C2)),'corr_partial_C2_vs_total_C2':float(np.corrcoef(part,C2)[0,1]),
                       'corr_total_C2_vs_image_ratio':float(np.corrcoef(C2,img)[0,1]),
                       'minimum_relation_support_histogram':{str(k):v for k,v in sorted(hist.items(),key=lambda z:(z[0] is None,z[0] or 0))}},
            'by_support':byw,'instances':rows}
    out=base/'signed_relation_spectrum_k20_w7_merged.json'; out.write_text(json.dumps(merged,indent=2))
    print(json.dumps({k:v for k,v in merged.items() if k!='instances'},indent=2))
