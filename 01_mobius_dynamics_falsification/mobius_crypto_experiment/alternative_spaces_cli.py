import argparse,json
from .alternative_spaces import *
from .analysis import write_json
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--out',default='data/alternative_spaces.json'); a=ap.parse_args(); r={'equivalence':equivalence_demo(),'torus':analyze_torus(),'graph':analyze_graph(),'skew_product':list(analyze_skew()),'coupled_map':analyze_coupled(),'complexity':'finite enumeration is polynomial in numeric N but exponential in log2(N); fixed-map forward evaluation is O(1)'}; write_json(a.out,r); print(json.dumps(r,indent=2,default=str))
if __name__=='__main__': main()
