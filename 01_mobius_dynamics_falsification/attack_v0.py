N = 12

s1 = 1
s2 = 2


def move(point, speed):
    u, side = point

    new_u = u + speed
    wraps = new_u // N
    new_u = new_u % N

    if wraps % 2 == 1:
        side = -side

    return (new_u, side)


def step(state):
    return (
        move(state[0], s1),
        move(state[1], s2)
    )


# Generate every possible state
points = [(u, side) for u in range(N) for side in (-1, 1)]

states = [
    (p1, p2)
    for p1 in points
    for p2 in points
]


# Choose a state we want to reverse
target = ((6, 1), (6, 1))


print("Target:")
print(target)

print("\nPossible previous states:")

for state in states:
    if step(state) == target:
        print(state)