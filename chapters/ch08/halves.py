# halves.py
from itertools import product
from logic import *

KINDS = [set(), {"p"}, {"q"}, {"p", "q"}]

def lines(n):
    return [list(x) for x in product(KINDS, repeat=n)]

TAILS = [(a, b) for n in range(2) for m in (1, 2)
         for a in lines(n) for b in lines(m)]

def lost(f, line):
    return not any(holds(f, line + a, b)
                   for a, b in TAILS)

def unroll(a, b, n):
    while len(a) < n:
        a = a + b
    return a[:n]

def kind(f):
    short = [x for n in range(3) for x in lines(n)]
    live = not any(lost(f, x) for x in short)
    safe = all(holds(f, a, b) or
               any(lost(f, unroll(a, b, n))
                   for n in range(6))
               for a, b in TAILS)
    words = ["safety"] * safe + ["liveness"] * live
    return " and ".join(words) or "neither"

for name, f in {
        "always not p": G(Not("p")),
        "eventually p": F("p"),
        "again and again p": G(F("p")),
        "if p, next q": G(Imp("p", X("q"))),
        "if p, eventually q": G(Imp("p", F("q"))),
        "p until q": U("p", "q")}.items():
    print(name + ":", kind(f))

until = U("p", "q")
weak = Or(G("p"), until)
print(kind(weak), "+", kind(F("q")))

same = all(holds(until, a, b)
           == holds(And(weak, F("q")), a, b)
           for a, b in TAILS)
print(same)
