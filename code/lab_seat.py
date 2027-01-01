"""Check the 80 booking systems from Chapter 1 in boxes of different sizes (Chapter 2), in a world
that can crash (Chapter 4), and for a way to buy that is still open (Chapter 10).

    python3 code/lab_seat.py box   measure the box-size table again and write research/ai_seat/box.json
                                   (about 2 minutes)
"""
import collections
import json
import re
import sys
from pathlib import Path

SEAT = Path(__file__).resolve().parent.parent / "research" / "ai_seat"

Counter = collections.Counter


def code_of(f):
    t = f.read_text(encoding="utf-8")
    m = re.search(r"```(?:python)?\n(.*?)```", t, re.S)
    return m[1] if m else t


def codes():
    out = {}
    for f in sorted(SEAT.glob("replies/*/*.txt")):
        ns = {}
        exec(code_of(f), ns)
        out[f.stem[0], f.parent.name[7:12], f.stem[2:]] = ns["INIT"], ns["step"]
    return out


def explore(init, step, numbered, people, limit, again=1, cap=10**7):
    """The names of the broken promises, and the number of worlds"""
    bad, todo, seen = set(), [(init, frozenset())], {(init, frozenset())}
    while todo:
        if len(seen) > cap:
            return bad, None
        st, log = todo.pop()
        c = Counter(dict(log))
        if sum(c["ticket", p] for p in people) > 1:
            bad.add("tickets")
        if any(c["ticket", p] + c["refund", p] != c["pays", p] for p in people):
            bad.add("money")
        free = not any(c["ticket", p] or c["timeout", p] < c["page", p] for p in people)
        ev = []
        for p in people:
            n = c["pays", p]
            tag = lambda i: (p + str(i),) if numbered else ()
            if free and n == c["page", p] and ("page", p) not in step(st, ("request", p))[1]:
                bad.add("shut out")
            if c["request", p] < limit:
                ev.append((("request", p), ("request", p)))
            if c["timeout", p] < c["page", p]:
                ev.append((("timeout", p), ("timeout", p)))
            if n < c["page", p]:
                ev.append((("payment", p) + tag(n + 1), ("pays", p)))
            for i in range(1, n + 1):
                if c["repeat", p, i] < again:
                    ev.append((("payment", p) + tag(i), ("repeat", p, i)))
        for e, f in ev:
            d = c.copy()
            d[f] += 1
            new, orders = step(st, e)
            for x in orders:
                d[tuple(x)] += 1
            w = (new, frozenset((k, v) for k, v in d.items() if v))
            if w not in seen:
                seen.add(w)
                todo.append(w)
    return bad, len(seen)


def crash(init, step, save_first, num):
    """A world that crashes at most once. Customers A and B, one request each.
    Is too much handed out, or nothing at all?"""
    start = (init, frozenset())
    seen, todo = {start}, [start]
    for st, log in todo:
        c = Counter(dict(log))
        for p in "AB":
            got = c["ticket", p] + c["refund", p]
            if (not save_first and got > c["pays", p]) or (save_first and c["repeat", p] > got):
                return True
        ev = []
        for p in "AB":
            tag = lambda i: (p + str(i),) if num else ()
            if c["request", p] < 1:
                ev.append((("request", p), ("request", p)))
            if c["pays", p] < c["page", p]:
                ev.append((("payment", p) + tag(c["pays", p] + 1), ("pays", p)))
            if c["repeat", p] < c["pays", p]:
                ev.append((("payment", p) + tag(c["pays", p]), ("repeat", p)))
        for e, f in ev:
            new, orders = step(st, e)
            full = [(new, [tuple(o) for o in orders])]
            if not c["crash"]:
                full.append((new, ["crash"]) if save_first else (st, ["crash"] + [tuple(o) for o in orders]))
            for s2, facts in full:
                d = c.copy()
                d.update([f] + facts)
                w = (s2, frozenset((k, v) for k, v in d.items() if v))
                if w not in seen:
                    seen.add(w)
                    todo.append(w)
    return False


def timeout_twice(init, step, num):
    """When timeout notices can also arrive twice, is any of the three promises broken?"""
    def wrapped(st, ev):
        return step(st, ev)
    start = (init, frozenset())
    seen, todo = {start}, [start]
    for st, log in todo:
        c = Counter(dict(log))
        if sum(c["ticket", p] for p in "AB") > 1 or any(c["ticket", p] + c["refund", p] != c["pays", p] for p in "AB"):
            return True
        free = not any(c["ticket", p] or c["timeout", p] < c["page", p] for p in "AB")
        ev = []
        for p in "AB":
            n = c["pays", p]
            tag = lambda i: (p + str(i),) if num else ()
            if free and n == c["page", p] and ("page", p) not in wrapped(st, ("request", p))[1]:
                return True
            if c["request", p] < 2:
                ev.append((("request", p), ("request", p)))
            if c["timeout", p] < c["page", p]:
                ev.append((("timeout", p), ("timeout", p)))
            if c["repeat timeout", p] < c["timeout", p]:
                ev.append((("timeout", p), ("repeat timeout", p)))
            if n < c["page", p]:
                ev.append((("payment", p) + tag(n + 1), ("pays", p)))
            for i in range(1, n + 1):
                if not c["repeat", p, i]:
                    ev.append((("payment", p) + tag(i), ("repeat", p, i)))
        for e, f in ev:
            new, orders = step(st, e)
            d = c.copy()
            d.update([f] + [tuple(o) for o in orders])
            w = (new, frozenset((k, v) for k, v in d.items() if v))
            if w not in seen:
                seen.add(w)
                todo.append(w)
    return False


def no_way_back(init, step, cap=20000):
    """With no limit on requests, is there an unsold state with no way left to give that person a ticket?
    Returns the people this can happen to, and whether the search was cut off"""
    start = (init, (0, 0), (0, 0), (0, 0), "")
    seen, todo, done = {start}, [start], set()
    back = collections.defaultdict(list)
    for w in todo:
        if len(seen) > cap:
            break
        done.add(w)
        st, pages, timers, paid, sold = w
        if sold:
            continue
        for i, p in enumerate("AB"):
            for what, ok in [("request", 1), ("pays", pages[i]), ("timeout", timers[i]), ("repeat", paid[i])]:
                if not ok:
                    continue
                a, b, c = list(pages), list(timers), list(paid)
                ev = (what, p)
                if what == "pays":
                    a[i] -= 1
                    c[i] = 1
                if what == "timeout":
                    b[i] -= 1
                if what in ("pays", "repeat"):
                    ev = ("payment", p)
                new, orders = step(st, ev)
                s2 = ""
                for k, q in orders:
                    j = "AB".index(q)
                    if k == "page":
                        a[j], b[j] = min(2, a[j] + 1), min(2, b[j] + 1)
                    if k == "ticket":
                        s2 = q
                v = (new, tuple(a), tuple(b), tuple(c), s2)
                back[v].append(w)
                if v not in seen:
                    seen.add(v)
                    todo.append(v)
    out = ""
    for who in "AB":
        good = {w for w in seen if w[4] == who or w not in done}
        st = list(good)
        while st:
            for u in back[st.pop()]:
                if u not in good:
                    good.add(u)
                    st.append(u)
        if any(not w[4] for w in seen - good):
            out += who
    return out, len(done) < len(seen)


if __name__ == "__main__":
    if sys.argv[1:] == ["box"]:
        rows = []
        for people, limit in [("A", 1), ("A", 2), ("AB", 1), ("AB", 2), ("AB", 3), ("ABC", 1), ("ABC", 2)]:
            got = [explore(i, s, k[0] == "3", people, limit) for k, (i, s) in codes().items()]
            rows.append([len(people), limit, sum(bool(b) for b, _ in got), max(n for _, n in got)])
            print(rows[-1], flush=True)
        (SEAT / "box.json").write_text(json.dumps(rows) + "\n", encoding="utf-8")
