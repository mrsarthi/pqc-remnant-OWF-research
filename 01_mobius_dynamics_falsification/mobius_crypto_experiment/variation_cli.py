import json, random
from .framework import *
from .variations import *

def main():
    manifest=ExperimentManifest('velocity-individuals','1.0',{'N':12},SecuritySpec(value=4,definition='lambda=bit length of N'),
      {'geometry':'discrete Möbius','state_bits':'4 log2(N)'},{'type':'velocity schedule'},ArithmeticSpec(),RandomnessSpec(),
      {'forward_time_in_lambda':'polynomial for listed schedules','output_bits':'explicitly measured'})
    results=[]
    for name,fn in [('constant',constant(1)),('periodic',periodic([1,2,1,3])),('fibonacci',fibonacci()),('lucas',lucas()),('pell',pell()),('polynomial',polynomial([1,1,2]))]:
        results.append({'family':name,'values':[fn(t) for t in range(10)]})
    print(json.dumps({'manifest':manifest.as_dict(),'velocity_families':results},indent=2,default=str))
if __name__=='__main__': main()
