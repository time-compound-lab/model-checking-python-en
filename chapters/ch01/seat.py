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
