import argparse,json
from .interaction_audit import audit
from .analysis import write_json
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--out',default='data/interaction_audit.json'); a=ap.parse_args(); r={'audits':audit(),'complexity_note':'lambda is binary bit length; O(N) is exponential in lambda. Memory is finite only when explicitly modular/bounded.'}; write_json(a.out,r); print(json.dumps(r,indent=2,default=str))
if __name__=='__main__': main()
