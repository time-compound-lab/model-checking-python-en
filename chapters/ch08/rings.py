# rings.py
from checker import find

def reach(start, nexts):
    seen = [start]
    known = {start}
    for here in seen:
        for _, there in nexts(here):
            if there not in known:
                known.add(there)
                seen.append(there)
    return seen

def follow(here, nexts, names):
    for name in names:
        here = dict(nexts(here))[name]
    return here

def ring(start, nexts, keep, musts=()):
    def inside(here):
        return [m for m in nexts(here) if keep(m[1])]
    checked = set()
    for spot in reach(start, nexts):
        if not keep(spot) or spot in checked:
            continue
        def back(state):
            return state == spot
        area = reach(spot, inside)
        into = {s: [] for s in area}
        for s in area:
            for name, there in inside(s):
                into[there].append((name, s))
        home = set(reach(spot, into.get))
        checked |= home
        met = [any(map(must, home)) for must in musts]
        if not into[spot] or not all(met):
            continue
        loop, here = [], spot
        for goal in [*musts, back]:
            if goal(here) and (goal is not back):
                continue
            part = find(here, lambda s: [
                m for m in inside(s) if m[1] in home],
                goal)
            loop += part
            here = follow(here, inside, part)
        way = [] if back(start) else find(
            start, nexts, back)
        return way, loop
    return None
