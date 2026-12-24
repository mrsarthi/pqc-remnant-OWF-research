from pathlib import Path
import json,time,csv,tempfile,os,multiprocessing as mp
ROOT=Path(__file__).resolve().parent; INST=ROOT/'instances'; CK=ROOT/'n108_final_checkpoint.json'; CSV=ROOT/'n108_final_results.csv'; LIMIT=60
SEEDS=[20261222108,20261222109,20261222110,20261222111]
def atomic(path,obj):
 fd,tmp=tempfile.mkstemp(prefix=path.stem+'_',suffix='.tmp',dir=path.parent);os.close(fd);Path(tmp).write_text(json.dumps(obj,indent=2));Path(tmp).replace(path)
def audit(seed):
 n=108; d=json.loads((INST/f'instance_n108_seed{seed}.json').read_text()); fs=d['factors']; deg=[0]*n
 for e in fs:
  if len(e)!=12 or len(set(e))!=12:raise ValueError('factor invalid')
  for v in e:deg[v]+=1
 if d['n']!=n or d['m']!=45 or any(x!=5 for x in deg):raise ValueError('instance dimensions/regularity invalid')
 if len(d['planted'])!=n or sum(d['planted'])!=54 or not all(sum(d['planted'][v] for v in e)==6 for e in fs):raise ValueError('planted invalid')
 cnf=INST/f'instance_n108_seed{seed}.cnf'; lines=cnf.read_text().splitlines();h=next(x for x in lines if x.startswith('p ')).split(); clauses=[[int(v) for v in x.split()[:-1]] for x in lines if x and not x.startswith(('c','p'))]
 if int(h[2])!=n or int(h[3])!=len(clauses):raise ValueError('CNF header mismatch')
 if not all(any((lit>0)==bool(d['planted'][abs(lit)-1]) for lit in c) for c in clauses):raise ValueError('CNF planted mismatch')
 a=[sum(1<<v for v in e) for e in fs];r=0
 for c in range(n):
  p=next((i for i in range(r,len(a)) if a[i]>>c&1),None)
  if p is None:continue
  a[r],a[p]=a[p],a[r]
  for i in range(len(a)):
   if i!=r and a[i]>>c&1:a[i]^=a[r]
  r+=1
 return {'n':n,'seed':seed,'hyperedges':len(fs),'regular':True,'planted_balanced':True,'planted_exact6':True,'json_cnf_match':True,'gf2_rank':r,'gf2_nullity':n-r}
def worker(seed,mode,ss,q):
 import pycryptosat
 d=json.loads((INST/f'instance_n108_seed{seed}.json').read_text()); lines=(INST/f'instance_n108_seed{seed}.cnf').read_text().splitlines(); clauses=[[int(v) for v in x.split() if v!='0'] for x in lines if x and not x.startswith(('c','p'))]
 s=pycryptosat.Solver(threads=1,options={'xor':'0','seed':str(ss)})
 for c in clauses:s.add_clause(c)
 if mode=='explicit-XOR':
  for e in d['factors']:s.add_xor_clause([v+1 for v in e],False)
 t=time.perf_counter();st,m=s.solve(time_limit=LIMIT);wall=time.perf_counter()-t
 row={'instance_seed':seed,'solver_seed':ss,'configuration':mode,'result':'SAT' if st is True else 'UNSAT' if st is False else 'TIMEOUT/UNKNOWN','wall_seconds':wall,'valid_integer':None,'valid_cnf':None,'valid_xor':None,'classification':None}
 if st is True:
  vals=[int(bool(m[i])) for i in range(1,109)];row['valid_integer']=all(sum(vals[v] for v in e)==6 for e in d['factors']);row['valid_cnf']=all(any((lit>0)==bool(vals[abs(lit)-1]) for lit in c) for c in clauses);row['valid_xor']=all(sum(vals[v] for v in e)%2==0 for e in d['factors']);p=d['planted'];row['classification']='planted' if vals==p else 'complement' if vals==[1-x for x in p] else 'other-valid' if row['valid_integer'] and row['valid_cnf'] and row['valid_xor'] else 'invalid'
 q.put(row)
def run(seed,mode,ss):
 q=mp.Queue();p=mp.Process(target=worker,args=(seed,mode,ss,q));p.start();p.join(65)
 if p.is_alive():p.terminate();p.join();return {'instance_seed':seed,'solver_seed':ss,'configuration':mode,'result':'TIMEOUT/UNKNOWN','wall_seconds':LIMIT,'valid_integer':None,'valid_cnf':None,'valid_xor':None,'classification':None,'external_timeout':True}
 return q.get() if not q.empty() else {'instance_seed':seed,'solver_seed':ss,'configuration':mode,'result':'EXCEPTION_OR_INTERRUPTED'}
def main():
 data=json.loads(CK.read_text()) if CK.exists() else {'integrity':{},'results':[]};done={x.get('record_id') for x in data['results']}
 for seed in SEEDS:
  if str(seed) not in data['integrity'] and seed not in data['integrity']:data['integrity'][str(seed)]=audit(seed);atomic(CK,data)
 for seed in SEEDS:
  for mode in ('CNF-only','explicit-XOR'):
   for ss in (1,2,3):
    rid=f'108-{seed}-{mode}-{ss}-{LIMIT}'
    if rid in done:continue
    print('RUN',rid,flush=True)
    try:r=run(seed,mode,ss);r['record_id']=rid
    except KeyboardInterrupt:atomic(CK,data);raise
    except Exception as e:r={'record_id':rid,'result':'EXCEPTION','error':repr(e)}
    data['results'].append(r);atomic(CK,data)
    with CSV.open('w',newline='') as f:
     fields=sorted({k for x in data['results'] for k in x});w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(data['results'])
    print(r,flush=True)
 atomic(CK,data);print('DONE',flush=True)
if __name__=='__main__':mp.freeze_support();main()
