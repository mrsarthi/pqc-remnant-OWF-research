import argparse,json
from .generalized import check_case,longitudinal_solutions
from .analysis import write_json

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--out',default='data/generalized.json'); a=ap.parse_args()
    cases=[(5,1,2),(12,1,2),(12,1,1),(12,2,4),(15,2,5),(17,3,8),(12,-1,2),(18,-3,5),(20,-2,-6)]
    results=[]
    for N,s1,s2 in cases:
        results.append(check_case(N,s1,s2,exhaustive=N<=12,samples=200))
    write_json(a.out,{'cases':results,'classification':'Analytical candidate construction; no hardness claim'})
    print(json.dumps({'cases':[{k:v for k,v in x.items() if k not in ('failures',)} for x in results]},indent=2))
if __name__=='__main__': main()
