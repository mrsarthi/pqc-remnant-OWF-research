N = 12

# Starting positions
p1 = (0, 1)
p2 = (6, -1)

# Speeds
s1 = 1
s2 = 2


def move(point, speed):
    u, side = point

    new_u = u + speed

    # How many times did we cross the end of the strip?
    wraps = new_u // N

    # Wrap back around
    new_u = new_u % N

    # Möbius twist: crossing the end flips the side
    if wraps % 2 == 1:
        side = -side

    return (new_u, side)


def step(state):
    p1, p2 = state

    return (
        move(p1, s1),
        move(p2, s2)
    )


state = (p1, p2)

for t in range(20):
    print(f"t={t}: P1={state[0]} P2={state[1]}")

    if state[0] == state[1]:
        print("   >>> COLLISION!")

    state = step(state)