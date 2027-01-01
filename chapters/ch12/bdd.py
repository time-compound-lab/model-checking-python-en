# bdd.py
import ast
from logic import And, Or, Not

def read(text):
    def go(t):
        if isinstance(t, ast.Name):
            return t.id
        if isinstance(t, ast.UnaryOp):
            return Not(go(t.operand))
        two = (And if isinstance(t.op, ast.And)
               else Or)
        out = go(t.values[0])
        for v in t.values[1:]:
            out = two(out, go(v))
        return out
    return go(ast.parse(text, mode="eval").body)

ORDER, nodes, memo = [], {}, {}

def node(name, no, yes):
    if no is yes:
        return no
    key = name, id(no), id(yes)
    return nodes.setdefault(key, (name, no, yes))

def top(*fs):
    names = {f[0] for f in fs
             if f not in (True, False)}
    return min(names, key=ORDER.index)

def side(f, name, yes):
    if f in (True, False) or f[0] != name:
        return f
    return f[2] if yes else f[1]

def pick(f, g, h):
    if f is True or g is h:
        return g
    if f is False:
        return h
    key = id(f), id(g), id(h)
    if key not in memo:
        name = top(f, g, h)
        no, yes = [
            pick(side(f, name, way),
                 side(g, name, way),
                 side(h, name, way))
            for way in (False, True)]
        memo[key] = node(name, no, yes)
    return memo[key]

def draw(f):
    if isinstance(f, str):
        return node(f, False, True)
    if f[0] == "not":
        return pick(draw(f[1]), False, True)
    if f[0] == "and":
        return pick(draw(f[1]), draw(f[2]), False)
    return pick(draw(f[1]), True, draw(f[2]))

def size(f):
    seen, todo = set(), [f]
    for x in todo:
        if (x not in (True, False)
                and id(x) not in seen):
            seen.add(id(x))
            todo += x[1:]
    return len(seen)

def count(f, at=0, done=None):
    done = {} if done is None else done
    n = len(ORDER)
    if f in (True, False):
        return f * 2 ** (n - at)
    i = ORDER.index(f[0])
    if id(f) not in done:
        done[id(f)] = (count(f[1], i + 1, done)
                       + count(f[2], i + 1, done))
    return done[id(f)] * 2 ** (i - at)

def example(f):
    found = {}
    while f is not True:
        yes = f[1] is False
        found[f[0]] = yes
        f = f[2] if yes else f[1]
    return found
