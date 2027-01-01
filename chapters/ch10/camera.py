# camera.py
MEMBERS = frozenset({"A", "B"})
INIT = (None, ())


def step(state, event):
    holder, waiting = state
    kind, person = event

    if kind == "ask":
        if person != holder and person not in waiting:
            waiting += (person,)
    elif kind == "cancel":
        waiting = tuple(p for p in waiting
                        if p != person)
    elif kind == "return":
        if person == holder:
            holder = None
    else:
        raise ValueError(f"unknown event: {kind!r}")

    commands = []
    if holder is None and waiting:
        holder = min(waiting,
                     key=lambda p: p not in MEMBERS)
        waiting = tuple(p for p in waiting
                        if p != holder)
        commands.append(("lend", holder))

    return (holder, waiting), commands

def moves(step):
    def nexts(world):
        state, holder, line = world
        out = []
        for p in "ABC":
            kind = "cancel" if p in line else "ask"
            if p == holder:
                kind = "return"
            new, orders = step(state, (kind, p))
            now, rest = holder, line - {p}
            if kind == "return":
                now = None
            if kind == "ask":
                rest = line | {p}
            for _, q in orders:
                now, rest = q, rest - {q}
            name = f"{p} {kind}s"
            out.append((name, (new, now, rest)))
        return out
    return nexts

def marks(world):
    _, holder, line = world
    out = {p + " waits" for p in line}
    if holder:
        out.add(holder + " has")
    return out

START = (INIT, None, frozenset())

def follow(world, names, step):
    out = [world]
    for name in names:
        world = dict(moves(step)(world))[name]
        out.append(world)
    return out

way = follow(START, ["A asks", "C asks",
                     "B asks"], step)
loop = follow(way[-1], ["A returns", "A asks",
                        "B returns", "B asks"], step)
print(loop[0] == loop[-1])
for world in loop[1:]:
    print(", ".join(sorted(marks(world))))


# Chapter 6

from logic import *

line = [marks(w) for w in way]
ring = [marks(w) for w in loop[1:]]
claims = {
    "eventually C has": F("C has"),
    "always C waits": G("C waits"),
    "eventually always C waits": F(G("C waits")),
    "again and again A has": G(F("A has")),
    "wait and you get it":
        G(Imp("C waits", F("C has"))),
}
for name, f in claims.items():
    print(holds(f, line, ring), name)

from itertools import product

KINDS = [set(), {"p"}, {"q"}, {"p", "q"}]

def differ(f, g, size=2):
    for n in range(size + 1):
        for m in range(1, size + 1):
            for cells in product(KINDS, repeat=n + m):
                cells = list(cells)
                a, b = cells[:n], cells[n:]
                if holds(f, a, b) != holds(g, a, b):
                    return a, b
    return None

print(differ(Not(F("p")), G(Not("p"))))
print(differ(F(And("p", "q")), And(F("p"), F("q"))))
print(differ(G(And("p", "q")), And(G("p"), G("q"))))
print(differ(G(F("p")), F(G("p"))))


# Chapter 7

from checker import find

def counting(step):
    def nexts(world):
        now, skips = world
        out = []
        for name, new in moves(step)(now):
            n = skips
            if "C" not in new[2]:
                n = 0
            elif new[1] != now[1] and new[1]:
                n += 1
            out.append((name, (new, n)))
        return out
    return nexts

def too_many(world):
    return world[1] > 2

way = find((START, 0), counting(step), too_many)
for name in way:
    print(name)


# Chapter 8

MEMBERS = ("A", "B")
GENERAL = "C"
MEMBER_LIMIT = 2

INIT = (None, (), 0)

def step(state, event):
    holder, waiting, streak = state
    kind, person = event

    if kind == "ask":
        if person != holder and person not in waiting:
            waiting += (person,)
    elif kind == "cancel":
        waiting = tuple(p for p in waiting
                        if p != person)
        if person == GENERAL:
            streak = 0
    elif kind == "return":
        if person == holder:
            holder = None
    else:
        raise ValueError(f"unknown event: {event!r}")

    commands = []
    if holder is None and waiting:
        holder = _choose(waiting, streak)
        waiting = tuple(p for p in waiting
                        if p != holder)
        streak = (streak + 1
                  if GENERAL in waiting else 0)
        commands.append(("lend", holder))

    return (holder, waiting, streak), commands

def _choose(waiting, streak):
    members = [p for p in waiting if p in MEMBERS]
    if members and not (GENERAL in waiting
                        and streak >= MEMBER_LIMIT):
        return members[0]
    return GENERAL

START = (INIT, None, frozenset())

from rings import ring, follow as walk

def waiting(world):
    return "C" in world[2]

print(ring(START, moves(step), waiting))

def not_held(p):
    return lambda world: world[1] != p

returns = [not_held(p) for p in "ABC"]
print(ring(START, moves(step), waiting, returns))


# Chapter 9

from buchi import refute

served = G(Imp("C waits", F(Not("C waits"))))
back = And(G(F(Not("A has"))),
           And(G(F(Not("B has"))),
               G(F(Not("C has")))))

def ask(step, f):
    found = refute(START, moves(step), marks, f)
    if found is None:
        print(None)
    else:
        print("way: ", ", ".join(found[0]))
        print("loop:", ", ".join(found[1]))

ask(step, served)
ask(step, Imp(back, served))
ask(step, Imp(back, F("C has")))

wait = "C waits"
again = And("A has", U(wait, And(
    Not("A has"), U(wait, "A has"))))
way, loop = refute(START, moves(step), marks,
                   G(Not(And(wait, again))))
for name in way:
    print(name)


# Chapter 10

from branch import *

def members_first(state, event):
    (holder, line), (kind, p) = state, event
    if kind == "ask":
        line += (p,)
    if kind == "cancel":
        line = tuple(q for q in line if q != p)
    if kind == "return":
        holder = None
    if holder or not line:
        return (holder, line), []
    who = min(line, key=lambda q: q == "C")
    line = tuple(q for q in line if q != who)
    return (who, line), [("lend", who)]

start = ((None, ()), None, frozenset())
g = graph(start, moves(members_first))
c_has = {w for w in g if w[1] == "C"}
print(len(g), EF(g, c_has) == set(g))
way, loop = ring(start, moves(members_first),
                 waiting, returns)
for name in loop:
    print(name)
