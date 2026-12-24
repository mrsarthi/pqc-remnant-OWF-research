from __future__ import annotations
from pathlib import Path
from collections import Counter
import json, math, random, time

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'data'; OUT.mkdir(parents=True,exist_ok=True)
K=16; MOD=64; KEYMOD=65537

def public_key(private_repr): return (37*private_repr+11)%KEYMOD

def execution(rng, arrangement, delta=0, fixed_destination=7):
    genuine=rng.randrange(K)
    gd=fixed_destination if arrangement=='fixed_genuine' else rng.randrange(MOD)
    rows=[]
    for i in range(K):
        dest=gd if i==genuine else rng.randrange(MOD)
        noise=rng.choice((-1,0,1)); signal=(dest+(delta if i==genuine else 0)+noise)%MOD
        private_repr=(dest*131+signal*17+i)%KEYMOD
        rows.append({'index':i,'destination':dest,'signal':signal,'private_repr':private_repr})
    return genuine,rows

def visible_score(row): return row['signal']-row['destination']
def signal_attack(rows):
    scores=[abs(visible_score(r)) for r in rows]; return min(range(K),key=lambda i:scores[i])
def leakage_attack(rows,delta):
    return min(range(K),key=lambda i:abs(((rows[i]['signal']-rows[i]['destination']-delta+MOD//2)%MOD)-MOD//2))
def key_attack(rows,registered):
    matches=[r['index'] for r in rows if public_key(r['private_repr'])==registered]
    return matches[0] if matches else None

def run_arrangement(arrangement,delta,executions=10000,seed=20261219):
    rng=random.Random(seed); correct=signal_correct=0; recurrence=[]; records=[]
    previous=None
    for _ in range(executions):
        genuine,rows=execution(rng,arrangement,delta); pred=leakage_attack(rows,delta)
        correct+=pred==genuine; signal_correct+=signal_attack(rows)==genuine
        recurrence.append(rows[genuine]['destination']); records.append((genuine,rows))
        previous=rows
    counts=Counter(recurrence)
    return {'arrangement':arrangement,'delta':delta,'executions':executions,'candidates':K,
            'random_baseline':1/K,'leakage_classifier_accuracy':correct/executions,
            'signal_only_accuracy':signal_correct/executions,'destination_distinct':len(counts),
            'destination_max_frequency':max(counts.values()),'seed':seed}

def verification_attack(executions=10000,seed=20261219):
    rng=random.Random(seed); correct=0; no_match=0; multi=0
    for _ in range(executions):
        genuine,rows=execution(rng,'regenerated',0)
        registered=public_key(rows[genuine]['private_repr']); matches=[r['index'] for r in rows if public_key(r['private_repr'])==registered]
        if not matches: no_match+=1
        if len(matches)>1: multi+=1
        if matches and matches[0]==genuine: correct+=1
    return {'executions':executions,'accuracy':correct/executions,'no_match':no_match,'multiple_matches':multi,'public_interface':'enumerate candidate public keys and compare'}

def classifier_split(seed=20261220,train_n=5000,test_n=5000):
    rng=random.Random(seed); train=[]
    for _ in range(train_n):
        g,rows=execution(rng,'regenerated',2); train.extend([(visible_score(r),1 if r['index']==g else 0) for r in rows])
    threshold=sum(x for x,y in train if y)/max(1,sum(y for x,y in train))
    hits=0; total=0
    for _ in range(test_n):
        g,rows=execution(rng,'regenerated',2); pred=max(range(K),key=lambda i:visible_score(rows[i]) if visible_score(rows[i])>threshold else -999)
        hits+=pred==g; total+=1
    return {'train_executions':train_n,'test_executions':test_n,'seed':seed,'learned_threshold':threshold,'accuracy':hits/total}

def main():
    started=time.perf_counter(); rows=[]
    for arrangement in ('fixed_genuine','regenerated'):
        for delta in (0,1,2,4,8): rows.append(run_arrangement(arrangement,delta))
    payload={'model':'16 candidates; one hidden genuine index; explicit signal and public-key controls',
             'results':rows,'public_verification':verification_attack(),'classifier':classifier_split(),
             'runtime_seconds':time.perf_counter()-started,
             'limitations':'Toy statistical model; no computational indistinguishability or cryptographic security claim.'}
    (OUT/'results.json').write_text(json.dumps(payload,indent=2),encoding='utf8'); print(json.dumps(payload,indent=2))
if __name__=='__main__': main()
