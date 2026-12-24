import argparse,json
from .deep_dynamics import analyze,attack
from .rational_rotation import report
from .analysis import write_json
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--out',default='data/deep_dynamics.json'); a=ap.parse_args()
 kinds=['linear','quadratic','piecewise','modpoly','coupled_linear','coupled_product','coupled_poly']
 rows=[]
 for N in (4,6,8,12):
  for k in kinds: rows.append({'analysis':analyze(N,k),'attack':attack(N,k)})
 result={'experiments':rows,'rational_rotation':report(10),'complexity_note':'state enumeration is O(N^2) and exponential in log2(N); forward maps are O(1) for fixed arithmetic expressions.'}
 write_json(a.out,result); print(json.dumps(result,indent=2,default=str))
if __name__=='__main__': main()
