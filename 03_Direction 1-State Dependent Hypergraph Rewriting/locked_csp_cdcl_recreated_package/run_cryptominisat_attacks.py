from pathlib import Path
import json,time,platform,math
import pycryptosat

ROOT=Path(__file__).resolve().parent
inst_path=ROOT/'instances'/'instance_n60_seed20261221060.json'; cnf_path=inst_path.with_suffix('.cnf')
inst=json.loads(inst_path.read_text())
clauses=[]; n=m=None
for line in cnf_path.read_text().splitlines():
    if not line or line.startswith('c'): continue
    if line.startswith('p '): _,fmt,n,m=line.split(); n=int(n); m=int(m)
    else: clauses.append([int(x) for x in line.split() if x!='0'])
expected=inst['m']*2*math.comb(12,7)
if (n,m,len(clauses))!=(inst['n'],expected,expected): raise RuntimeError((n,m,len(clauses),inst['n'],expected))
def validate(model):
    vals=[1 if model[i] else 0 for i in range(1,inst['n']+1)]
    exact=all(sum(vals[i] for i in e)==6 for e in inst['factors'])
    cnf=all(any((lit>0)==bool(vals[abs(lit)-1]) for lit in c) for c in clauses)
    return exact,cnf,vals
def run(mode,options,explicit=False):
    s=pycryptosat.Solver(threads=1,options=options)
    for c in clauses: s.add_clause(c)
    if explicit:
        for e in inst['factors']: s.add_xor_clause([i+1 for i in e],False)
    t=time.perf_counter(); status,model=s.solve(time_limit=60); wall=time.perf_counter()-t
    rec={'instance':inst_path.name,'n':n,'instance_seed':inst['seed'],'mode':mode,'solver':'CryptoMiniSat','solver_version':'5.18.1','solver_seed':'1','options':options,'wall_seconds':wall,'status':('SAT' if status is True else 'UNSAT' if status is False else 'UNKNOWN'),'stats_available':False}
    if status is True:
        exact,cnf,vals=validate(model); rec.update({'valid_integer_solution':exact,'valid_cnf_solution':cnf,'assignment':vals})
    return rec
results=[run('CNF-only',{'xor':'0','seed':'1'}),run('automatic-XOR',{'xor':'1','maxxorsize':'12','seed':'1'}),run('explicit-XOR',{'xor':'0','seed':'1'},True)]
out={'python':platform.python_version(),'pycryptosat':pycryptosat.__file__,'cnf_header':{'variables':n,'clauses':m},'results':results}
(ROOT/'cryptominisat_n60_results.json').write_text(json.dumps(out,indent=2)); print(json.dumps(out,indent=2))
