# turns.py
from rings import ring

START = (0, 0, "-", "start")

def nexts(world):
    places, turn = world[:2], world[2]
    out = []
    for i, me in enumerate("AB"):
        at, other = places[i], places[1 - i]
        rival = "BA"[i]
        raised = other in (1, 2, 3)
        if at == 4:
            continue
        if at == 2 and raised and turn == rival:
            to = 2                  # wait
        else:
            to = at + 1
        new = list(places)
        new[i] = to
        now = rival if at == 1 else turn
        name = f"{me} {at}->{to}"
        out.append((name, (*new, now, me)))
    return out or [("end", world)]

def a_not_done(world):
    return world[0] != 4

print(ring(START, nexts, a_not_done))

def moves_on(i, me):
    return lambda w: w[i] == 4 or w[3] == me

fair = [moves_on(0, "A"), moves_on(1, "B")]
print(ring(START, nexts, a_not_done, fair))


# Chapter 8

def anything(world):
    return True

print(ring(START, nexts, anything, fair) is not None)
