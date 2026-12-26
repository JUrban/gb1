"""Referee's own checks; nothing imported from proof/. A relation is a set of pairs, or a list of successor sets."""
import itertools, random
n = 0
def J(ok, t):
    global n; n += 1; print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {t}", flush=True)
def rels(m):
    for b in range(1 << m*m): yield [{j for j in range(m) if b >> (i*m+j) & 1} for i in range(m)]
def preds(Y): return [frozenset(x for x in range(len(Y)) if u in Y[x]) for u in range(len(Y))]
def W(Y):
    P = preds(Y); return all(len({P[x] for x in p}) <= 1 for p in P)
def Umk(Y): return all(len(p) <= 1 for p in preds(Y))
irr = lambda Y: all(x not in s for x, s in enumerate(Y))
tra = lambda Y: all(Y[y] <= s for s in Y for y in s)
tot = lambda Y: all(Y)
non = lambda Y: not all(preds(Y))
def Jrel(Y):
    P = preds(Y); r = range(len(Y))
    return [set().union(*[Y[w] for w in r if P[w] == P[x]]) for x in r]
def reach(R, start):
    S = set(start); todo = list(S)
    while todo:
        for v in R[todo.pop()]:
            if v not in S: S.add(v); todo.append(v)
    return S
def build(Y):
    P = preds(Y); j = Jrel(Y); K = [reach(j, j[x]) for x in range(len(Y))]
    N = reach(j, [x for x in range(len(Y)) if not P[x]])
    return P, j, K, N, [K[x] if x in N else set(N) for x in range(len(Y))]
def lemmas(Y):
    P, j, K, N, L = build(Y); r = range(len(Y))
    a = all(P[x] == P[y] for u in r for x in r if u in j[x] for y in r if u in j[y])           # step 2
    b = all(any(v in j[w] and (P[w] == P[x] or w in K[x]) for w in r) for x in r for v in K[x]) # step 3
    c = all(x in K[x] for u in r if u in K[u] for x in r if u in j[x])                          # step 5
    lay = [{x for x in r if not P[x]}]
    while lay[-1] and len(lay) < 12: lay.append(set().union(*[j[x] for x in lay[-1]]))
    d = all(not (p & q) for p, q in itertools.combinations(lay, 2))                             # layers, section 5
    e = irr(L) and tra(L) and all(Y[x] <= L[x] for x in N) and all(x not in K[x] for x in N)
    return a, b, c, d, e
small = [Y for m in (1, 2, 3, 4) for Y in rels(m)]
J(not any(tot(Y) and ((irr(Y) and tra(Y)) or (non(Y) and W(Y))) for Y in small), f"no model of D1, D2W (so none of D2) among all {len(small)} relations on 1-4 things")
J(all(W(Y) for Y in small if Umk(Y)) and any(W(Y) and not Umk(Y) for Y in small), "one x for each u gives W on 1-4 things; the converse fails")
ws = [Y for Y in small if W(Y)]
J(all(all(lemmas(Y)) for Y in ws), f"steps 2, 3, 5, the order of 6 and the disjoint layers of section 5: all {len(ws)} relations with W on 1-4 things")
random.seed(5); big = 0; ok = True
while big < 3000:                       # larger ones: classes in lines and rings, blown up, pred sets subsets of a class
    m = random.randint(5, 9); cl = [random.randrange(5) for _ in range(m)]; g = list(range(5)); random.shuffle(g)
    Y = [set() for _ in range(m)]
    for c in range(5):
        src = [x for x in range(m) if cl[x] == c]; s = [x for x in src if random.random() < .8]
        if random.random() < .8:
            for x in s: Y[x] |= {u for u in range(m) if cl[u] == g[c]}
    if any(Y) and W(Y): big += 1; ok &= all(lemmas(Y))
J(ok, f"the same on {big} random relations with W on 5-9 things")
bad = [i for i in range(5) if any(not lemmas(Y)[i] for Y in small[:530] if not W(Y))]
J(0 in bad and 4 in bad, "control: without W step 2 and the order fail for some relation on at most 3 things")
# infinite one-one maps f(n) = n + d[n mod m], exact by going back (f(n) >= n, so chains back are finite)
cnt = 0; ok = True; loops = 0
for m in (1, 2, 3, 4):
    for d in itertools.product(range(5), repeat=m):
        if not any(d) or len({(r+d[r]) % m for r in range(m)}) < m: continue
        f = lambda x: x + d[x % m]; M = 36; inv = {f(x): x for x in range(M)}
        def back(y):
            out = []
            while y in inv and inv[y] not in out: y = inv[y]; out.append(y)
            return out
        B = [back(y) for y in range(M)]; N = {y for y in range(M) if (B[y][-1] if B[y] else y) not in inv}
        L = [{y for y in range(M) if (x in B[y] if x in N else y in N)} for x in range(M)]
        cnt += 1; loops += len(N) < M
        ok &= irr(L) and tra(L) and bool(N) and all(f(x) in L[x] for x in N if f(x) < M) and all(L[x] for x in range(M) if x not in N)
J(ok and loops > 0, f"{cnt} one-one maps n -> n+d(n mod m) on the numbers, window 36: the order is irreflexive, transitive, extends f on N; {loops} have things outside N")
# transitivity of 2x, which K08 names and does not test
J(4 in {2*2} and 2 in {2*1} and 4 != 2*1 and 0 == 2*0, "y=2x is not transitive (1,2,4) and not irreflexive (0)")
# invariant relations, from generators of the group: unions of orbits
def orbits(pts, gens):
    seen = {}; out = []
    for p in itertools.product(pts, repeat=2):
        if p in seen: continue
        o = {p}; todo = [p]
        while todo:
            a, b = todo.pop()
            for g in gens:
                q = (g.get(a, a), g.get(b, b))
                if q not in o: o.add(q); todo.append(q)
        for q in o: seen[q] = 1
        out.append(o)
    return out
def unions(pts, orb):
    for b in range(1 << len(orb)):
        Y = [set() for _ in pts]
        for i, o in enumerate(orb):
            if b >> i & 1:
                for x, y in o: Y[x].add(y)
        yield Y
ok = True; c = t = 0
for k in (0, 1, 2):
    pts = range(k+3); gens = [{i: i+1, i+1: i} for i in range(k, k+2)]
    for Y in unions(pts, orbits(pts, gens)):
        t += 1
        if irr(Y) and tra(Y): c += 1; ok &= all(max(Y[x], default=-1) < k for x in range(k, k+3)) and not tot(Y)
J(ok and c > 3, f"first model: in all {c} symmetric orders ({t} relations, up to 2 fixed atoms) successors of free atoms are fixed ones, and some atom has none")
pts = range(6); orb = orbits(pts, [{2: 3, 3: 2}, {4: 5, 5: 4}]); c = 0; ok = True
for Y in unions(pts, orb):
    if tot(Y) and Umk(Y):
        c += 1; ok &= all(Y[a] <= {a // 2 * 2, a // 2 * 2 + 1} for a in pts)
J(ok and c > 0, f"third model, Y not even assumed single-valued: all {c} total Y with one x for each u ({2**len(orb)} symmetric relations, one pair fixed) keep every pair to itself")
print(f"{n} checks")
