"""The referee's own checks; uses nothing of proof/checks.
A relation Y on 0..n-1 is a list P of bit masks: P[u] = the set of the predecessors of u."""
import itertools
cnt = [0]
def J(ok, text):
    cnt[0] += 1; print(f"J{cnt[0]:02d} {'PASS' if ok else 'FAIL'} {text}", flush=True)
def bits(m):
    i = 0
    while m:
        if m & 1: yield i
        m >>= 1; i += 1
def W(P): return all(P[x] & ~P[y] == 0 for p in P for x in bits(p) for y in bits(p))
def umk(P): return all(p & (p - 1) == 0 for p in P)            # one x for each u
def tot(P):
    a = 0
    for p in P: a |= p
    return a == (1 << len(P)) - 1
def non(P): return 0 in P
def irr(P): return not any(p >> u & 1 for u, p in enumerate(P))
def tra(P): return all(P[y] & ~p == 0 for p in P for y in bits(p))
def allrel(n): return itertools.product(range(1 << n), repeat=n)
def allW(n):
    """every relation with W on n things, column by column"""
    def ok(P):
        k = len(P)
        for p in P:
            m = [P[x] for x in bits(p) if x < k]
            if any(a != m[0] for a in m): return False
        return True
    def go(P):
        if len(P) == n: yield P; return
        for p in range(1 << n):
            Q = P + [p]
            if ok(Q): yield from go(Q)
    return go([])
def closure(start, S, n):
    """the least set containing start, closed under the successor masks S"""
    r = start; todo = list(bits(start))
    while todo:
        new = S[todo.pop()] & ~r
        r |= new; todo += list(bits(new))
    return r
def build(P):
    n = len(P); cls = [sum(1 << y for y in range(n) if P[y] == P[x]) for x in range(n)]
    SY = [sum(1 << u for u in range(n) if P[u] >> x & 1) for x in range(n)]
    SJ = []
    for x in range(n):
        s = 0
        for w in bits(cls[x]): s |= SY[w]
        SJ.append(s)
    K = [closure(SJ[x], SJ, n) for x in range(n)]
    E = sum(1 << x for x in range(n) if P[x] == 0)
    N = closure(E, SJ, n)
    L = [K[x] if N >> x & 1 else N for x in range(n)]
    return cls, SY, SJ, K, E, N, L
def levels(E, SJ, k):
    out = [E]
    for _ in range(k):
        s = 0
        for x in bits(out[-1]): s |= SJ[x]
        out.append(s)
    return out
def disjoint(ls): return all(a & b == 0 for a, b in itertools.combinations(ls, 2))

# --- the statement on small domains
ok = all(W(P) for n in (1, 2, 3, 4) for P in allrel(n) if umk(P))
J(ok, "section 1: one x for each u gives W, all relations on 1-4 things")
seen = 0; bad = set(); fin = 0
for n in (1, 2, 3, 4, 5):
    for P in allW(n):
        seen += 1; R = range(n); cls, SY, SJ, K, E, N, L = build(P)
        fin += tot(P) and non(P)
        if any(P[x] != P[y] for p in P for x in bits(p) for y in bits(p)): bad.add("1")
        PJ = [sum(1 << x for x in R if SJ[x] >> u & 1) for u in R]
        if any(SY[x] & ~SJ[x] for x in R) or any(SJ[x] != SJ[y] or PJ[x] != PJ[y] for x in R for y in bits(cls[x])): bad.add("2 invariance")
        if any(p & ~cls[x] for p in PJ for x in bits(p)): bad.add("2 uniqueness")
        if any(K[y] & ~K[x] for x in R for y in bits(K[x])): bad.add("3 transitive")
        if any(not PJ[v] & (cls[x] | K[x]) for x in R for v in bits(K[x])): bad.add("3 last step")
        if any(N >> x & 1 and K[x] >> x & 1 for x in R): bad.add("5")
        if any(K[x] & E for x in R): bad.add("5 E in no chain")
        if any(L[x] >> x & 1 for x in R) or any(L[y] & ~L[x] for x in R for y in bits(L[x])): bad.add("6 order")
        if any(N >> x & 1 and SY[x] & ~L[x] for x in R) or any(SY[x] and E and not L[x] for x in R): bad.add("6 no last thing")
        if not disjoint(levels(E, SJ, n + 1)): bad.add("levels")
J(not bad - {"levels"}, f"section 2: the claims of steps 1, 2, 3, 5, 6 hold on all {seen} relations with W on 1-5 things; failing {sorted(bad - {'levels'})}")
J(fin == 0, "section 3: D2 without identity has no model with 1-5 things")
J("levels" not in bad, "section 5, second model, as mended: with W the levels L0, L1, ... are pairwise disjoint, same relations")
ok = True; m = 0
for n in (1, 2, 3, 4):
    for P in allrel(n):
        if irr(P) and tra(P):
            m += 1; ok &= not tot(P); SY = build(P)[1]
            ok &= all(any(SY[x] & S == 0 for x in bits(S)) for S in range(1, 1 << n))
J(ok, f"section 3: each non-empty subset under each of the {m} irreflexive transitive relations on 1-4 things has a last thing; none is total")
f = {k: any(all(c(P) for c in cl) for n in (1, 2, 3) for P in allrel(n)) for k, cl in {"W": (tot, non), "tot": (W, non), "non": (W, tot)}.items()}
J(all(f.values()), "control: with any one clause of D2W left out there is a finite model, so each clause is used")

# --- the inference in section 5 that does not follow from what it cites: n -> n+1, n -> n+2 on the numbers
M = 40; P = [sum(1 << x for x in (u - 1, u - 2) if x >= 0) for u in range(M)]
cls, SY, SJ, K, E, N, L = build(P); lv = levels(E, SJ, 3)
J(E == 1 and N == (1 << M) - 1 and irr(P) and all(SY[x] for x in range(M - 2)) and not any(K[x] >> x & 1 for x in range(M))
  and lv[1] == 0b110 and lv[2] == 0b11100 and not W(P),
  "n -> n+1, n+2: total, a first thing, never K(x,x) on N, yet L1 = {1,2} and L2 = {2,3,4} meet (W fails): irreflexivity alone does not give disjoint levels")

# --- the orders typed in by the first reader (K10, K11) are the constructed ones; arrows only go up, so a window is exact
P = [0, 0] + [3 << 2 * (u // 2 - 1) for u in range(2, M)]; L = build(P)[6]
a = W(P) and not umk(P) and all(L[s] >> t & 1 == (t > s + 1 if s % 2 == 0 else t > s) for s in range(M) for t in range(M))
P = [0 if u == 0 else 1 << (u - 2) if u % 2 == 0 else 1 << u for u in range(M)]; L = build(P)[6]
b = umk(P) and all(L[s] >> t & 1 == (t % 2 == 0 and (s < t or s % 2 == 1)) for s in range(M) for t in range(M))
J(a and b, "section 6: the orders for the pairs and for 'even x -> x+2, odd x fixed' are the constructed ones, numbers below 40")

# --- the models without choice: relations given by types; a statement with m variables is decided on m points of each kind
def table(kinds, typ, m, fixed):
    pts = [(k, i) for k in kinds for i in range(1 if k in fixed else m)]
    ts = sorted({typ(a, b) for a in pts for b in pts})
    return pts, ts, [[ts.index(typ(a, b)) for b in pts] for a in pts]
def survey(kinds, typ, fixed):
    pts, ts, T = table(kinds, typ, 4, fixed); n = len(pts); d1 = d2 = tot_ = 0
    out = {k: sum(1 << i for i, t in enumerate(ts) if t[0] == k) for k in kinds}
    into = {k: sum(1 << i for i, t in enumerate(ts) if t[1] == k) for k in kinds}
    for r in range(1 << len(ts)):
        tot_ += 1
        if not all(r & out[k] for k in kinds): continue           # total: decided on the types, exactly
        P = [sum(1 << x for x in range(n) if r >> T[x][u] & 1) for u in range(n)]
        d1 += irr(P) and tra(P)
        if any(not r & into[k] for k in kinds): d2 += W(P)        # some kind of thing is no value, exactly
    return tot_, d1, d2
eq = lambda a, b: (a[0], b[0], a == b)
r = [survey([f"f{i}" for i in range(k)] + ["g"], eq, {f"f{i}" for i in range(k)}) for k in (0, 1, 2)]
J(all(x[1] == 0 for x in r), f"first model: with 0, 1, 2 fixed atoms no symmetric relation satisfies D1 (relations, D1, D2W: {r})")
od = lambda a, b: (a[0], b[0], (a[1] > b[1]) - (a[1] < b[1]) if a[0] == b[0] else 0)
r = [survey(list(range(2 * k + 1)), od, {i for i in range(2 * k + 1) if i % 2}) for k in (0, 1)]
J(all(x[1] > 0 and x[2] == 0 for x in r), f"second model: with 0, 1 fixed atoms D1 is satisfied and D2W never (relations, D1, D2W: {r})")
# third model: P0 fixed, P1 and P2 may be exchanged; Y any symmetric relation with one x for each u (Eind not used)
pairs = [(0, 1), (2, 3), (4, 5)]; sw = [(0, 1, 3, 2, 4, 5), (0, 1, 2, 3, 5, 4)]
orb = []; left = set(itertools.product(range(6), repeat=2))
while left:
    o = {min(left)}
    while True:
        o2 = o | {(s[a], s[b]) for s in sw for a, b in o}
        if o2 == o: break
        o = o2
    orb.append(o); left -= o
om = [[sum(1 << a for a, b in o if b == u) for u in range(6)] for o in orb]
ok = True; m = t = 0
def go(i, P):
    global ok, m, t
    if not umk(P): return
    if i == len(om):
        m += 1; ok &= all(x // 2 == u // 2 for u in range(6) for x in bits(P[u]) if x > 1)
        if tot(P): t += 1; ok &= all(P[u] and all(x // 2 == u // 2 for x in bits(P[u])) for u in range(6))
        return
    go(i + 1, P); go(i + 1, [a | b for a, b in zip(P, om[i])])
go(0, [0] * 6)
J(ok and t > 0, f"third model: in all {m} symmetric relations with one x for each u an unfixed pair leads only into itself; in the {t} total ones every thing is a value, from its own pair")
