# button.py
from checker import find

def naive(me):
    seat = yield ("read", "seat")
    if seat is not None:
        return False
    yield ("write", "seat", me)
    return True

job = naive("A")
print(next(job))
print(job.send(None))

def look(prog, me, past):
    job = prog(me)
    try:
        ask = next(job)
        for answer in past:
            ask = job.send(answer)
        return ask
    except StopIteration as end:
        return ("done", end.value)

def touch(db, ask):
    data = dict(db)
    kind, name, *rest = ask
    answer = None
    if kind == "read":
        answer = data.get(name)
    if kind == "write":
        data[name] = rest[0]
    if kind == "swap":
        answer = data.get(name) == rest[0]
        if answer:
            data[name] = rest[1]
    return tuple(sorted(data.items())), answer

print(look(naive, "A", []))
print(look(naive, "A", [None]))
print(look(naive, "A", ["B"]))

def moves(prog, limit=12):
    def nexts(world):
        db, pasts = world[0], list(world[1:])
        out = []
        for i, me in enumerate("AB"):
            ask = look(prog, me, pasts[i])
            if ask[0] == "done":
                continue
            if len(pasts[i]) >= limit:
                continue
            new, answer = touch(db, ask)
            after = pasts[:]
            after[i] += (answer,)
            name = f"{me} {ask[0]} {ask[1]}"
            out.append((name, (new, *after)))
        return out
    return nexts

def results(prog, world):
    return [look(prog, me, past)
            for me, past in zip("AB", world[1:])]

def ends(prog, a, b):
    want = [("done", a), ("done", b)]
    return lambda world: results(prog, world) == want

def check(prog, a, b):
    start = ((), (), ())
    return find(start, moves(prog), ends(prog, a, b))

for name in check(naive, True, True):
    print(name)

def splitter(me):
    yield ("write", "asker", me)
    if (yield ("read", "door")):
        return False
    yield ("write", "door", True)
    if (yield ("read", "asker")) != me:
        return False
    yield ("write", "seat", me)
    return True

print(check(splitter, True, True))
print(check(splitter, True, False) is not None)
for name in check(splitter, False, False):
    print(name)

def peterson(me):
    other = "B" if me == "A" else "A"
    my_flag = "flag_" + me
    other_flag = "flag_" + other
    yield ("write", my_flag, True)
    yield ("write", "turn", other)
    while True:
        their_flag = yield ("read", other_flag)
        if not their_flag:
            break
        turn = yield ("read", "turn")
        if turn != other:
            break
    seat = yield ("read", "seat")
    if seat is None:
        yield ("write", "seat", me)
        got = True
    else:
        got = False
    yield ("write", my_flag, False)
    return got

print(check(peterson, True, True))
print(check(peterson, False, False))
print(check(peterson, True, False) is not None)

def stuck(prog, me, world, steps=30):
    i = "AB".index(me)
    db, past = world[0], world[1 + i]
    for _ in range(steps):
        ask = look(prog, me, past)
        if ask[0] == "done":
            return False
        db, answer = touch(db, ask)
        past += (answer,)
    return True

def waits(prog):
    start = ((), (), ())
    return find(start, moves(prog),
                lambda w: stuck(prog, "A", w))

print(waits(splitter))
print(waits(peterson))

def swap(me):
    return (yield ("swap", "seat", None, me))

print(check(swap, True, True))
print(check(swap, False, False))
print(waits(swap))
