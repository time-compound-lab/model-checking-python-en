# shipping.py
from itertools import combinations
from bdd import *

def some(kind):
    return "(" + " or ".join(
        f"{kind}{i}" for i in range(1, 9)) + ")"

PAIRS = combinations(range(1, 9), 2)
TWO = " or ".join(f"item{i} and item{j}"
                  for i, j in PAIRS)
TWO = f"({TWO})"

ORDER += ["remote", "member", "first", "coupon"]
ORDER += [f"{k}{i}" for k in ["big", "cold", "item"]
          for i in range(1, 9)]

main = f"""(member or first) and coupon
 and not remote and not {some('big')}
 and (not {some('cold')} or member and {TWO})"""
far = f"remote and member and not {some('big')}"

rules = {
    "no coupon needed": f"{main} or {far}",
    "coupon needed": f"{main} or {far} and coupon",
    "if cold, two or more":
        f"""{main} or {far} and coupon
 and (not {some('cold')} or {TWO})"""}
pics = {}
for name, text in rules.items():
    f = draw(read(" ".join(text.split())))
    pics[name] = f
    print(name + ":", size(f), f"{count(f):,}")

def gap(a, b):
    f = pick(a, pick(b, False, True), False)
    if f is False:
        return None
    return [k for k, v in example(f).items() if v]

a, b, c = pics.values()
print(gap(a, b), gap(b, a))
print(gap(b, c), gap(c, b))


# Chapter 11

from sat import differ

full = [read(" ".join(t.split()))
        for t in rules.values()]
print(differ(full[0], full[1]))
print(differ(full[1], full[0]))
print(differ(full[1], full[2]) is not None)
