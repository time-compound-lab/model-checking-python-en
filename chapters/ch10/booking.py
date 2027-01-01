# booking.py
# Payment notices carry no number that tells
# payments apart, so each person is shown the
# page only once.
INIT = (None, None, frozenset(), frozenset())

def step(state, event):
    holder, owner, guided, paid = state
    kind, person = event
    if kind == "request":
        if (owner is None and holder is None and
                person not in guided | paid):
            return ((person, owner, guided | {person},
                     paid), [("page", person)])
    elif kind == "payment":
        if person in paid:
            return state, []
        paid = paid | {person}
        if owner is None and holder in (None, person):
            return ((None, person, guided, paid),
                    [("ticket", person)])
        return ((holder, owner, guided, paid),
                [("refund", person)])
    elif kind == "timeout":
        if holder == person:
            return (None, owner, guided, paid), []
    return state, []

from branch import *

def put(t, i, value):
    return t[:i] + (value,) + t[i + 1:]

def moves(step):
    def nexts(world):
        state, page, clock, paid, sold = world
        out = []
        for i, p in enumerate("AB"):
            if sold:
                break
            acts = [("request", True),
                    ("pays", page[i]),
                    ("timeout", clock[i]),
                    ("repeat", paid[i])]
            for act, ok in acts:
                if not ok:
                    continue
                pg, ck, pd = page, clock, paid
                won, kind = "", act
                if act == "pays":
                    pg = put(pg, i, pg[i] - 1)
                    pd = put(pd, i, 1)
                if act == "timeout":
                    ck = put(ck, i, ck[i] - 1)
                if act in ("pays", "repeat"):
                    kind = "payment"
                new, orders = step(state, (kind, p))
                for what, q in orders:
                    j = "AB".index(q)
                    if what == "page":
                        n = min(2, pg[j] + 1)
                        pg = put(pg, j, n)
                        n = min(2, ck[j] + 1)
                        ck = put(ck, j, n)
                    if what == "ticket":
                        won = q
                out.append((p + " " + act,
                            (new, pg, ck, pd, won)))
        return out or [("end", world)]
    return nexts

START = (INIT, (0, 0), (0, 0), (0, 0), "")
g = graph(START, moves(step))
a_won = {w for w in g if w[4] == "A"}
sold = {w for w in g if w[4]}
dead = set(g) - EF(g, a_won) - sold
print(len(g), len(dead))

from checker import find

def no_road(world):
    return world in dead

print(", ".join(find(START, moves(step), no_road)))
