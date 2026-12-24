#!/usr/bin/env python3
"""Extend the 16 k=20 (n=4,ell=5) samples from support<=6 to <=7 and merge 8 fresh <=7 samples."""
from pathlib import Path
import json, math, numpy as np
from signed_relation_spectrum import support_relation_counts
base=Path(__file__).parent
p6=json.load(open(base/'signed_relation_spectrum_k20.json'))
p7=json.load(open(base/'signed_relation_spectrum_k20_w7.json'))
rows=[]
for r in p6['instances']:
    A=np.array(r['A'],dtype=np.int16)
    w7=support_relation_counts(A,20,5,7)[-1]
    nr=dict(r)
    nr['support_spectrum']=r['support_spectrum']+[w7]
    nr['partial_C2_up_to_max_weight']=sum(s['C2_contribution'] for s in nr['support_spectrum'])
    nr['partial_C2_fraction']=nr['partial_C2_up_to_max_weight']/nr['C2']
    rows.append(nr)
for r in p7['instances']:
    rows.append(r)
C2=np.array([r['C2'] for r in rows],float)
img=np.array([r['image_ratio'] for r in rows],float)
part=np.array([r['partial_C2_up_to_max_weight'] for r in rows],float)
byw={}
for w in range(1,8):
    vals=np.array([next(s['C2_contribution'] for s in r['support_spectrum'] if s['support_weight']==w) for r in rows],float)
    byw[str(w)]={'sample_mean':float(vals.mean()),'theoretical_mean':math.comb(20,w)/2,
                 'sample_sd':float(vals.std(ddof=1)),
                 'corr_with_total_C2':float(np.corrcoef(vals,C2)[0,1]),
                 'corr_with_image_ratio':float(np.corrcoef(vals,img)[0,1]),
                 'nonzero_instances':int(np.count_nonzero(vals))}
mins=[]
for r in rows:
    mins.append(next((s['support_weight'] for s in r['support_spectrum'] if s['kernel_relations']>0),None))
from collections import Counter
hist=Counter(mins)
merged={'metadata':{'n':4,'ell':5,'k':20,'q':32,'N':1<<20,'instances':len(rows),'max_weight':7,
                    'source_campaigns':['16 original matrices seeded 20261227 (extended to w=7)','8 matrices seeded 20261228'],
                    'method':'exact support-spectrum enumeration through w=7; full domain map exactly evaluated'},
        'summary':{'C2_mean':float(C2.mean()),'C2_sd':float(C2.std(ddof=1)),
                   'image_ratio_mean':float(img.mean()),'image_ratio_sd':float(img.std(ddof=1)),
                   'partial_C2_mean':float(part.mean()),'partial_C2_expected':sum(math.comb(20,w)/2 for w in range(1,8)),
                   'partial_C2_mean_fraction':float(np.mean(part/C2)),
                   'corr_partial_C2_vs_total_C2':float(np.corrcoef(part,C2)[0,1]),
                   'corr_total_C2_vs_image_ratio':float(np.corrcoef(C2,img)[0,1]),
                   'minimum_relation_support_histogram':{str(k):v for k,v in sorted(hist.items(),key=lambda z:(z[0] is None,z[0] or 0))}},
        'by_support':byw,'instances':rows}
out=base/'signed_relation_spectrum_k20_w7_merged.json'
out.write_text(json.dumps(merged,indent=2))
print(json.dumps({k:v for k,v in merged.items() if k!='instances'},indent=2))
