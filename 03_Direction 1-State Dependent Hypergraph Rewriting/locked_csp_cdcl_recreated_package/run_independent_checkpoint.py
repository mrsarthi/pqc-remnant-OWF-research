from pathlib import Path
import json,time,csv,tempfile,multiprocessing as mp,os
ROOT=Path(__file__).resolve().parent; INST=ROOT/'instances'; CK=ROOT/'independent_instances_checkpoint.json'; CSV=ROOT/'independent_instances_checkpoint.csv'; LIMIT=60
TARGET=[(96,20261222096),(96,20261222097),(96,20261222098),(96,20261222099)]
EXTRA=[(96,20261222097,'CNF-only',2),(96,20261222097,'explicit-XOR',2),(96,20261222097,'CNF-only',3),(96,20261222097,'explicit-XOR',3),(96,20261222098,'CNF-only',2),(96,20261222098,'explicit-XOR',2),(96,20261222098,'CNF-only',3),(96,20261222098,'explicit-XOR',3),(96,20261222099,'CNF-only',2),(96,20261222099,'explicit-XOR',2),(96,20261222099,'CNF-only',3),(96,20261222099,'explicit-XOR',3)]
LONG=[(96,20261222097,'CNF-only',1,300),(96,20261222097,'explicit-XOR',1,300),(96,20261222099,'CNF-only',1,300),(96,20261222099,'explicit-XOR',1,300)]
def atomic(path,obj):
    fd,tmp=tempfile.mkstemp(prefix=path.stem+'_',suffix='.tmp',dir=path.parent); os.close(fd); Path(tmp).write_text(json.dumps(obj,indent=2)); Path(tmp).replace(path)
def audit(n,seed):
    d=json.loads((INST/f'instance_n{n}_seed{seed}.json').read_text()); fs=d['factors']; deg=[0]*n
    for e in fs:
        if len(e)!=12 or len(set(e))!=12: raise ValueError('invalid factor')
        for v in e: deg[v]+=1
    if any(x!=5 for x in deg): raise ValueError('not L=5 regular')
    if not all(sum(d['planted'][v] for v in e)==6 for e in fs): raise ValueError('planted assignment invalid')
    cnf=INST/f'instance_n{n}_seed{seed}.cnf'; lines=cnf.read_text().splitlines(); hdr=next(x for x in lines if x.startswith('p ')).split(); clauses=[list(map(int,x.split()[:-1])) for x in lines if x and not x.startswith(('c','p'))]
    if int(hdr[2])!=n or int(hdr[3])!=len(clauses): raise ValueError('CNF header mismatch')
    if not all(any((lit>0)==bool(d['planted'][abs(lit)-1]) for lit in c) for c in clauses): raise ValueError('CNF planted mismatch')
    a=[sum(1<<v for v in e) for e in fs]; r=0
    for c in range(n):
        p=next((i for i in range(r,len(a)) if a[i]>>c&1),None)
        if p is None: continue
        a[r],a[p]=a[p],a[r]
        for i in range(len(a)):
            if i!=r and a[i]>>c&1:a[i]^=a[r]
        r+=1
    return {'n':n,'seed':seed,'rank':r,'nullity':n-r,'expected_nullity':7*n//12,'valid':True}
def worker(n,seed,mode,ss,q,limit=LIMIT):
    import pycryptosat
    d=json.loads((INST/f'instance_n{n}_seed{seed}.json').read_text()); lines=(INST/f'instance_n{n}_seed{seed}.cnf').read_text().splitlines(); clauses=[[int(v) for v in x.split() if v!='0'] for x in lines if x and not x.startswith(('c','p'))]
    s=pycryptosat.Solver(threads=1,options={'xor':'0','seed':str(ss)})
    for c in clauses:s.add_clause(c)
    if mode=='explicit-XOR':
        for e in d['factors']:s.add_xor_clause([v+1 for v in e],False)
    t=time.perf_counter(); st,m=s.solve(time_limit=limit); wall=time.perf_counter()-t
    row={'n':n,'instance_seed':seed,'solver_seed':ss,'configuration':mode,'time_limit':limit,'wall_seconds':wall,'status':'SAT' if st is True else 'UNSAT' if st is False else 'TIMEOUT/UNKNOWN','valid_integer':None,'valid_cnf':None,'solution_class':None}
    if st is True:
        vals=[int(bool(m[i])) for i in range(1,n+1)]; row['valid_integer']=all(sum(vals[v] for v in e)==6 for e in d['factors']); row['valid_cnf']=all(any((lit>0)==bool(vals[abs(lit)-1]) for lit in c) for c in clauses); p=d['planted']; row['solution_class']='planted' if vals==p else 'complement' if vals==[1-x for x in p] else 'other-valid' if row['valid_integer'] and row['valid_cnf'] else 'invalid'
    q.put(row)
def run(n,seed,mode,ss=1,limit=LIMIT):
    q=mp.Queue(); p=mp.Process(target=worker,args=(n,seed,mode,ss,q,limit)); p.start(); p.join(limit+5)
    if p.is_alive():p.terminate();p.join(); return {'n':n,'instance_seed':seed,'solver_seed':ss,'configuration':mode,'time_limit':limit,'wall_seconds':limit,'status':'TIMEOUT/UNKNOWN','valid_integer':None,'valid_cnf':None,'solution_class':None,'external_timeout':True}
    return q.get() if not q.empty() else {'n':n,'instance_seed':seed,'solver_seed':1,'configuration':mode,'time_limit':LIMIT,'status':'EXCEPTION_OR_INTERRUPTED'}
def main():
    data=json.loads(CK.read_text()) if CK.exists() else {'integrity':{},'results':[]}; done={r.get('record_id') for r in data['results']}
    for n,seed in TARGET:
        if seed not in data['integrity']: data['integrity'][seed]=audit(n,seed); atomic(CK,data)
        for mode in ('CNF-only','explicit-XOR'):
            rid=f'{n}-{seed}-{mode}-1-{LIMIT}'
            if rid in done: continue
            print('RUN',rid,flush=True)
            try:r=run(n,seed,mode); r['record_id']=rid
            except KeyboardInterrupt: atomic(CK,data); raise
            except Exception as e:r={'record_id':rid,'status':'EXCEPTION','error':repr(e)}
            data['results'].append(r); atomic(CK,data)
            with CSV.open('w',newline='') as f:
                fields=sorted({k for x in data['results'] for k in x}); w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(data['results'])
            print(r,flush=True)
    for n,seed,mode,ss in EXTRA:
        rid=f'{n}-{seed}-{mode}-{ss}-{LIMIT}'
        if rid in done or any(x.get('record_id')==rid for x in data['results']): continue
        print('RUN',rid,flush=True)
        try:r=run(n,seed,mode,ss); r['record_id']=rid
        except KeyboardInterrupt: atomic(CK,data); raise
        except Exception as e:r={'record_id':rid,'status':'EXCEPTION','error':repr(e)}
        data['results'].append(r); atomic(CK,data)
        with CSV.open('w',newline='') as f:
            fields=sorted({k for x in data['results'] for k in x}); w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(data['results'])
        print(r,flush=True)
    for n,seed,mode,ss,limit in LONG:
        rid=f'{n}-{seed}-{mode}-{ss}-{limit}'
        if any(x.get('record_id')==rid for x in data['results']): continue
        print('RUN',rid,flush=True)
        try:r=run(n,seed,mode,ss,limit); r['record_id']=rid
        except KeyboardInterrupt: atomic(CK,data); raise
        except Exception as e:r={'record_id':rid,'status':'EXCEPTION','error':repr(e)}
        data['results'].append(r); atomic(CK,data)
        with CSV.open('w',newline='') as f:
            fields=sorted({k for x in data['results'] for k in x}); w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(data['results'])
        print(r,flush=True)
    atomic(CK,data); print('CHECKPOINT',CK,flush=True)
if __name__=='__main__': mp.freeze_support(); main()
