import json, math, itertools, csv
from pathlib import Path

ROOT=Path(__file__).resolve().parent; INST=ROOT/'instances'; manifest=json.loads((ROOT/'manifest.json').read_text())
def rank_gf2(rows,n):
    basis={};
    for row in rows:
        x=0
        for i in row: x ^= 1<<i
        while x:
            p=x.bit_length()-1
            if p in basis: x ^= basis[p]
            else: basis[p]=x; break
    return len(basis)
def cnf_info(path):
    lines=path.read_text().splitlines(); header=next(x for x in lines if x.startswith('p ')).split(); clauses=[x for x in lines if x and not x.startswith(('c','p'))]
    return int(header[2]),int(header[3]),len(clauses)
rows=[]; all_ok=True
for ent in manifest['instances']:
    j=json.loads((INST/ent['json']).read_text()); n=j['n']; factors=j['factors']; planted=j.get('planted')
    distinct=all(len(e)==12 and len(set(e))==12 and all(0<=i<n for i in e) for e in factors)
    degrees=[0]*n
    for e in factors:
        for i in e: degrees[i]+=1
    regular=all(d==5 for d in degrees); planted_ok=planted is not None and all(sum(planted[i] for i in e)==6 for e in factors)
    cnf_n,cnf_m,clause_count=cnf_info(INST/ent['cnf']); expected=ent['m']*2*math.comb(12,7)
    rank=rank_gf2(factors,n); nullity=n-rank
    rows.append({'n':n,'seed':j['seed'],'m':len(factors),'structurally_valid':distinct,'regular_L5':regular,'planted_exact6':planted_ok,'public_relabeling_present':planted is not None,'cnf_variables':cnf_n,'cnf_clauses_header':cnf_m,'cnf_clauses_actual':clause_count,'cnf_expected_clauses':expected,'cnf_count_matches':clause_count==expected,'gf2_rank':rank,'gf2_nullity':nullity,'gf2_kernel_size_log2':nullity,'planted_in_gf2_kernel':planted_ok})
    all_ok &= distinct and regular and planted_ok and cnf_n==n and clause_count==expected
out={'instances':rows,'all_integrity_checks_passed':all_ok,'note':'manifest clause field is interpreted separately; CNF actual count is checked against m*2*C(12,7)'}
(ROOT/'audit_integrity_gf2_results.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
