# buchi.py
from logic import *
from rings import ring

def push(f, yes=True):
    if f is True or isinstance(f, str):
        return f if yes else Not(f)
    if f[0] == "not":
        return push(f[1], not yes)
    if f[0] == "next":
        return X(push(f[1], yes))
    flip = {"and": "or", "or": "and",
            "until": "release"}
    name = f[0] if yes else flip[f[0]]
    return name, push(f[1], yes), push(f[2], yes)

def split(todo, now=frozenset(), later=frozenset()):
    if not todo:
        yield now, later
        return
    f, *rest = todo
    if f is True or f in now:
        yield from split(rest, now, later)
        return
    now = now | {f}
    def go(more, due=frozenset()):
        return split([*more, *rest], now, later | due)
    if f == Not(True):
        return
    if isinstance(f, str) or f[0] == "not":
        if push(f, False) not in now:
            yield from go([])
    elif f[0] == "next":
        yield from go([], {f[1]})
    elif f[0] == "and":
        yield from go([f[1], f[2]])
    elif f[0] == "or":
        yield from go([f[1]])
        yield from go([f[2]])
    elif f[0] == "until":
        yield from go([f[2]])
        yield from go([f[1]], {f})
    elif f[0] == "release":
        yield from go([f[1], f[2]])
        yield from go([f[2]], {f})


# Chapter 9

def fits(now, marks):
    for f in now:
        if isinstance(f, str) and f not in marks:
            return False
        if f[0] == "not" and f[1] in marks:
            return False
    return True

def together(start, nexts, marks, wish):
    def enter(world, duty):
        return [(world, now, later)
                for now, later in split(list(duty))
                if fits(now, marks(world))]
    def go(pair):
        if pair == "entry":
            steps = [("", start)]
            duty = [wish]
        else:
            steps, duty = nexts(pair[0]), pair[2]
        return [((name, i), new)
                for name, world in steps
                for i, new in enumerate(
                    enter(world, duty))]
    return go

def untils(f):
    if f is True or isinstance(f, str):
        return []
    inner = [u for g in f[1:] for u in untils(g)]
    return inner + [f] * (f[0] == "until")

def paid(u):
    def ok(pair):
        now = pair[1]
        return (u not in now or u[2] in now
                or u[2] is True)
    return ok

def refute(start, nexts, marks, f):
    wish = push(f, False)
    found = ring("entry",
                 together(start, nexts, marks, wish),
                 lambda pair: pair != "entry",
                 [paid(u) for u in untils(wish)])
    if found is None:
        return None
    way, loop = found
    return ([name for name, _ in way[1:]],
            [name for name, _ in loop])
