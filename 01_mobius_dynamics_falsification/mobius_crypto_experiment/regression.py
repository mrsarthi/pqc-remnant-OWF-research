"""Legacy regression checks; does not modify legacy experiments."""
from .model import Params
from .attacks import cycle_detect, predecessors
from .version1_attack import exhaustive_test

def run():
    p=Params(); assert cycle_detect(((0,1),(6,-1)),p).period==24
    assert len(predecessors(((6,1),(6,1)),p)['predecessors'])==1
    result=exhaustive_test(2,12); assert result['all_passed']
    return {'version0_cycle_period':24,'version0_predecessor_count':1,
            'version1_1_2_exhaustive_N_2_12':True}

if __name__=='__main__': print(run())
