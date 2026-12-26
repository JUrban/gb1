"""Referee's own checks. Own code, nothing imported from proof/. Relations are lists of successor bitmasks."""
import itertools, random, time

T0 = time.time()
num = [0]
def out(ok, text):
    num[0] += 1
    print(f"J{num[0]:02d} {'PASS' if ok else 'FAIL'} {text}", flush=True)

def bits(m, n): return [i for i in range(n) if m >> i & 1]
def preds(Y):
    n = len(Y)
    return [sum(1 << x for x in range(n) if Y[x] >> u & 1) for u in range(n)]
def W(Y):  # literally: Y(x,u) & Y(y,u) & Y(v,x) -> Y(v,y)
    P = preds(Y)
    for u in range(len(Y)):
        xs = bits(P[u], len(Y))
        if any(P[x] != P[xs[0]] for x in xs): return False
    return True
def irr(Y): return all(not Y[x] >> x & 1 for x in range(len(Y)))
def tra(Y):
    n = len(Y)
    return all(not (Y[y] & ~Y[x]) for x in range(n) for y in bits(Y[x], n))
def total(Y): return all(Y)
def nonsurj(Y): return 0 in preds(Y)
def rels(n):
    for c in range(1 << n * n): yield [(c >> n * i) & ((1 << n) - 1) for i in range(n)]

# J01 the statement on finite domains
w = d1 = count = 0
for n in (1, 2, 3, 4):
    for Y in rels(n):
        count += 1
        if total(Y):
            w += nonsurj(Y) and W(Y)
            d1 += irr(Y) and tra(Y)
out(w == 0 and d1 == 0, f"all {count} relations on 1-4 things: D2W models {w}, D1 models {d1}")

# J02 every intermediate claim of section 2, with K and N as literal intersections over all subsets Z
def lemmas(Y):
    n = len(Y); P = preds(Y); R = range(n)
    eq = [[P[x] == P[y] for y in R] for x in R]
    J = [0] * n
    for x in R:
        for w_ in R:
            if eq[w_][x]: J[x] |= Y[w_]
    closed = []
    for Z in range(1 << n):
        if all(not (J[z] & ~Z) for z in bits(Z, n)): closed.append(Z)
    full = (1 << n) - 1
    def meet(base):
        m = full
        for Z in closed:
            if not base & ~Z: m &= Z
        return m
    K = [meet(J[x]) for x in R]
    E = sum(1 << x for x in R if not P[x]); N = meet(E)
    has = lambda m, i: bool(m >> i & 1)
    for x in R:
        if Y[x] & ~J[x]: return "Y->J"
        for y in R:
            if eq[x][y] and J[x] != J[y]: return "J first arg"
            if J[x] & J[y] and not eq[x][y]: return "J injective"
            if eq[x][y] and K[x] != K[y]: return "K first arg"
            if eq[x][y] and any(has(J[z], x) != has(J[z], y) or has(K[z], x) != has(K[z], y) for z in R): return "second arg"
        for v in bits(K[x], n):
            if K[v] & ~K[x]: return "K trans"
            if not any(has(J[w_], v) and (eq[w_][x] or has(K[x], w_)) for w_ in R): return "step 3"
        if K[x] & E: return "E in chain"
        if has(N, x) and has(K[x], x): return "loop on N"
    L = [(K[x] if has(N, x) else N) for x in R]
    if not irr(L): return "L irr"
    if not tra(L): return "L trans"
    for x in R:
        if has(N, x) and Y[x] & ~L[x]: return "Y in L"
        if has(N, x) and Y[x] and not L[x]: return "last thing in N"
        if not has(N, x) and E and not L[x]: return "last thing outside N"
    # the sets L_n of section 5 are pairwise disjoint and closed under equivalence
    layers = []; cur = E
    for _ in range(n + 1):
        if not cur: break
        layers.append(cur); nxt = 0
        for x in bits(cur, n): nxt |= J[x]
        cur = nxt
    for a, b in itertools.combinations(layers, 2):
        if a & b: return "layers meet"
    return None

def random_W(n, rng):
    """random relation with W: blocks share successors; predecessors of u lie in one predecessor-class"""
    while True:
        cls = [rng.randrange(rng.randint(2, n)) for _ in range(n)]   # intended classes of things
        ids = sorted(set(cls))
        src = {c: rng.choice(ids + [None]) for c in ids}              # class -> class its predecessors lie in
        sub = {c: [x for x in range(n) if cls[x] == c] for c in ids}
        Y = [0] * n
        for c in ids:
            if src[c] is None: continue
            pool = sub[src[c]]
            chosen = [x for x in pool if rng.random() < .8] or pool[:1]
            for u in sub[c]:
                for x in chosen: Y[x] |= 1 << u
        if W(Y): return Y

bad = None; m = 0
for n in (1, 2, 3, 4):
    for Y in rels(n):
        if W(Y):
            m += 1; bad = bad or lemmas(Y)
rng = random.Random(7); r = 0; loops = 0
while r < 3000 and time.time() - T0 < 35:
    n = rng.randint(5, 9); Y = random_W(n, rng); r += 1
    loops += not irr(Y)
    bad = bad or lemmas(Y)
out(bad is None, f"section 2 claims and the disjoint layers on {m} W-relations (1-4) and {r} random ones (5-9, {loops} with loops): first failure {bad}")

# J03 section 3
c = 0; ok = True
for n in (1, 2, 3, 4, 5):
    pairs = [(i, j) for i in range(n) for j in range(n) if i != j]
    for code in range(1 << len(pairs)):
        Y = [0] * n
        for k, (i, j) in enumerate(pairs):
            if code >> k & 1: Y[i] |= 1 << j
        if tra(Y):
            c += 1; ok = ok and any(not y for y in Y)
out(ok, f"each of {c} irreflexive transitive relations on 1-5 things has a last thing")

# J04 the side remark 'for a one-one Y this is the footnote's passage': two chains x -> x+2 (cut at 12)
n = 12
Y = [(1 << x + 2) if x + 2 < n else 0 for x in range(n)]
P = preds(Y)
J = [0] * n
for x in range(n):
    for z in range(n):
        if P[z] == P[x]: J[x] |= Y[z]
def reach(R, x):
    seen = 0; todo = R[x]
    while todo & ~seen:
        new = todo & ~seen; seen |= new; todo = 0
        for y in bits(new, n): todo |= R[y]
    return seen
out(J != Y and bool(reach(J, 0) >> 3 & 1) and not reach(Y, 0) >> 3 & 1,
    "one-one Y with two starts 0,1: J differs from Y and the constructed order has 0<3, Dedekind's chain of Y does not")

# J05 numbers: y=2x is not transitive (not tested by K08); the pair order is the constructed one (assumed by K10)
nt = (2 == 2 * 1) and (4 == 2 * 2) and (4 != 2 * 1)
n = 20
Y = [0] * n
for x in range(n):
    for y in ((x // 2) * 2 + 2, (x // 2) * 2 + 3):
        if y < n: Y[x] |= 1 << y
P = preds(Y)
J = [0] * n
for x in range(n):
    for z in range(n):
        if P[z] == P[x]: J[x] |= Y[z]
same = all(reach(J, x) == sum(1 << y for y in range(n) if y // 2 > x // 2) for x in range(n))
out(nt and same and W(Y) and [x for x in range(n) if not P[x]] == [0, 1],
    "y=2x not transitive (1,2,4); pairs cut at 20: chain order equals 'in a later pair', E={0,1}, W holds")

# J06 section 5, atoms with equality, 3 fixed atoms (one more than K12)
k = 3; pts = range(k + 4)
typ = lambda a, b: (a if a < k else -1, b if b < k else -1, a == b)
ts = sorted({typ(a, b) for a in pts for b in pts})
idx = [[ts.index(typ(a, b)) for b in pts] for a in pts]
masks = [[sum(1 << b for b in pts if idx[a][b] == t) for t in range(len(ts))] for a in pts]
good = 0
allowed = [i for i, t in enumerate(ts) if not (t[2])]          # irreflexive: no diagonal type
for code in range(1 << len(allowed)):
    chosen = [allowed[j] for j in range(len(allowed)) if code >> j & 1]
    Y = [0] * (k + 4)
    for a in pts:
        for t in chosen: Y[a] |= masks[a][t]
    good += total(Y) and tra(Y)
out(good == 0, f"3 fixed atoms: no D1 among {1 << len(allowed)} symmetric irreflexive relations")
print(f"time {time.time() - T0:.0f}s")
