# checker.py
def find(start, nexts, goal):
    ways = [([], start)]
    seen = {start}
    # ways grows at the end while we loop over it
    for way, here in ways:
        for name, there in nexts(here):
            if goal(there):
                return way + [name]
            if there not in seen:
                seen.add(there)
                ways.append((way + [name], there))
    return None
