# lamps.py
from bdd import *

LAMPS = [f"lamp{i}" for i in range(30)]
ORDER += LAMPS

def fix(f, name, yes, done):
    if (f in (True, False) or
            ORDER.index(f[0]) > ORDER.index(name)):
        return f
    if f[0] == name:
        return side(f, name, yes)
    if id(f) not in done:
        done[id(f)] = node(
            f[0], fix(f[1], name, yes, done),
            fix(f[2], name, yes, done))
    return done[id(f)]

def press(states, i):
    me = draw(LAMPS[i])
    if i:
        left = draw(LAMPS[i - 1])
        states = pick(left, states, False)
    return pick(me, fix(states, LAMPS[i], False, {}),
                fix(states, LAMPS[i], True, {}))

seen = True
for name in LAMPS:
    seen = pick(draw(name), False, seen)
rounds, before = 0, None
while seen is not before:
    before = seen
    for i in range(30):
        seen = pick(seen, True, press(seen, i))
    rounds += 1
print(rounds, size(seen), f"{count(seen):,}")
