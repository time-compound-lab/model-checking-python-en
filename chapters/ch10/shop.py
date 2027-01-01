# shop.py
INIT = (1, frozenset())

def _get(orders, n):
    for num, status in orders:
        if num == n:
            return status
    return None

def _set(orders, n, status):
    return frozenset(p for p in orders
                     if p[0] != n) | {(n, status)}

def step(state, event):
    stock, orders = state
    kind, n = event
    cur = _get(orders, n)
    def to(status, *out, back=0):
        new = stock + back, _set(orders, n, status)
        return new, [(what, n) for what in out]
    if kind == "order" and cur is None:
        if stock > 0:
            return to("billed", "bill", back=-1)
        return to("decline", "decline")
    if kind == "payment":
        if cur == "billed":
            return to("ship requested", "ship")
        if cur == "canceled":
            return to("done", "refund")
    if kind == "cancel":
        if cur == "billed":
            return to("canceled", back=1)
        if cur == "ship requested":
            return to("canceling", "stop")
    if kind == "shipped":
        if cur == "ship requested":
            return to("shipped")
        if cur == "canceling":
            return to("done", "refund")
    if kind == "stopped" and cur == "canceling":
        return to("done", "refund", back=1)
    return state, []

from checker import find

def todo(c):
    return c("ship") - c("sends") - c("halts")

RULES = [
    ("order", "order", lambda c: c("order") == 0),
    ("cancel", "cancel",
     lambda c: c("cancel") < c("order")),
    ("pays", "payment",
     lambda c: c("bill") > 0 and c("pays") == 0),
    ("repeat", "payment",
     lambda c: c("repeat") < c("pays")),
    ("sends", None, lambda c: todo(c) > 0),
    ("halts", None,
     lambda c: todo(c) > 0
         and c("stop") > c("halts")),
    ("shipped", "shipped",
     lambda c: c("shipped") < c("sends")),
    ("stopped", "stopped",
     lambda c: c("stopped") < c("halts")),
]

def moves(step, rules=RULES, orders=(1, 2)):
    def nexts(world):
        state, log = world
        out = []
        for n in orders:
            def c(what):
                return log.count((what, n))
            for fact, tell, can in rules:
                if not can(c):
                    continue
                new, says = state, []
                if tell:
                    new, says = step(state, (tell, n))
                more = [(fact, n), *says]
                log2 = tuple(sorted([*log, *more]))
                out.append((f"{n} {fact}",
                            (new, log2)))
        return out
    return nexts

def tally(log, n):
    def c(what):
        return log.count((what, n))
    keeps = c("sends") - c("sends back") + c("refund")
    return keeps - c("pays")

def both(world):
    return any(tally(world[1], n) > 0 for n in (1, 2))

def settled(log):
    def c(what):
        return sum(w == what for w, n in log)
    return (todo(c) == 0
            and c("sends") == c("shipped")
            and c("halts") == c("stopped")
            and c("sends back") == c("returned"))

def neither(world):
    log = world[1]
    return settled(log) and any(
        tally(log, n) < 0 for n in (1, 2))

def check(step, goal, rules=RULES):
    return find((INIT, ()), moves(step, rules), goal)

for name in check(step, both):
    print(name)
print(check(step, neither))

def let_down(world):
    def bad(n):
        def c(what):
            return world[1].count((what, n))
        return (c("pays") and c("refund")
                and not c("cancel")
                and not c("sends"))
    return any(bad(n) for n in (1, 2))

print(check(step, let_down))

BACK = RULES + [
    ("sends back", None,
     lambda c: c("sends back") < c("sends")),
    ("returned", "returned",
     lambda c: c("returned") < c("sends back")),
]
