from __future__ import annotations
from pathlib import Path
from collections import Counter,defaultdict
import hashlib, importlib.util, json, random, sys, time
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'data'; OUT.mkdir(parents=True,exist_ok=True)
spec=importlib.util.spec_from_file_location('original_model',ROOT/'model'/'original_compact_population_v2.py')
model=importlib.util.module_from_spec(spec); sys.modules['original_model']=model; spec.loader.exec_module(model)
OFFSETS=[1,3,5]; COSTS=[1,2,3]

def states(N,Q): return [(u,s,z,0) for u in range(N) for s in (-1,1) for z in range(Q+1)]
def pairs(N,Q):
    ss=states(N,Q)
    return [(ss[i],ss[j]) for i in range(len(ss)) for j in range(i,len(ss))]
def canon(x): return tuple(sorted((tuple(k),int(v)) for k,v in x.items() if v))
def serialize(obj): return json.dumps(obj,separators=(',',':'),sort_keys=True).encode()
def pub_from_seed(seed): return Ed25519PrivateKey.from_private_bytes(seed).public_key().public_bytes_raw().hex()
def state_seed(st): return hashlib.sha256(b'STATE-V1|'+serialize(list(st))).digest()
def ancestry_seed(hist): return hashlib.sha256(b'ANCESTRY-V1|'+serialize(hist)).digest()

def instrument(pair,N,Q,D,T):
    particles=[{'id':'init0','state':pair[0],'hist':['init0']},{'id':'init1','state':pair[1],'hist':['init1']}]
    next_id=0; pruned=[]; dag=[]
    for gen in range(T):
        by=defaultdict(list)
        for p in particles: by[p['state'][0]].append(p)
        nxt=[]
        for u in sorted(by):
            grp=sorted(by[u],key=lambda p:p['state']); i=0
            while i+1<len(grp):
                p1,p2=grp[i],grp[i+1]; kids,_=model.pair_children(u,p1['state'][1],p1['state'][2],p1['state'][3],p2['state'][1],p2['state'][2],p2['state'][3],N,Q,D,OFFSETS,COSTS)
                for j,k in enumerate(kids):
                    ident=f'g{gen}p{next_id}'; next_id+=1; h=['pair',gen,j,p1['hist'],p2['hist']]
                    nxt.append({'id':ident,'state':k,'hist':h}); dag.append({'id':ident,'parents':[p1['id'],p2['id']],'type':'pair','branch':j,'state':list(k)})
                i+=2
            if i<len(grp):
                p=grp[i]; kids,_=model.single_particle_children(p['state'][0],p['state'][1],p['state'][2],p['state'][3],N,Q,D,OFFSETS,COSTS)
                for j,k in enumerate(kids):
                    ident=f'g{gen}p{next_id}'; next_id+=1; h=['single',gen,j,p['hist']]
                    nxt.append({'id':ident,'state':k,'hist':h}); dag.append({'id':ident,'parents':[p['id']],'type':'single','branch':j,'state':list(k)})
                i+=1
        particles=nxt
    counts=Counter(p['state'] for p in particles)
    return particles,canon(counts),dag

def analyze(cfg):
    N,Q,D,T=cfg; ps=pairs(N,Q); outputs={}; singleton=[]; zero=multi=0; duplicate_state_keys=duplicate_ancestry_keys=0; key_by_state={}; key_by_hist={}
    started=time.perf_counter()
    for pair in ps:
        final,out,dag=instrument(pair,N,Q,D,T); outputs[pair]=out
        if not final: zero+=1
        elif len(final)==1:
            singleton.append((pair,final[0],final[0]['hist']))
            stkey=pub_from_seed(state_seed(final[0]['state'])); hkey=pub_from_seed(ancestry_seed(final[0]['hist']))
            key_by_state.setdefault(stkey,0); key_by_state[stkey]+=1; key_by_hist.setdefault(hkey,0); key_by_hist[hkey]+=1
        else: multi+=1
    groups=Counter(outputs.values()); target=singleton[0] if singleton else None
    attack_state=attack_hist=0; state_match=hist_match=0
    if target:
        registered_state=pub_from_seed(state_seed(target[1]['state'])); registered_hist=pub_from_seed(ancestry_seed(target[2])); target_output=instrument(target[0],N,Q,D,T)[1]
        for pair in ps:
            final,_,_=instrument(pair,N,Q,D,T)
            attack_state+=1; attack_hist+=1
            if len(final)==1 and canon(Counter(p['state'] for p in final))==target_output:
                if pub_from_seed(state_seed(final[0]['state']))==registered_state: state_match+=1
                if pub_from_seed(ancestry_seed(final[0]['hist']))==registered_hist: hist_match+=1
    return {'config':cfg,'canonical_inputs':len(ps),'zero_survivor':zero,'singleton_survivor':len(singleton),'multiple_survivor':multi,'singleton_probability':len(singleton)/len(ps),'distinct_outputs':len(groups),'max_output_preimages':max(groups.values()),'duplicate_state_public_keys':sum(v-1 for v in key_by_state.values() if v>1),'duplicate_ancestry_public_keys':sum(v-1 for v in key_by_hist.values() if v>1),'attack_histories_available':{'candidate_derivations':attack_state,'state_matches':state_match,'ancestry_matches':hist_match},'runtime_seconds':time.perf_counter()-started,'public_key_scheme':'Ed25519; SHA-256(seed derivation)'}

def main():
    rows=[analyze(c) for c in ((2,7,12,1),(2,7,12,2),(2,7,12,3),(3,7,12,2))]
    rng=random.Random(20261219); control=[pub_from_seed(rng.randbytes(32)) for _ in range(1000)]
    payload={'rows':rows,'random_key_control':{'count':len(control),'duplicate_public_keys':len(control)-len(set(control)),'seed':20261219},'limitations':'Small exhaustive controls; Ed25519 is imported control only.'}
    (OUT/'results.json').write_text(json.dumps(payload,indent=2),encoding='utf8'); print(json.dumps(payload,indent=2))
if __name__=='__main__': main()
