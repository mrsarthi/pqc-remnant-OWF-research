import argparse, json
from .version1_attack import exhaustive_test, phase_analysis
from .analysis import write_json, write_csv

def main():
    ap=argparse.ArgumentParser(description='Exhaustive analytical collision-only inversion')
    ap.add_argument('--min-N',type=int,default=2); ap.add_argument('--max-N',type=int,default=100)
    ap.add_argument('--out',default='data/version1_attack.json'); a=ap.parse_args()
    result=exhaustive_test(a.min_N,a.max_N)
    result['phase_analysis']=phase_analysis(a.min_N)
    write_json(a.out,result); write_csv(a.out.replace('.json','.csv'),result['rows'])
    print(json.dumps({'N_range':result['N_range'],'states_tested':result['states_tested'],
                      'all_passed':result['all_passed'],'failures':len(result['failures']),
                      'phase_analysis':result['phase_analysis']},indent=2))

if __name__=='__main__': main()
