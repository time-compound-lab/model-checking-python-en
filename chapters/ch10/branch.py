# branch.py
def graph(start, nexts):
    g, todo = {}, [start]
    for here in todo:
        if here not in g:
            g[here] = [new for _, new in nexts(here)]
            todo += g[here]
    return g

def EX(g, good):
    return {s for s in g
            if any(t in good for t in g[s])}

def EF(g, good):
    into = {s: [] for s in g}
    for s in g:
        for t in g[s]:
            into[t].append(s)
    todo = [s for s in g if s in good]
    done = set(todo)
    for t in todo:
        for s in into[t]:
            if s not in done:
                done.add(s)
                todo.append(s)
    return done

def EG(g, good):
    keep = set(good)
    while True:
        stay = keep & EX(g, keep)
        if stay == keep:
            return keep
        keep = stay

def AG(g, good):
    return set(g) - EF(g, set(g) - set(good))

def AF(g, good):
    return set(g) - EG(g, set(g) - set(good))
