# points.py
from checker import find

# state is (points, order status, points used)
INIT = (100, "none", 0)

def step(state, event):
    points, order, used = state
    if event == "order" and order == "none":
        return (points - 100, "placed", 100), []
    if event == "ship" and order == "placed":
        return (points, "shipped", used), []
    if event == "cancel":
        if order == "shipped":
            return state, ["Too late to cancel"]
        return ((points + used, "canceled", used),
                ["Your order is canceled"])
    return state, []

RULES = [("order", 1), ("ship", 1), ("cancel", 2)]

def moves(step):
    def nexts(world):
        state, log = world
        out = []
        for name, most in RULES:
            if name != "order" and "order" not in log:
                continue
            if log.count(name) < most:
                new, says = step(state, name)
                out.append((name,
                            (new, log + (name,))))
        return out
    return nexts

def wrong_points(world):
    points, order, used = world[0]
    alive = order in ("placed", "shipped")
    return points + used * alive != 100

print(find((INIT, ()), moves(step), wrong_points))

def fixed(state, event):
    if event == "cancel" and state[1] == "canceled":
        return state, ["Already canceled"]
    return step(state, event)

def play(step, names):
    state = INIT
    for name in names:
        state, says = step(state, name)
    return state

print(find((INIT, ()), moves(fixed), wrong_points))
again = play(fixed, ["order", "cancel", "cancel"])
assert again[0] == 100
