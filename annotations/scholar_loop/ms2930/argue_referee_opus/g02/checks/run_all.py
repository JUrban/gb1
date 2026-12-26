"""Referee's own checks for R280.  Relations are sets of pairs; nothing is taken from proof/checks."""
import itertools, random
random.seed(280)

def out(k, ok, t): print(k, 'PASS' if ok else 'FAIL', t)

def allrel(n):
    P = [(x, y) for x in range(n) for y in range(n)]
    for m in range(1 << len(P)):
        yield {p for i, p in enumerate(P) if m >> i & 1}

def isW(Y, n):   # the page's clause, literally, over pairs with a common successor
    return all((v, y) in Y for (x, u) in Y for (y, u2) in Y if u2 == u for (v, x2) in Y if x2 == x)

def K(Y, n):     # reflexive transitive closure (= chain), by Warshall
    R = [[x == y or (x, y) in Y for y in range(n)] for x in range(n)]
    for k in range(n):
        for i in range(n):
            if R[i][k]:
                for j in range(n):
                    if R[k][j]: R[i][j] = True
    return R

def less(Y, n, R): return {(x, y) for (x, z) in Y for y in range(n) if R[z][y]}

def examine(Y, n, r):
    """r collects failures: step lemma, base, order after completion, layers"""
    R = K(Y, n); L = less(Y, n, R)
    # step of the induction on its own, for every x (not only in the chain of e)
    for (x, x1) in Y:
        if (x1, x1) in L and (x, x) not in L: r['step'] += 1
    pred = {y: {x for x in range(n) if (x, y) in Y} for y in range(n)}
    for e in range(n):
        if pred[e]: continue
        N = {y for y in range(n) if R[e][y]}
        if (e, e) in L: r['base'] += 1
        C = {(x, y) for (x, y) in L if x in N} | {(x, y) for x in range(n) if x not in N for y in N}
        if any((x, x) in C for x in range(n)) or any((a, d) not in C for (a, b) in C for (c, d) in C if b == c): r['order'] += 1
        if any(not any((x, y) in C for y in range(n)) for x in range(n) if x not in N or any((x, z) in Y for z in range(n))): r['last'] += 1
        r['cases'] += 1
    # layers of S14
    lay = [{x for x in range(n) if not pred[x]}]
    for _ in range(2 * n): lay.append({y for (x, y) in Y if x in lay[-1]})
    if any(lay[i] & lay[j] for i in range(len(lay)) for j in range(i)): r['layers'] += 1

r = dict.fromkeys(('step', 'base', 'order', 'last', 'layers', 'cases'), 0); nW = 0
for n in (1, 2, 3):
    for Y in allrel(n):
        if isW(Y, n): nW += 1; examine(Y, n, r)
# 4..7 things: W-relations are "classes to classes" relations: things with a common successor have equal predecessors
for _ in range(20000):
    n = random.randint(4, 7); Y = set()
    k = random.randint(1, n); cl = [random.randrange(k) for _ in range(n)]
    for u in range(n):
        if random.random() < .8:
            c = random.randrange(k); Y |= {(x, u) for x in range(n) if cl[x] == c and random.random() < .8}
    if isW(Y, n): nW += 1; examine(Y, n, r)
out('J01', r['step'] == 0 and r['base'] == 0, f"S8: step (x<x follows from x'<x' for x->x') and base case, {nW} relations with W, all of 1-3 things, random 4-7")
out('J02', r['order'] == 0 and r['last'] == 0, f"S7, S9, S10: the completed '<' is an order and has no last thing except at the edge ({r['cases']} cases)")
out('J03', r['layers'] == 0, "S14: with W the layers above the things without predecessor are disjoint")

# J04 the step fails without W, and with only 'x'->x' excluded'
c = 0
for Y in allrel(3):
    if not isW(Y, 3):
        q = dict.fromkeys(r, 0); examine(Y, 3, q); c += q['step'] > 0
out('J04', c > 0, f"control: without W the step of the induction fails ({c} relations of 3 things)")

# J05 comparability in the chain of a under a function (S12), all functions with 1-5 things, cycles allowed
ok = True; m = 0
for n in range(1, 6):
    for f in itertools.product([None, *range(n)], repeat=n):
        R = K({(x, y) for x, y in enumerate(f) if y is not None}, n)
        for a in range(n):
            N = [y for y in range(n) if R[a][y]]; m += 1
            ok &= all(R[x][y] or R[y][x] for x in N for y in N)
            ok &= all(x == y or not R[x][y] or R[f[x]][y] for x in N for y in N)
out('J05', ok, f"S12: any two things of a chain under a function are comparable, and the later is in the chain of f(earlier) ({m} chains)")

# J06, J07  rational numbers with 0, 1, 2 parameters: search for an invariant relation with W, total, a thing without predecessor
def solve(clauses, val):
    while True:                       # unit propagation
        unit = None; rest = []
        for c in clauses:
            if any(val.get(abs(l)) == (l > 0) for l in c): continue
            d = [l for l in c if abs(l) not in val]
            if not d: return None
            if len(d) == 1: unit = d[0]; val = {**val, abs(unit): unit > 0}
            rest.append(d)
        clauses = rest
        if unit is None: break
    if not clauses: return val
    c = min(clauses, key=len); l = c[0]
    for s in (l > 0, l < 0):
        w = solve(clauses, {**val, abs(l): s})
        if w is not None: return w
    return None

def model(p):
    par = [10 * i for i in range(p)]
    pts = sorted({q for a in par for q in [a] + [a + i for i in range(1, 5)]} | {-4, -3, -2, -1})
    cls = lambda x: sum((x >= a) + (x > a) for a in par)
    num = {}
    t = lambda x, y: num.setdefault((cls(x), cls(y), (x > y) - (x < y)), len(num) + 1)
    T = {(x, y): t(x, y) for x in pts for y in pts}
    W = {(frozenset((-T[x, u], -T[y, u], -T[v, x])), T[v, y]) for x in pts for y in pts for u in pts for v in pts}
    W = [sorted(a) + [g] for a, g in W if -g not in a]
    k = 2 * p + 1
    tot = [[i for (a, b, s), i in num.items() if a == c] for c in range(k)]
    nop = [[[-i] for (a, b, s), i in num.items() if b == c] for c in range(k)]
    return num, W, tot, nop
good = ctl = True; sizes = []
for p in (0, 1, 2):
    num, W, tot, nop = model(p); sizes.append(len(num))
    good &= all(solve(W + tot + c, {}) is None for c in nop)
    ctl &= solve(W + tot, {}) is not None and (p == 0 or any(solve(tot + c, {}) is not None for c in nop))
out('J06', good, f"S14: rational numbers, 0-2 fixed things ({sizes} pair types): no invariant relation is total with W and leaves a thing without predecessor")
out('J07', ctl, "control: dropping W, or dropping the thing without predecessor, such relations exist")

# J08 pairs: 4 pairs, pairs 0,1 exceptional: functions commuting with the exchanges of pairs 2 and 3
s = [lambda x, q=q: x ^ 1 if x // 2 == q else x for q in (2, 3)]
c = inj = 0; ok = True
for ex in itertools.product(range(8), repeat=4):
    for a, b in itertools.product(range(8), repeat=2):
        f = list(ex) + [a, s[0](a), b, s[1](b)]
        if all(f[g(x)] == g(f[x]) for g in s for x in range(8)):
            c += 1
            if len(set(f)) == 8: inj += 1; ok &= {f[4], f[5]} == {4, 5} and {f[6], f[7]} == {6, 7}
out('J08', ok and inj > 0, f"S15: {inj} one-one functions among {c} allowed ones, each keeps every unexceptional pair, so omits nothing")

# J09 in the same domain of pairs D1 holds: order by layers, unchanged by every exchange
n = 12; O = {(x, y) for x in range(n) for y in range(n) if x // 2 < y // 2}
fl = [lambda x, q=q: x ^ 1 if x // 2 == q else x for q in range(6)]
ok = all((a, d) in O for (a, b) in O for (e, d) in O if b == e) and all((x, x) not in O for x in range(n)) \
    and all({(g(x), g(y)) for (x, y) in O} == O for g in fl) and all(any((x, y) in O for y in range(n)) for x in range(n - 2))
out('J09', ok, "the pairs alone already refute D1 to D2: the order by layers is allowed and has no last thing (window of 6 layers)")
