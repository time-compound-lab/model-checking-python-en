# counters.py
# unused pages, payments, tickets, refunds
NEW = (0, 0, 0, 0)
INIT = (None, None, ())

def step(state, event):
    hold, sold, people = state
    kind, person = event
    rec = dict(people).get(person, NEW)
    page, paid, tickets, refunds = rec
    out = []
    if kind == "request":
        if hold is None and sold is None:
            hold = person
            page += 1
            out.append(("page", person))
    elif kind == "timeout":
        if hold == person:
            hold = None
    elif kind == "payment":
        if page > 0:
            page -= 1
            paid += 1
            mine = hold in (None, person)
            if sold is None and mine:
                sold = person
                hold = None
                tickets += 1
                out.append(("ticket", person))
            else:
                refunds += 1
                out.append(("refund", person))
    rec = (page, paid, tickets, refunds)
    people = tuple(sorted(
        {**dict(people), person: rec}.items()))
    return (hold, sold, people), out

def squash(state):
    hold, sold, people = state
    return hold, sold, tuple(
        (p, min(rec[0], 1)) for p, rec in people)

def spread(small):
    hold, sold, people = small
    worlds = [()]
    for p, many in people:
        sizes = (1, 2) if many else (0,)
        worlds = [w + ((p, (n, 0, 0, 0)),)
                  for w in worlds for n in sizes]
    return [(hold, sold, w) for w in worlds]

from itertools import product
from checker import find

KINDS = "request", "payment", "timeout"

def rough(names):
    def nexts(world):
        small, given = world
        out = set()
        for state in spread(small):
            for p, kind in product(names, KINDS):
                new, orders = step(state, (kind, p))
                n = given
                for what, _ in orders:
                    n += what == "ticket"
                out.add((p + " " + kind,
                         (squash(new), min(2, n))))
        return sorted(out, key=str)
    return nexts

def sold_twice(world):
    return world[1] == 2

start = (squash(INIT), 0)
print(find(start, rough("AB"), sold_twice))
print(find(start, rough("ABC"), sold_twice))
