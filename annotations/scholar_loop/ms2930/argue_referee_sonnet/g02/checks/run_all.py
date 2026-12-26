"""Referee's own checks (R280).  Relations are sets of pairs on range(n)."""
import itertools, random

def out(k, ok, text): print(f"{k} {'PASS' if ok else 'FAIL'} {text}")
def succ(R, x): return [y for (a, y) in R if a == x]
def chain(R, a):
    s, todo = {a}, [a]
    while todo:
        x = todo.pop()
        for y in succ(R, x):
            if y not in s: s.add(y); todo.append(y)
    return s
def W(R):
    return all((v, y) in R for (x, u) in R for (y, u2) in R if u == u2 for (v, x2) in R if x2 == x)
def lt(R):
    n = {p for e in R for p in e}
    return {(x, y) for x in n for z in succ(R, x) for y in chain(R, z)}

def random_W(rng, n):
    R = {(a, b) for a in range(n) for b in range(n) if rng.random() < rng.choice((.08, .15, .25, .4))}
    while True:  # close under W
        new = {(v, y) for (x, u) in R for (y, u2) in R if u == u2 for (v, x2) in R if x2 == x} - R
        if not new: return R
        R |= new

# J01/J02: lemma of S8 step, and S7/S8/S10 on random W relations up to 9 things
rng = random.Random(7); cases = 0; steps = True; orders = True; lin_fail = None
for _ in range(60000):
    n = rng.randint(2, 9); R = random_W(rng, n)
    free = [e for e in range(n) if not any(b == e for a, b in R)]
    if not free: continue
    e = rng.choice(free); N = chain(R, e); L = lt(R); cases += 1
    for x in N:
        for x1 in succ(R, x):
            if (x1, x1) in L and (x, x) not in L: steps = False
    C = {(x, y) for (x, y) in L if x in N and y in N} | {(x, y) for x in range(n) if x not in N for y in N}
    orders &= all((x, x) not in C for x in range(n)) and all((a, c) in C for a, b in C for b2, c in C if b == b2)
    if lin_fail is None:
        for x, y in itertools.combinations(range(n), 2):
            if (x, y) not in C and (y, x) not in C: lin_fail = (n, sorted(R), e, x, y); break
out("J01", steps, f"S8 step (x'<x' gives x<x) on {cases} random W relations, up to 9 things")
out("J02", orders, "S10: the completed relation is irreflexive and transitive on the same cases")
out("J03", lin_fail is not None, f"if 'Ord' asked for connexity (p.124 r05) S10 would not give it: unrelated pair {lin_fail and lin_fail[3:]}")

# J04: is chain comparability needed and true (S12)? all partial functions on <=6 things
ok = True; c = 0
for n in range(1, 7):
    for f in itertools.product([None] + list(range(n)), repeat=n):
        R = {(x, y) for x, y in enumerate(f) if y is not None}
        K = [chain(R, x) for x in range(n)]
        for a in range(n):
            c += 1
            ok &= all(x in K[y] or y in K[x] for x in K[a] for y in K[a])
out("J04", ok, f"S12: any two things of the chain of a function are chain-comparable ({c} cases)")

# J05: S14 with TWO and THREE parameters (rationals, relations invariant over E), by exhaustive backtracking
def otype(t):
    r = {v: i for i, v in enumerate(sorted(set(t)))}
    return tuple(r[v] for v in t)
def solve(clauses, val):
    val = dict(val)
    while True:
        unit = None; open_ = None
        for cl in clauses:
            sat = False; un = []
            for v, s in cl:
                if v not in val: un.append((v, s))
                elif val[v] == s: sat = True; break
            if sat: continue
            if not un: return False
            if len(set(un)) == 1: unit = un[0]; break
            if open_ is None or len(un) < len(open_): open_ = un
        if unit: val[unit[0]] = unit[1]; continue
        if open_ is None: return True
        v = open_[0][0]
        return solve(clauses, {**val, v: True}) or solve(clauses, {**val, v: False})

def rationals(k, need_free=True, need_W=True):
    E = [10 * i for i in range(k)]
    pts = sorted(set(E) | {10 * i + d for i in range(-1, k) for d in (1, 2, 3, 4, 5, 6, 7)})
    T = lambda x, y: otype(tuple(E) + (x, y))
    var = {}
    for x in pts:
        for y in pts: var.setdefault(T(x, y), len(var))
    P = lambda x: otype(tuple(E) + (x,))
    reps = {}
    for x in pts:
        reps.setdefault(P(x), []).append(x)
    reps = {o: l[len(l) // 2] for o, l in reps.items()}
    base = set()
    for x in reps.values():
        base.add(tuple(sorted({(var[T(x, y)], True) for y in pts})))
    if need_W:
        # order types of x,y,u,v over E: x,u fixed representatives per orbit of the pair
        for x in pts:
            if x not in reps.values(): continue
            for y in pts:
                for u in pts:
                    for v in pts:
                        cl = {(var[T(x, u)], False), (var[T(y, u)], False), (var[T(v, x)], False), (var[T(v, y)], True)}
                        if not ((var[T(v, y)], False) in cl): base.add(tuple(sorted(cl)))
    base = sorted(base, key=len)
    if not need_free: return solve(base, {}), len(var)
    for u in reps.values():
        val = {var[T(x, u)]: False for x in pts}
        if solve(base, val): return True, len(var)
    return False, len(var)

res = {k: rationals(k) for k in (1, 2)}
ctl = rationals(2, need_free=False)[0] and rationals(2, need_W=False)[0]
out("J05", not res[1][0] and not res[2][0] and ctl,
    f"S14: no invariant relation with W, total, and a thing without predecessor for 1 and 2 parameters ({res[1][1]}, {res[2][1]} pair orbits); controls without one demand are satisfiable")

# J06: S15, pairs: one exceptional pair and three ordinary ones; one-one total maps commuting with the ordinary flips
pts = range(8)
fl = [lambda x, p=p: x ^ 1 if x // 2 == p else x for p in (1, 2, 3)]
cnt = 0; ok = True
for f in itertools.permutations(pts):   # a one-one total map of a finite set
    pass_ = all(f[s(x)] == s(f[x]) for s in fl for x in pts)
    if pass_: cnt += 1; ok &= all(f[x] // 2 == x // 2 for x in range(2, 8))
out("J06", ok and cnt > 0, f"S15 finite piece: {cnt} one-one commuting maps, all keep every ordinary pair")

# J07: S4: without identity clause, W does not give one-one-ness or functionality
R = {(0, 1), (0, 2)}
out("J07", W(R) and len(succ(R, 0)) == 2, "S4: W alone allows two values; 'may replace' is about existence only, not implication")
