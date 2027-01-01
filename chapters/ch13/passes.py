# passes.py
from checker import find
INF = float("inf")

# move, place now, range of n, amount to add,
# next place. If the amount is None, n becomes 0
RULES = [
    ("buy", "idle", (-INF, INF), 10, "idle"),
    ("buy", "busy", (-INF, INF), 10, "busy"),
    ("use", "idle", (1, INF), 0, "busy"),
    ("finish", "busy", (-INF, INF), -1, "idle"),
    ("refund", "idle", (-INF, INF), None, "idle"),
    ("refund", "busy", (-INF, INF), None, "busy")]

def meet(a, b):
    low, high = max(a[0], b[0]), min(a[1], b[1])
    return (low, high) if low <= high else None

def after(rule, span):
    span = meet(span, rule[2])
    if span is None:
        return None
    if rule[3] is None:
        return 0, 0
    return span[0] + rule[3], span[1] + rule[3]

def pieces(cuts):
    edge = [-INF, *sorted(cuts), INF]
    return [(a, b - 1)
            for a, b in zip(edge, edge[1:])]

def rough(rules, cuts):
    def nexts(world):
        place, span = world
        return [(r, (r[4], new)) for r in rules
                if r[1] == place and after(r, span)
                for new in pieces(cuts)
                if meet(new, after(r, span))]
    return nexts

def below(world):
    return world[1][1] < 0

def look(rules, cuts):
    for span in pieces(cuts):
        if meet(span, (0, 0)):
            return find(("idle", span),
                        rough(rules, cuts), below)

print([r[0] for r in look(RULES, {0})])

def replay(way):
    n = 0
    for r in way:
        if not r[2][0] <= n <= r[2][1]:
            return None
        n = 0 if r[3] is None else n + r[3]
    return n

def blame(way):
    bad, cuts = (-INF, -1), set()
    for r in reversed(way):
        if r[3] is not None:
            old = bad[0] - r[3], bad[1] - r[3]
        elif meet(bad, (0, 0)):
            old = -INF, INF
        else:
            break
        bad = meet(old, r[2])
        if bad is None:
            cuts |= {r[2][0], r[2][1] + 1}
            break
        cuts |= {bad[0], bad[1] + 1}
    return cuts - {-INF, INF}

def check(rules):
    cuts = {0}
    while True:
        way = look(rules, cuts)
        names = way and [r[0] for r in way]
        print(sorted(cuts), names)
        if way is None or (replay(way) or 0) < 0:
            return
        cuts |= blame(way)

check(RULES)

fixed = [r for r in RULES
         if r[:2] != ("refund", "busy")]
check(fixed)
