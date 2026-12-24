from pathlib import Path
import importlib.util, itertools, json, time, tracemalloc, sys

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('population_model',ROOT/'model_source.py')
model=importlib.util.module_from_spec(spec); sys.modules['population_model']=model; spec.loader.exec_module(model)

def initial_states(N,Q):
    return [(u,s,z,0) for u in range(N) for s in (-1,1) for z in range(Q+1)]

def run_pair(pair,T,params):
    return model.run_explicit(pair,T,params)['final_counts']

def encode(counts): return tuple(sorted((tuple(k),int(v)) for k,v in counts.items() if v))
def initial_counts(pair):
    counts={}
    for state in pair: counts[state]=counts.get(state,0)+1
    return counts

def exhaustive(N,Q,D,T):
    params=(N,Q,D,[1,3,5],[1,2,3]); states=initial_states(N,Q); records=[]; groups={}
    started=time.perf_counter(); tracemalloc.start()
    for a in states:
        for b in states:
            target=encode(run_pair([a,b],T,params)); key=target
            groups[key]=groups.get(key,0)+1
            records.append({'initial':[a,b],'final':target})
    _,peak=tracemalloc.get_traced_memory(); tracemalloc.stop()
    return {'N':N,'Q':Q,'D_MAX':D,'T':T,'initial_states':len(states),'ordered_inputs':len(records),
            'distinct_outputs':len(groups),'min_preimages':min(groups.values()),
            'max_preimages':max(groups.values()),'mean_preimages':sum(groups.values())/len(groups),
            'runtime_seconds':time.perf_counter()-started,'peak_memory_bytes':peak,'records':records,'groups':groups,'params':params}

def verify_aggregation(result):
    params=result['params']; checks=[]
    for row in result['records']:
        explicit=model.run_explicit(row['initial'],result['T'],params)['final_counts']
        aggregate=model.run_aggregate(initial_counts(row['initial']),result['T'],params)['final_counts']
        checks.append(encode(explicit)==encode(aggregate))
    return {'checks':len(checks),'exact_matches':sum(checks),'all_exact':all(checks)}

def attacks(result):
    target=next(iter(result['groups']))
    first=next(r for r in result['records'] if r['final']==target)
    # Any-preimage exhaustive attack.
    examined=0
    for row in result['records']:
        examined+=1
        if row['final']==target: break
    # DP/state aggregation: cache final outputs by ordered initial pair.
    dp_entries=len(result['groups'])
    # MITM bookkeeping: exact midpoint states; no invented shortcut.
    params=result['params']; mid=result['T']//2; midpoint={}
    for row in result['records']:
        pop=initial_counts(row['initial'])
        state=model.run_aggregate(pop,mid,params)['final_counts']
        midpoint.setdefault(encode(state),0); midpoint[encode(state)]+=1
    # Independent particle paths cannot be used as a global attack when pairing changes.
    independent_mismatch=0
    for row in result['records']:
        a,b=row['initial']; pa=model.run_explicit([a],result['T'],params)['final_counts']; pb=model.run_explicit([b],result['T'],params)['final_counts']
        merged=dict(pa)
        for k,v in pb.items(): merged[k]=merged.get(k,0)+v
        if encode(merged)!=row['final']: independent_mismatch+=1
    return {'target_preimage_found':True,'examined_inputs':examined,'any_preimage':first['initial'],
            'dp_distinct_outputs':dp_entries,'mitm_midpoint_states':len(midpoint),
            'independent_path_mismatches':independent_mismatch,'ordered_inputs':len(result['records'])}

def main():
    all_rows=[]; all_attacks=[]; validations=[]
    for cfg in ((2,7,12,2),(2,7,12,3),(3,7,12,2)):
        result=exhaustive(*cfg); validations.append(verify_aggregation(result)); all_attacks.append(attacks(result))
        summary={k:v for k,v in result.items() if k not in ('records','groups','params')}; all_rows.append(summary)
        raw={'summary':summary,'validation':validations[-1],'attacks':all_attacks[-1],'groups':{str(k):v for k,v in result['groups'].items()}}
        (ROOT/'data'/f'N{cfg[0]}_Q{cfg[1]}_T{cfg[3]}.json').write_text(json.dumps(raw,indent=2),encoding='utf8')
    payload={'model_source':'model_source.py','fixed_offsets':[1,3,5],'fixed_edge_costs':[1,2,3],'rows':all_rows,'validations':validations,'attacks':all_attacks}
    (ROOT/'data'/'population_audit_summary.json').write_text(json.dumps(payload,indent=2),encoding='utf8')
    print(json.dumps(payload,indent=2))
if __name__=='__main__': main()
