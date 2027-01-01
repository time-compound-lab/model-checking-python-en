# waitlist.py
from checker import find

NONE = frozenset()
START = ((), NONE, NONE, False)

def moves(people, seats, fair=False):
    def nexts(state):
        line, shown, sold, cut = state
        free = seats - len(shown) - len(sold)
        out = []
        def add(name, *new):
            out.append((name, new))
        for p in people:
            me = {p}
            if p in line:
                rest = tuple(q for q in line
                             if q != p)
                add(p + " leaves",
                    rest, shown, sold, cut)
            elif p in shown:
                add(p + " pays",
                    line, shown - me, sold | me, cut)
                add(p + " timeout",
                    line, shown - me, sold, cut)
            elif p in sold:
                add(p + " cancels",
                    line, shown, sold - me, cut)
            elif free > 0 and not (fair and line):
                jump = cut or line != ()
                add(p + " request",
                    line, shown | me, sold, jump)
            else:
                add(p + " queues",
                    line + (p,), shown, sold, cut)
        if free > 0 and line:
            add(line[0] + " offered", line[1:],
                shown | {line[0]}, sold, cut)
        return out
    return nexts

def cut_in(state):
    return state[3]

way = find(START, moves("ABCD", 3), cut_in)
for name in way:
    print(name)

print(find(START, moves("ABCD", 3, True), cut_in))

print(find(START, moves("AB", 3), cut_in))
print(find(START, moves("AB", 1), cut_in))

def reach(start, nexts):
    seen = [start]
    known = {start}
    for here in seen:
        for _, there in nexts(here):
            if there not in known:
                known.add(there)
                seen.append(there)
    return seen

def sizes(state):
    line, shown, sold, cut = state
    return len(line), len(shown), len(sold)

for people in ["AB", "ABC", "ABCD", "ABCDE"]:
    found = reach(START, moves(people, 1, True))
    kinds = {sizes(s) for s in found}
    print(len(people), len(found), len(kinds))
