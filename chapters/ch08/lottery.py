# lottery.py
from rings import ring

START = (None, frozenset(), "start")

def nexts(world):
    holder, line, _ = world
    if holder is None and line:
        return [("draw>" + p,
                 (p, line - {p}, ">" + p))
                for p in sorted(line)]
    out = []
    for p in "ABC":
        if p == holder:
            name = p + " returns"
            out.append((name, (None, line, name)))
        elif p not in line:
            name = p + " asks"
            out.append((name,
                        (holder, line | {p}, name)))
    return out

def waiting(world):
    return "C" in world[1]

returns = [lambda w, p=p: w[0] != p for p in "ABC"]
way, loop = ring(START, nexts, waiting, returns)
print(", ".join(way))
print(", ".join(loop))
