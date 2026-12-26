"""Referee's own checks; uses none of the first reader's code."""
import itertools, random
random.seed(7); n = [0]
def J(ok, t): n[0] += 1; print(f"J{n[0]:02d} {'PASS' if ok else 'FAIL'} {t}", flush=True)
def W(S, D): return all((v, y) in S for (x, u) in S for (y, u2) in S if u2 == u for v in D if (v, x) in S)
def tot(S, D): return all(any((x, y) in S for y in D) for x in D)
def non(S, D): return any(all((x, y) not in S for x in D) for y in D)
def irr(S): return all(a != b for a, b in S)
def tra(S): return all((a, d) in S for a, b in S for c, d in S if b == c)
def umk(S): return all((x == y) == (u == v) for x, u in S for y, v in S)
def rels(m):
    c = [(a, b) for a in range(m) for b in range(m)]
    for k in range(1 << len(c)): yield {c[i] for i in range(len(c)) if k >> i & 1}
def build(S, D):
    """the construction of section 2"""
    P = {u: frozenset(x for x in D if (x, u) in S) for u in D}
    eq = lambda a, b: P[a] == P[b]
    R = {(x, u) for x in D for w, u in S if eq(w, x)}
    K = {}
    for x in D:
        c = {u for u in D if (x, u) in R}
        while True:
            e = c | {v for u, v in R if u in c}
            if e == c: break
            c = e
        K[x] = c
    E = {u for u in D if not P[u]}; N = set(E)
    for x in E: N |= K[x]
    L = {(x, y) for x in D for y in D if (x in N and y in K[x]) or (x not in N and y in N)}
    return eq, R, K, E, N, L

# the statement on finite domains
bad = cnt = 0
for m in (1, 2, 3, 4):
    D = range(m)
    for S in rels(m):
        if not tot(S, D): continue
        cnt += 1; nn = non(S, D)
        bad += (irr(S) and tra(S)) or (nn and W(S, D)) or (nn and umk(S))
J(bad == 0, f"D1, D2, D2W have no model among all {cnt} total relations on 1-4 things")

# the statements of section 2
fail = seen = 0
for m in (1, 2, 3, 4):
    D = range(m)
    for S in rels(m):
        if not W(S, D): continue
        seen += 1; eq, R, K, E, N, L = build(S, D)
        for x in D:
            for u in D:
                if (x, u) in R:
                    fail += any(eq(x, y) and eq(u, v) and (y, v) not in R for y in D for v in D)
                    fail += any((y, u) in R and not eq(x, y) for y in D)
                    fail += u in K[u] and x not in K[x]
                if u in K[x]:
                    fail += not K[u] <= K[x]
                    fail += not any((w, u) in R and (eq(w, x) or w in K[x]) for w in D)
                    fail += u in E
        fail += any(x in K[x] for x in N) + (not irr(L)) + (not tra(L)) + any(x in N and (x, y) not in L for x, y in S)
J(fail == 0, f"section 2, statements 2-6 hold in all {seen} relations with W on 1-4 things: failures {fail}")

f = 0
for S in rels(3):
    if not W(S, range(3)):
        eq, R, K, E, N, L = build(S, range(3)); f += any(x in K[x] for x in N)
J(f > 0, f"control: without W statement 5 fails in {f} relations on 3 things")

# windows of infinite models: every member of a block is joined to all members of its child blocks
ok = True; tried = 0
for _ in range(60):
    Y = set(); c = 0; lev = []
    for r in range(random.randint(1, 2)):
        b = list(range(c, c + random.randint(1, 3))); c += len(b); lev.append((b, 0))
    i = 0
    while i < len(lev) and c <= 45:
        b, d = lev[i]; i += 1
        if d == 4: continue
        for _k in range(random.randint(1, 2)):
            q = list(range(c, c + random.randint(1, 2))); c += len(q); lev.append((q, d + 1)); Y |= {(a, z) for a in b for z in q}
    k = random.randint(1, 3); cyc = list(range(c, c + k)); c += k
    Y |= {(cyc[j], cyc[(j + 1) % k]) for j in range(k)}
    D = range(c); inner = {a for a, _z in Y}
    eq, R, K, E, N, L = build(Y, D); tried += 1
    ok &= W(Y, D) and non(Y, D) and irr(L) and tra(L) and inner <= {a for a, _z in L} and not N & set(cyc)
    ls = [E]
    for _k in range(5): ls.append({u for w, u in R if w in ls[-1]})
    ok &= not any(a & b for a, b in itertools.combinations(ls, 2))
J(ok, f"{tried} random forests of blocks with a cycle apart (windows of D2W models): order irreflexive, transitive, successor for every inner thing; levels disjoint")

# section 3
bad = c = 0
for m in (1, 2, 3, 4):
    for S in rels(m):
        if irr(S) and tra(S):
            c += 1
            for k in range(1, m + 1):
                for T in itertools.combinations(range(m), k): bad += all(any((x, y) in S for y in T) for x in T)
J(bad == 0, f"section 3: every non-empty part of each of {c} strict orders on 1-4 things has a last thing")

# section 5
def orbits(D, G):
    left = {(a, b) for a in D for b in D}; o = []
    while left:
        p = next(iter(left)); q = {(g[p[0]], g[p[1]]) for g in G}; o.append(q); left -= q
    return o
def unions(o):
    for r in range(1 << len(o)): yield set().union(*[o[i] for i in range(len(o)) if r >> i & 1])
bad = c = 0
for k in (0, 1, 2):
    D = range(k + 3); G = [tuple(range(k)) + p for p in itertools.permutations(range(k, k + 3))]
    for S in unions(orbits(D, G)):
        c += 1
        if irr(S) and tra(S): bad += any((a, b) in S for a in D[k:] for b in D[k:]) or tot(S, D)
J(bad == 0, f"first model: in all {c} relations fixed by the permutations outside 0-2 atoms, irreflexive and transitive forbid arrows between outside atoms, and totality fails")

D = range(6); G = [(0, 1) + a + b for a in ((2, 3), (3, 2)) for b in ((4, 5), (5, 4))]; c = bad = weak = 0
for S in unions(orbits(D, G)):
    if tot(S, D) and all(x == y for x, u in S for y, v in S if u == v):
        weak += 1; bad += non(S, D)
        if umk(S):
            c += 1; g = dict(S); bad += any({g[i], g[i + 1]} != {i, i + 1} for i in (0, 2, 4))
J(bad == 0 and c > 0, f"third model, 3 pairs, one fixed: {c} symmetric one-one maps, each keeps every pair; the {weak} total relations with only 'one x for each u' leave nothing without predecessor")

D = range(12); Y = {(a, b) for a in D for b in D if b // 2 == a // 2 + 1}
J(W(Y, D) and non(Y, D) and all(any((x, y) in Y for y in D) for x in range(10)) and not umk(Y),
  "P_n joined to P_(n+1), window: W, a first pair, successors for every inner thing, not one-one")

def most(k):
    best = 0
    def go(i, used, c):
        nonlocal best; best = max(best, c)
        for j in range(i, 1 << k):
            if not j & used: go(j + 1, used | j, c + 1)
    go(1, 0, 0); return best
J(all(most(2 * f + 1) == 2 * f + 1 for f in (0, 1, 2)), "second model: at most 2|F|+1 disjoint non-empty unions of the 2|F|+1 cells, |F| = 0-2")

# section 6, a clause the first reader's K08 names but does not test
D = range(60); Y = {(a, 2 * a) for a in range(30)}
J(umk(Y) and not any((x, 1) in Y for x in D) and not tra(Y), "y=2x, window: one-one, 1 is no value, not transitive (1,2,4)")

# section 4
ok = True
for _ in range(200):
    seq = [random.sample(range(500), k) for k in range(1, 15)]
    ok &= all(len({a for s in seq[:k] for a in s}) >= k for k in range(1, 15))
J(ok, "section 4: the first k chosen sequences give at least k different things (200 random choices)")
