from mobius_crypto_experiment.model import *
from mobius_crypto_experiment.attacks import *

def test_default_cycle_and_collision_definition():
    p=Params(); initial=((0,1),(6,-1))
    assert cycle_detect(initial,p).period > 0
    assert collision(((2,1),(2,1)))
    assert not collision(((2,1),(2,-1)))

def test_predecessor_is_unique_for_permutation():
    p=Params(); target=((6,1),(6,1))
    assert len(predecessors(target,p)['predecessors']) == 1

def test_relative_formula():
    assert algebraic_summary(((0,1),(6,-1)),Params())['relative_velocity'] == 11

