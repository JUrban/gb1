"""Referee's own checks (none of the first reader's code is used).  Relations are lists of successor bit masks."""
import itertools, random
n = [0]
def J(ok, text):
    n[0] += 1; print(f"J{n[0]:02d} {'PASS' if ok else 'FAIL'} {text}", flush=True)
def bits(b): return [i for i in range(b.bit_length()) if b >> i & 1]
def preds(Y): return [sum(1 << x for x in range(len(Y)) if Y[x] >> u & 1) for u in range(len(Y))]
def isW(Y):
    P = preds(Y)
    return all(not P[x] & ~P[y] for p in P for x in bits(p) for y in bits(p))
def isTr(Y): return all(not Y[y] & ~Y[x] for x in range(len(Y)) for y in bits(Y[x]))
def isIr(Y): return not any(Y[x] >> x & 1 for x in range(len(Y)))
def tot(Y): return all(Y)
def non(Y): return not all(preds(Y))
def inj(Y): return all(b & (b - 1) == 0 for b in preds(Y))
def rels(m):
    for t in itertools.product(range(1 << m), repeat=m): yield list(t)
def build(Y):
    """the objects of section 2: classes of equal predecessors, J, K, E, N, <"""
    m = len(Y); P = preds(Y)
    Q = [sum(1 << b for b in range(m) if P[b] == P[a]) for a in range(m)]
    Jr = []
    for a in range(m):
        s = 0
        for w in bits(Q[a]): s |= Y[w]
        Jr.append(s)
    def closure(s):
        new = s
        while new:
            t = 0
            for p in bits(new): t |= Jr[p]
            new = t & ~s; s |= new
        return s
    K = [closure(Jr[a]) for a in range(m)]
    E = sum(1 << a for a in range(m) if not P[a]); N = closure(E)
    L = [K[a] if N >> a & 1 else N for a in range(m)]
    return P, Q, Jr, K, E, N, L
def steps(Y):
    """every claim of steps 1-6 of section 2 (without the two that need totality / a first thing)"""
    m = len(Y); P, Q, Jr, K, E, N, L = build(Y); r = range(m); PJ, PK = preds(Jr), preds(K)
    return (all(Q[x] >> y & 1 for p in P for x in bits(p) for y in bits(p))               # 1
        and all(not Y[x] & ~Jr[x] for x in r)                                               # 2: Y -> J
        and all(Jr[a] == Jr[b] and PJ[a] == PJ[b] for a in r for b in bits(Q[a]))         # 2: invariance
        and all(Q[x] >> y & 1 for p in PJ for x in bits(p) for y in bits(p))              # 2: J(x,u)&J(y,u) -> x==y
        and isTr(K) and all(PJ[v] & (Q[x] | K[x]) for x in r for v in bits(K[x]))          # 3
        and all(PK[a] == PK[b] for a in r for b in bits(Q[a]))                             # used in 5: K invariant on the right
        and not any(PK[e] for e in bits(E)) and not any(K[x] >> x & 1 for x in bits(N))   # 5
        and all(not K[x] & ~N for x in bits(N)) and isIr(L) and isTr(L)                    # 6
        and all(not Y[x] & ~L[x] for x in bits(N)))
# 1-3 the statement on all relations of 1-4 things
cW = okS = bad1 = finD1 = finW = conv = 0
for m in (1, 2, 3, 4):
    for Y in rels(m):
        w = isW(Y)
        if inj(Y) and not w: bad1 += 1
        if w and not inj(Y): conv += 1
        if tot(Y) and isIr(Y) and isTr(Y): finD1 += 1
        if w:
            cW += 1; okS += steps(Y); finW += tot(Y) and non(Y)
J(bad1 == 0 and conv > 0, f"section 1: 'one x for each u' gives W on all relations of 1-4 things; the converse fails ({conv} times)")
J(okS == cW > 0, f"section 2: every claim of steps 1-6 holds on all {cW} relations with W on 1-4 things")
J(finD1 == 0 and finW == 0, "section 3: neither D1 nor D2W has a model with 1-4 things")
# 4 random beginnings of infinite W-structures: a new thing takes as predecessors a non-empty part of one class
rnd = random.Random(7); good = JneY = outside = 0; T = 400
for _ in range(T):
    e = rnd.randint(1, 3); P = [frozenset()] * e; cyc = rnd.randint(0, 4)
    for i in range(cyc): P.append(frozenset([e + (i - 1) % cyc]))
    while len(P) < 26:
        cl = {}
        for i, p in enumerate(P): cl.setdefault(p, []).append(i)
        c = rnd.choice(list(cl.values())); P.append(frozenset(rnd.sample(c, rnd.randint(1, len(c)))))
    Y = [sum(1 << u for u in range(26) if x in P[u]) for x in range(26)]
    b = build(Y); good += isW(Y) and steps(Y); JneY += b[2] != Y; outside += b[5] != (1 << 26) - 1
J(good == T and JneY and outside, f"section 2: the same claims on {T} random W-relations of 26 things ({JneY} with J different from Y, {outside} with things outside N)")
# 5 the remark after step 6
M = 40; Y = [(1 << x + 2) if x + 2 < M else 0 for x in range(M)]; L = build(Y)[6]
J(inj(Y) and L[0] >> 3 & 1 and L[0] >> 5 & 1 and not L[0] >> 1 & 1,
  "remark after 2.6 is not general: for the one-one y=x+2 (0 and 1 without predecessor) the construction gives 0<3, though 3 is not in the chain of 0")
# 6 transitivity of < from 'N is closed under K' alone
hit = 0
for K in rels(3):
    N = 7; hit += not isTr(K)
J(hit > 0, f"step 6: with N everything (so closed under K) < is K, and {hit} of 512 K are not transitive: step 3 (K transitive) is needed besides the reason named")
# 7 atoms with = only, all invariant relations, by orbit types; fixed atoms 0..3
def sym(k, out=3):
    F = range(k); pts = range(k + out)
    ty = [("f", a, b) for a in F for b in F if a != b] + [("fo", a) for a in F] + [("of", a) for a in F] + [("ne",)]
    def t(a, b):
        if a < k and b < k: return ("f", a, b)
        if a < k: return ("fo", a)
        if b < k: return ("of", b)
        return ("ne",)
    masks = {q: [sum(1 << b for b in pts if a != b and t(a, b) == q) for a in pts] for q in ty}
    for s in range(1 << len(ty)):
        Y = [0] * (k + out)
        for i in bits(s): Y = [p | q for p, q in zip(Y, masks[ty[i]])]
        yield Y
c = [0, 0, 0, 0]; h = [0, 0, 0, 0]
for k in range(4):
    for Y in sym(k): c[k] += 1; h[k] += tot(Y) and isTr(Y)
J(sum(h) == 0, f"5, first model: none of the {c} irreflexive invariant relations with 0-3 fixed atoms is transitive and total (0 fixed atoms: the case the text passes over)")
# 8 dense order, one fixed atom; totality and first thing read off the orbit types
q = 4; pts = list(range(2 * q + 1)); pl = lambda a: (a > q) - (a < q); typ = lambda a, b: (pl(a), pl(b), (a > b) - (a < b))
ts = sorted({typ(a, b) for a in pts for b in pts})
mk = [[sum(1 << b for b in pts if typ(a, b) == t) for a in pts] for t in ts]; d1 = d2w = al = 0
for s in range(1 << len(ts)):
    Y = [0] * len(pts); on = [ts[i] for i in bits(s)]; al += 1
    for i in bits(s): Y = [p | r for p, r in zip(Y, mk[i])]
    to = {t[0] for t in on} == {-1, 0, 1}; no = {t[1] for t in on} != {-1, 0, 1}
    d1 += to and isIr(Y) and isTr(Y); d2w += to and no and isW(Y)
J(d1 > 0 and d2w == 0, f"5, second model: of {al} invariant relations with one fixed atom {d1} satisfy D1, none D2W")
# 9 atoms in pairs, 4 pairs, the first one or two fixed: one-one maps commuting with the exchanges
sw = lambda p, a: a ^ 1 if a // 2 == p else a
ok = tt = 0
for fixed in (1, 2):
    for f in itertools.permutations(range(8)):
        if all(f[sw(p, a)] == sw(p, f[a]) for p in range(fixed, 4) for a in range(8)):
            tt += 1; ok += all(f[a] // 2 == a // 2 for a in range(2 * fixed, 8)) and all(f[a] < 2 * fixed for a in range(2 * fixed))
J(tt > 0 and ok == tt, f"5, third model: all {tt} one-one maps of 4 pairs that commute with the exchanges of the unfixed pairs (1 or 2 fixed) map the fixed part and every other pair onto itself")
# 10 section 6 in plain arithmetic
R = range(14); lt = lambda x, y: x < y; s1 = lambda x, y: y == x + 1; db = lambda x, y: y == 2 * x; pr = lambda x, y: y // 2 == x // 2 + 1
Wv = lambda r: [(x, y, u, v) for x in R for y in R for u in R if r(x, u) and r(y, u) for v in R if r(v, x) and not r(v, y)]
Tv = lambda r: [(x, y, z) for x in R for y in R if r(x, y) for z in R if r(y, z) and not r(x, z)]
Uv = lambda r: [(x, y, u) for u in R for x in R for y in R if x != y and r(x, u) and r(y, u)]
J((1, 0, 2, 0) in Wv(lt) and not Tv(lt) and (0, 1, 2) in Tv(s1) and (1, 2, 4) in Tv(db) and (0, 1, 2) in Uv(pr)
  and not (Wv(s1) or Wv(db) or Wv(pr) or Uv(s1) or Uv(db)), "section 6: the four counterexamples, and no violation of the positive clauses, on the numbers below 14")
