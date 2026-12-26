"""Referee's own checks (no code of the first reader used).  A relation is a tuple of predecessor bit masks:
P[u] has bit v iff Y(v,u).  All checks are finite; where a model is infinite only a window is tested."""
import itertools

n_ = [0]
def J(ok, text):
    n_[0] += 1
    print(f"J{n_[0]:02d} {'PASS' if ok else 'FAIL'} {text}", flush=True)

def bits(m):
    i = 0
    while m:
        if m & 1: yield i
        m >>= 1; i += 1

def partitions(n):
    if n == 0: yield []; return
    for p in partitions(n - 1):
        for i in range(len(p)): yield p[:i] + [p[i] | 1 << (n - 1)] + p[i + 1:]
        yield p + [1 << (n - 1)]

def isW(P):
    n = len(P)
    for u in range(n):
        xs = list(bits(P[u]))
        if any(P[x] != P[xs[0]] for x in xs): return False
    return True

def Wrels(n):
    """all relations with W: the predecessors of anything lie inside one class of equal predecessor sets"""
    seen = set()
    for p in partitions(n):
        subs = {0}
        for b in p:
            s = b
            while s: subs.add(s); s = (s - 1) & b
        for ch in itertools.product(sorted(subs), repeat=len(p)):
            P = [0] * n
            for b, s in zip(p, ch):
                for u in bits(b): P[u] = s
            P = tuple(P)
            if P not in seen and isW(P):
                seen.add(P); yield P

# W generator against brute force
ok = True
for n in (1, 2, 3, 4):
    brute = set()
    for P in itertools.product(range(1 << n), repeat=n):
        W = all(not (P[u] >> x & 1 and P[u] >> y & 1 and P[x] >> v & 1) or P[y] >> v & 1
                for x in range(n) for y in range(n) for u in range(n) for v in range(n))
        if W: brute.add(P)
    ok &= brute == set(Wrels(n))
J(ok, "generator of the relations with W agrees with brute force over all relations on 1-4 things")

def build(P):
    n = len(P); full = (1 << n) - 1
    eq = [sum(1 << y for y in range(n) if P[y] == P[x]) for x in range(n)]
    succY = [sum(1 << u for u in range(n) if P[u] >> x & 1) for x in range(n)]
    Js = [0] * n
    for x in range(n):
        for w in bits(eq[x]): Js[x] |= succY[w]
    K = Js[:]
    while True:
        new = K[:]
        for x in range(n):
            for v in bits(K[x]): new[x] |= Js[v]
        if new == K: break
        K = new
    E = sum(1 << x for x in range(n) if not P[x])
    N = E
    for e in bits(E): N |= K[e]
    L = [K[x] if N >> x & 1 else N for x in range(n)]
    return eq, succY, Js, K, E, N, L

tot_w = fin = 0
bad = {k: 0 for k in ("irr", "tra", "ext", "inv", "three", "disj")}
for n in range(1, 7):
    for P in Wrels(n):
        tot_w += 1
        eq, succY, Js, K, E, N, L = build(P)
        fin += all(succY) and E != 0
        for x in range(n):
            if L[x] >> x & 1: bad["irr"] += 1
            for y in bits(L[x]):
                if L[y] & ~L[x]: bad["tra"] += 1
            if N >> x & 1 and succY[x] & ~L[x]: bad["ext"] += 1
            for x2 in bits(eq[x]):
                if K[x2] != K[x]: bad["inv"] += 1
            for v in bits(K[x]):
                if eq[v] & ~K[x]: bad["inv"] += 1
                if not any(Js[w] >> v & 1 and (eq[x] >> w & 1 or K[x] >> w & 1) for w in range(n)): bad["three"] += 1
        layers = []; cur = E
        for _ in range(n + 2):
            layers.append(cur); nxt = 0
            for x in bits(cur): nxt |= Js[x]
            cur = nxt
        if any(a & b for a, b in itertools.combinations(layers, 2)): bad["disj"] += 1
J(fin == 0, f"none of the {tot_w} relations with W on 1-6 things is total with a thing without predecessor (D2W has no model)")
J(not (bad["irr"] or bad["tra"] or bad["ext"]), f"2.6 on the same relations: x<y irreflexive, transitive, contains Y on N; failures {bad['irr']},{bad['tra']},{bad['ext']}")
J(not (bad["inv"] or bad["three"]), "2.3 and the unstated lemma used in 2.5: K unchanged under equal-predecessor replacement in both places; 2.3 last sentence holds")
J(bad["disj"] == 0, "5(D1, not D2W): the layers L_n are pairwise disjoint on all relations with W on 1-6 things")

# the reason given for disjointness is only 'on N never K(x,x)': an abstract J with that property and overlapping layers
Jab = {0: {1, 2}, 1: {2}, 2: set()}      # e=0 -> a=1 -> b=2 and e -> b
def reach(x):
    s = set(); st = list(Jab[x])
    while st:
        y = st.pop()
        if y not in s: s.add(y); st += Jab[y]
    return s
L1 = Jab[0]; L2 = set().union(*[Jab[x] for x in L1])
J(all(x not in reach(x) for x in Jab) and bool(L1 & L2), "that reason alone does not give it: K irreflexive everywhere and L1 meets L2 (needs also J(x,u)&J(y,u)->x equiv y)")

# D1 and D2 on finite domains
def rels(n): return itertools.product(range(1 << n), repeat=n)
d1 = d2 = 0
for n in (1, 2, 3, 4):
    for P in rels(n):
        nonv = 0 in P
        tot = all(any(P[u] >> x & 1 for u in range(n)) for x in range(n))
        if not tot: continue
        irr = not any(P[x] >> x & 1 for x in range(n))
        tra = all(not (P[v] & ~P[u]) for u in range(n) for v in bits(P[u]))
        inj = all(bin(p).count("1") <= 1 for p in P)
        fun = all(sum(P[u] >> x & 1 for u in range(n)) <= 1 for x in range(n))
        d1 += irr and tra; d2 += inj and fun and nonv
J(d1 == 0 and d2 == 0, "D1 and D2 (Umkeind = one-valued both ways, p. 123 r16) have no model on 1-4 things")

# section 5, first model: relations on atoms invariant under all permutations fixing F, |F| = 0..3
def orbitrels(pts, typ):
    keys = [[typ(a, b) for b in pts] for a in pts]
    ts = sorted({k for r in keys for k in r})
    idx = [[ts.index(k) for k in r] for r in keys]
    return len(ts), idx
def d1_models(k, extra=3):
    pts = range(k + extra)
    m, idx = orbitrels(pts, lambda a, b: (a if a < k else -1, b if b < k else -1, a == b))
    # search over orbit bits, only irreflexive ones
    dia = {idx[a][a] for a in pts}
    free = [t for t in range(m) if t not in dia]
    cnt = 0
    for mask in range(1 << len(free)):
        on = {t for i, t in enumerate(free) if mask >> i & 1}
        Y = [sum(1 << b for b in pts if idx[a][b] in on) for a in pts]
        if all(Y) and all(not (Y[b] & ~Y[a]) for a in pts for b in bits(Y[a])): cnt += 1
    return cnt, len(free)
res = [d1_models(k) for k in (0, 1, 2)]
J(all(c == 0 for c, _ in res), f"first model: no invariant irreflexive transitive total relation with 0,1,2 fixed atoms (free orbit bits {[f for _, f in res]})")

# third model: pairs P0.. ; an invariant one-one function with support in whole pairs has every thing as value (window)
def third():
    pts = list(range(8))                       # pairs {0,1},{2,3},{4,5},{6,7}; F = pair 0
    swaps = [{2 * i: 2 * i + 1, 2 * i + 1: 2 * i} for i in (1, 2, 3)]
    good = cnt = 0
    for f in itertools.permutations(pts):
        if all(f[s.get(x, x)] == s.get(f[x], f[x]) for s in swaps for x in pts):
            cnt += 1; good += all(f[x] // 2 == x // 2 for x in range(2, 8))
    Y = [[b // 2 == a // 2 + 1 for b in pts] for a in pts]
    W = all(not (Y[x][u] and Y[y][u] and Y[v][x]) or Y[v][y] for x in pts for y in pts for u in pts for v in pts)
    return cnt, good, W
c, g, W = third()
J(c > 0 and g == c and W, f"third model, window of 4 pairs: {c} invariant one-one self-maps, all keep each unfixed pair; the joined-pairs relation has W")

# the hand-typed orders of K10, K11 against the construction of section 2 on a window
def construct(n, Y):
    P = [sum(1 << v for v in range(n) if Y(v, u)) for u in range(n)]
    return build(P)[6]
def same(Y, L, n=40, w=16):
    C = construct(n, Y)
    return all(bool(C[s] >> t & 1) == L(s, t) for s in range(w) for t in range(w))
pairsY = lambda s, t: t // 2 == s // 2 + 1
pairsL = lambda s, t: (s + 1 < t) if s % 2 == 0 else (s < t)
mixY = lambda s, t: (t == s + 2) if s % 2 == 0 else (s == t)
mixL = lambda s, t: (s < t and t % 2 == 0) if s % 2 == 0 else (t % 2 == 0)
J(same(pairsY, pairsL) and same(mixY, mixL), "K10, K11: the hand-typed orders equal the constructed order on a window of 16 (the programs do not test this)")
