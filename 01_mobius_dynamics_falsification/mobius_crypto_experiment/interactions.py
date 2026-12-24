"""Pure interaction transforms, kept separate from legacy Möbius stepping."""
def passive(state): return state
def velocity_exchange(state):
    (p1,s1),(p2,s2)=state; return ((p1,s2),(p2,s1))
def state_exchange(state): return (state[1],state[0])
def direction_change(state):
    (p1,s1),(p2,s2)=state; return ((p1,-s1),(p2,-s2))
def decay_rate_exchange(rates): return rates[::-1]
