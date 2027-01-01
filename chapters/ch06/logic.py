# logic.py
def Not(f): return ("not", f)
def And(f, g): return ("and", f, g)
def Or(f, g): return ("or", f, g)
def X(f): return ("next", f)
def U(f, g): return ("until", f, g)

def F(f): return U(True, f)
def G(f): return Not(F(Not(f)))
def Imp(f, g): return Or(Not(f), g)

def values(f, line, back):
    n = len(line)
    def after(i):
        return i + 1 if i + 1 < n else back
    if f is True:
        return [True] * n
    if isinstance(f, str):
        return [f in marks for marks in line]
    a = values(f[1], line, back)
    if f[0] == "not":
        return [not v for v in a]
    if f[0] == "next":
        return [a[after(i)] for i in range(n)]
    b = values(f[2], line, back)
    if f[0] == "and":
        return [x and y for x, y in zip(a, b)]
    if f[0] == "or":
        return [x or y for x, y in zip(a, b)]
    for _ in range(n):
        b = [b[i] or (a[i] and b[after(i)])
             for i in range(n)]
    return b

def holds(f, way, loop):
    return values(f, way + loop, len(way))[0]
