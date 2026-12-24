from __future__ import annotations
from pathlib import Path
from collections import defaultdict,Counter
import importlib.util,json,sys,time

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'data'; OUT.mkdir(parents=True,exist_ok=True)
spec=importlib.util.spec_from_file_location('original_model',ROOT/'model'/'original_compact_population_v2.py')
model=importlib.util.module_from_spec(spec); sys.modules['original_model']=model; spec.loader.exec_module(model)
OFFSETS=[1,3,5]; COSTS=[1,2,3]

def states(N,Q): return [(u,s,z,0) for u in range(N) for s in (-1,1) for z in range(Q+1)]
def pairs(N,Q):
    ss=states(N,Q); return [(ss[i],ss[j]) for i in range(len(ss)) for j in range(i,len(ss))]
def enc(c): return tuple(sorted((tuple(k),int(v)) for k,v in c.items() if v))

def run(pair,N,Q,D,T):
    particles=[{'id':'init0','state':pair[0],'hist':['init0']},{'id':'init1','state':pair[1],'hist':['init1']}]
    logs=[]; next_id=0; pruned_total=0
    for gen in range(T):
        by=defaultdict(list)
        for p in particles: by[p['state'][0]].append(p)
        nxt=[]; generated=0; pair_events=0; pair_consumed=0; pair_decay=0; single_events=0; single_decay=0
        for u in sorted(by):
            grp=sorted(by[u],key=lambda p:p['state']); i=0
            while i+1<len(grp):
                p1,p2=grp[i],grp[i+1]; pair_events+=1; pair_consumed+=2
                # Count generated and decay decisions directly from the original child function.
                raw_count=min(2,(3*model.L_Q((p1['state'][2]+5*p2['state'][2]+11*(u+1)+7*(p1['state'][1]<0)+13*(p2['state'][1]<0))%(Q+1),Q))//(Q+1))
                kids,discarded=model.pair_children(u,p1['state'][1],p1['state'][2],p1['state'][3],p2['state'][1],p2['state'][2],p2['state'][3],N,Q,D,OFFSETS,COSTS)
                generated+=raw_count; pair_decay+=discarded
                for j,k in enumerate(kids):
                    ident=f'g{gen}p{next_id}'; next_id+=1
                    nxt.append({'id':ident,'state':k,'hist':['pair',gen,j,p1['hist'],p2['hist']]})
                i+=2
            if i<len(grp):
                p=grp[i]; single_events+=1; z=p['state'][2]; raw_count=min(2,(2*z)//(Q+1))
                kids,discarded=model.single_particle_children(p['state'][0],p['state'][1],p['state'][2],p['state'][3],N,Q,D,OFFSETS,COSTS)
                generated+=raw_count; single_decay+=discarded
                for j,k in enumerate(kids):
                    ident=f'g{gen}p{next_id}'; next_id+=1
                    nxt.append({'id':ident,'state':k,'hist':['single',gen,j,p['hist']]})
                i+=1
        logs.append({'generation':gen+1,'population_before_branching':len(particles),'children_generated':generated,'pair_events':pair_events,'particles_consumed_by_pairing':pair_consumed,'children_eliminated_by_decay_pair':pair_decay,'children_eliminated_by_decay_single':single_decay,'children_eliminated_by_decay':pair_decay+single_decay,'particles_carried_forward':len(nxt),'single_events':single_events,'population_after_pruning':len(nxt)})
        pruned_total+=pair_decay+single_decay; particles=nxt
    return {'final_population':len(particles),'final_states':enc(Counter(p['state'] for p in particles)),'survivors':[{'id':p['id'],'state':list(p['state']),'ancestry':p['hist']} for p in particles],'generation_log':logs,'total_decay_eliminated':pruned_total}

def analyze(N,Q,D,T,include_runs=True):
    ps=pairs(N,Q); counts=Counter(); totals=Counter(); runs=[]; started=time.perf_counter()
    for pair in ps:
        r=run(pair,N,Q,D,T); k=r['final_population']; counts[k]+=1
        for log in r['generation_log']:
            for field in ('population_before_branching','children_generated','children_eliminated_by_decay','particles_consumed_by_pairing','particles_carried_forward'): totals[field]+=log[field]
        if include_runs: runs.append({'initial':[list(pair[0]),list(pair[1])],**r})
    return {'N':N,'Q':Q,'D_MAX':D,'T':T,'canonical_inputs':len(ps),'zero_survivors':counts[0],'singleton_survivors':counts[1],'multiple_survivors':sum(v for k,v in counts.items() if k>=2),'singleton_probability':counts[1]/len(ps),'population_size_distribution':dict(sorted(counts.items())),'aggregate_generation_totals':dict(totals),'runtime_seconds':time.perf_counter()-started,'runs':runs}

def main():
    baseline=[]
    for cfg in ((2,7,12,1),(2,7,12,2),(2,7,12,3),(3,7,12,2)):
        r=analyze(*cfg,include_runs=True); baseline.append(r); (OUT/f'baseline_N{cfg[0]}_Q{cfg[1]}_T{cfg[3]}.json').write_text(json.dumps(r,indent=2),encoding='utf8')
    sensitivity=[]
    for D in (4,6,8,10,12,14,16,20,24):
        for T in (1,2,3,4,5): sensitivity.append({k:v for k,v in analyze(2,7,D,T,include_runs=False).items() if k!='runs'})
    payload={'baseline':[{k:v for k,v in r.items() if k!='runs'} for r in baseline],'sensitivity':sensitivity,'model_source':'model/original_compact_population_v2.py','rules_unchanged':True}
    (OUT/'results.json').write_text(json.dumps(payload,indent=2),encoding='utf8'); print(json.dumps(payload,indent=2))
if __name__=='__main__': main()
