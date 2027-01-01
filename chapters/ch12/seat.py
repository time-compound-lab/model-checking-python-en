# seat.py
INIT = ("vacant", None)


def step(state, event):
    status, holder = state
    kind, person = event

    if kind == "request":
        if status == "vacant":
            return ("awaiting payment", person), [
                ("page", person)]
        return state, []

    if kind == "payment":
        if (status == "awaiting payment"
                and person == holder):
            return ("ticketed", person), [
                ("ticket", person)]
        return state, [("refund", person)]

    if kind == "timeout":
        if (status == "awaiting payment"
                and person == holder):
            return INIT, []
        return state, []

    return state, []

from checker import find

PEOPLE = "AB"

def count(log, what, person):
    return log.count((what, person))

def moves(step, limit=2):
    def nexts(world):
        state, log = world
        out = []
        def add(name, event, fact):
            new, orders = step(state, event)
            log2 = sorted([*log, fact, *orders])
            out.append((name, (new, tuple(log2))))
        for p in PEOPLE:
            asked = count(log, "request", p)
            shown = count(log, "page", p)
            late = count(log, "timeout", p)
            paid = count(log, "pays", p)
            again = count(log, "repeat", p)
            pay = ("payment", p)
            if asked < limit:
                e = ("request", p)
                add(p + " request", e, e)
            if late < shown:
                e = ("timeout", p)
                add(p + " timeout", e, e)
            if paid < shown:
                add(p + " pays", pay, ("pays", p))
            if again < paid:
                add(p + " repeat", pay, ("repeat", p))
        return out
    return nexts

def two_tickets(world):
    log = world[1]
    n = sum(count(log, "ticket", p) for p in PEOPLE)
    return n > 1

def wrong_money(world):
    log = world[1]
    for p in PEOPLE:
        got = count(log, "ticket", p)
        got += count(log, "refund", p)
        if got != count(log, "pays", p):
            return True
    return False

def check(init, step, goal):
    start = (init, ())
    if goal(start):
        return []
    return find(start, moves(step), goal)

print(check(INIT, step, two_tickets))
print(check(INIT, step, wrong_money))

# state = (ticket holder, person whose timeout
#          is pending, set of people who have
#          an unused payment page)
INIT = (None, None, frozenset())


def step(state, event):
    holder, waiting, unpaid = state
    kind, person = event

    if kind == "request":
        if (holder is None and waiting is None
                and person not in unpaid):
            return (holder, person,
                    unpaid | {person}), []
        return state, []

    if kind == "payment":
        if person not in unpaid:
            return state, []
        unpaid = unpaid - {person}
        if holder is None:
            return (person, None, unpaid), [
                ("ticket", person)]
        return (holder, waiting, unpaid), [
            ("refund", person)]

    if kind == "timeout":
        if person == waiting:
            return (holder, None, unpaid), []
        return state, []

    raise ValueError(f"unknown event: {event!r}")

def shut_out(step):
    def goal(world):
        state, log = world
        for p in PEOPLE:
            if ("ticket", p) in log:
                return False
            late = count(log, "timeout", p)
            if late < count(log, "page", p):
                return False
        for p in PEOPLE:
            paid = count(log, "pays", p)
            if paid == count(log, "page", p):
                e = ("request", p)
                orders = step(state, e)[1]
                if ("page", p) not in orders:
                    return True
        return False
    return goal

print(check(INIT, step, two_tickets))
print(check(INIT, step, wrong_money))
print(check(INIT, step, shut_out(step)))


# Chapter 4

def facts(init, step):
    seen = [(init, ())]
    known = set(seen)
    for world in seen:
        for _, new in moves(step)(world):
            if new not in known:
                known.add(new)
                seen.append(new)
    kinds = {what for _, log in seen
             for what, person in log}
    return len(seen), sorted(kinds)

print(facts(INIT, step))

silent = step

def step(state, event):
    new, orders = silent(state, event)
    if event[0] == "request" and new != state:
        orders = [("page", event[1])]
    return new, orders

number, kinds = facts(INIT, step)
print(number)
print(", ".join(kinds))

def drop(what):
    def broken(state, event):
        new, orders = step(state, event)
        return new, [o for o in orders
                     if o[0] != what]
    return broken

def twice(what):
    def broken(state, event):
        new, orders = step(state, event)
        extra = [o for o in orders if o[0] == what]
        return new, orders + extra
    return broken

for what in ["page", "ticket", "refund"]:
    for hurt in [drop, twice]:
        bad = hurt(what)
        goals = [two_tickets, wrong_money,
                 shut_out(bad)]
        rings = [check(INIT, bad, goal) is not None
                 for goal in goals]
        print(what, hurt.__name__, rings)

def shaky(step, save_first):
    def nexts(world):
        state, log = world
        out = []
        def add(name, event, fact):
            new, orders = step(state, event)
            def put(kept, *more):
                log2 = sorted([*log, fact, *more])
                return kept, tuple(log2)
            out.append((name, put(new, *orders)))
            if count(log, "crash", "") == 0:
                lost = ("crash", "")
                if save_first:
                    half = put(new, lost)
                else:
                    half = put(state, lost, *orders)
                out.append((name + " + crash", half))
        paid = count(log, "pays", "A")
        e = ("request", "A")
        pay = ("payment", "A")
        if count(log, "request", "A") == 0:
            add("request", e, e)
        if paid < count(log, "page", "A"):
            add("pays", pay, ("pays", "A"))
        if count(log, "repeat", "A") < paid:
            add("repeat", pay, ("repeat", "A"))
        return out
    return nexts

def got(log):
    return (count(log, "ticket", "A")
            + count(log, "refund", "A"))

def too_much(world):
    log = world[1]
    return got(log) > count(log, "pays", "A")

def nothing(world):
    log = world[1]
    return count(log, "repeat", "A") > got(log)

start = (INIT, ())
print(find(start, shaky(step, False), too_much))
print(find(start, shaky(step, True), nothing))
