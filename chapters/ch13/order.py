# order.py
from bdd import *

def pairs(n):
    f = True
    for i in range(n):
        a, b = f"a{i}", f"b{i}"
        same = Or(And(a, b), And(Not(a), Not(b)))
        f = And(f, same) if f is not True else same
    return f

for n in (4, 8, 12):
    row = []
    for near in (True, False):
        nodes.clear()
        memo.clear()
        ORDER[:] = sorted(
            [k + str(i) for k in "ab"
             for i in range(n)],
            key=lambda s: (int(s[1:]), s)
            if near else (s[0], int(s[1:])))
        row.append(size(draw(pairs(n))))
    print(n, row)
