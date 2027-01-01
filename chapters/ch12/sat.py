# sat.py
def solve(rules, known=frozenset()):
    while True:
        rules = [[x for x in r if -x not in known]
                 for r in rules
                 if not any(x in known for x in r)]
        if [] in rules:
            return None
        ones = [r[0] for r in rules if len(r) == 1]
        if not ones:
            break
        known |= {ones[0]}
    if not rules:
        return known
    x = rules[0][0]
    return (solve(rules, known | {x})
            or solve(rules, known | {-x}))

def tidy(f, rules, num):
    def new():
        num[len(num)] = len(num) + 1
        return len(num)
    if isinstance(f, str):
        if f not in num:
            num[f] = len(num) + 1
        return num[f]
    a = tidy(f[1], rules, num)
    if f[0] == "not":
        return -a
    b = tidy(f[2], rules, num)
    sign = 1 if f[0] == "and" else -1
    y = new()
    rules += [[-y, sign * a], [-y, sign * b],
              [y, -sign * a, -sign * b]]
    return sign * y

def differ(f, g):
    rules, num = [], {}
    a = tidy(f, rules, num)
    b = tidy(g, rules, num)
    got = solve(rules + [[a], [-b]])
    return got and [
        k for k, n in num.items()
        if isinstance(k, str) and n in got]
