# crossing.py
TRAIN = {
    "far": ["far", "near"],
    "near": ["near", "on"],
    "on": ["on", "far"],
}
START = ("far", "up")

def moves(table):
    def nexts(state):
        gate = table[state]
        return [(t + "/" + gate, (t, gate))
                for t in TRAIN[state[0]]]
    return nexts

def by_train(far, near, on):
    answer = {"far": far, "near": near, "on": on}
    return {(t, g): answer[t]
            for t in TRAIN for g in ["up", "down"]}

good = by_train("up", "down", "down")
for name, state in moves(good)(START):
    print(name)


# Chapter 1

from checker import find

def crash(state):
    return state == ("on", "up")

late = by_train("up", "up", "down")
print(find(START, moves(good), crash))
print(find(START, moves(late), crash))

from itertools import product

tables = []
for answers in product(["up", "down"], repeat=6):
    tables.append(dict(zip(good, answers)))

def safe(table):
    return find(START, moves(table), crash) is None

def when_far(t):
    return t["far", "up"] + ", " + t["far", "down"]

ok1 = [t for t in tables if safe(t)]
print(len(tables), "->", len(ok1))
for kind in ["up, up", "up, down",
             "down, up", "down, down"]:
    print(kind, "=",
          [when_far(t) for t in ok1].count(kind))

def shut(table, train):
    spot = (train, "down")
    nexts = moves(table)
    def back(state):
        return state == spot
    def closed(state):
        return [m for m in nexts(state)
                if m[1][1] == "down"]
    way = find(START, nexts, back)
    loop = find(spot, closed, back)
    return (way, loop) if way and loop else None

ok2 = [t for t in ok1
       if not any(shut(t, x) for x in TRAIN)]
print(len(ok2))
print(shut(good, "near"))

def calm(table):
    return table["far", "up"] == "up"

ok2 = [t for t in ok1 if not shut(t, "far")]
ok3 = [t for t in ok2 if calm(t)]
print(len(ok1), "->", len(ok2), "->", len(ok3))


# Chapter 4

def quiet(table):
    def nexts(state):
        return [m for m in moves(table)(state)
                if m[1][0] == "far"]
    return nexts

passed = [t for t in tables
          if find(START, quiet(t), crash) is None]
print(len(passed))
