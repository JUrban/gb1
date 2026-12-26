"""Referee's own checks; uses none of the first reader's code.  A relation on 0..m-1 is a list of successor bit masks."""
import itertools, random
from fractions import Fraction as Fr
no = [0, 0]
def J(ok, text):
    no[0] += 1; no[1] += bool(ok); print(f"J{no[0]:02d} {'PASS' if ok else 'FAIL'} {text}", flush=True)

def rels(m):
    for t in itertools.product(range(1 << m), repeat=m): yield t
def pred(Y):
    m = len(Y); return [sum(1 << x for x in range(m) if Y[x] >> u & 1) for u in range(m)]
def bits(b): return [i for i in range(b.bit_length()) if b >> i & 1]
def total(Y): return all(Y)
def W(Y, P): return all(len({P[x] for x in bits(P[u])}) <= 1 for u in range(len(Y)))
def back(P): return all(p & (p - 1) == 0 for p in P)
def fun(Y): return all(s & (s - 1) == 0 for s in Y)
def trans(Y): return all(Y[y] & ~Y[x] == 0 for x in range(len(Y)) for y in bits(Y[x]))
def irr(Y): return not any(Y[x] >> x & 1 for x in range(len(Y)))
def image(S, R):
    o = 0
    for x in bits(S): o |= R[x]
    return o
def quot(Y, P):          # J(x,.): union of Y(w,.) for w with the same predecessors as x
    m = len(Y); return [image(sum(1 << w for w in range(m) if P[w] == P[x]), Y) for x in range(m)]
def closure(R):
    out = []
    for x in range(len(R)):
        S = R[x]
        while True:
            T = S | image(S, R)
            if T == S: break
            S = T
        out.append(S)
    return out
def levels(E, R, k):
    L = [E]
    for _ in range(k): L.append(image(L[-1], R))
    return L
def disjoint(L): return all(a & b == 0 for a, b in itertools.combinations(L, 2))

n = d1 = d2 = d2w = 0; umkW = True; cons = lev = inv = True; nW = 0; bad = None
for m in (1, 2, 3, 4):
    for Y in rels(m):
        n += 1; P = pred(Y); w = W(Y, P); tot = total(Y); first = any(p == 0 for p in P)
        d1 += tot and irr(Y) and trans(Y); d2w += tot and first and w; d2 += tot and first and back(P)
        if back(P) and not w: umkW = False
        if w or bad is None:
            R = quot(Y, P); K = closure(R); E = sum(1 << x for x in range(m) if not P[x]); N = E | image(E, K)
            no_loop = not any(K[x] >> x & 1 for x in bits(N)); L = levels(E, R, m + 1)
        if w:
            nW += 1; full = N
            O = [K[x] if N >> x & 1 else full for x in range(m)]
            cons &= irr(O) and trans(O) and no_loop and all(Y[x] & ~O[x] == 0 for x in bits(N))
            lev &= disjoint(L)
            inv &= all(not (S >> x & 1) or S >> y & 1 for S in L for x in range(m) for y in range(m) if P[x] == P[y])
        elif bad is None and no_loop and not disjoint(L): bad = Y
J(d1 == d2 == d2w == 0, f"none of the {n} relations on 1-4 things satisfies D1, D2 or D2W")
J(umkW, "on 1-4 things: at most one predecessor gives W")
J(cons, f"section 2, on all {nW} relations with W on 1-4 things: never K(x,x) on N, order irreflexive and transitive, extends Y on N")
J(lev and inv, "section 5: with W the levels L0, L1, ... are pairwise disjoint and closed under 'same predecessors' (same relations)")
J(bad is not None, f"section 5: without W, 'never K(x,x) on N' does not give disjoint levels: successor sets {[bits(s) for s in bad] if bad else None}")

# the same failure inside the ordered model: f=0; things <= 0 lead to everything > 0, things > 0 to everything greater
Yr = lambda x, y: y > max(x, 0)
pts = [Fr(i, 3) for i in range(-9, 10)]
ok = all(not Yr(x, x) for x in pts) and all(Yr(x, z) for x in pts for y in pts for z in pts if Yr(x, y) and Yr(y, z))
ok &= all(Yr(x, max(x, 0) + 1) for x in pts) and all((y <= 0) == (not Yr(Fr(0), y)) for y in pts)
for y in pts:                                   # member of L1: from 0; of L2, L3, ...: from a point of (0,y) again
    p = y / 2
    ok &= (y > 0) == Yr(Fr(0), y) and (y > 0) == (p > 0 and Yr(p, y))
wfail = Yr(Fr(1), Fr(3)) and Yr(Fr(2), Fr(3)) and Yr(Fr(1, 2), Fr(1)) is True and Yr(Fr(3, 2), Fr(2)) and not Yr(Fr(3, 2), Fr(1))
J(ok and wfail, "ordered model, one fixed point: a symmetric order, total, with first things, has L1 = L2 = all points above it (W fails); on 19 sample points")

# larger W-relations at random: classes with a partial map 'class of predecessors'
random.seed(5); c = 0; good = True
while c < 3000:
    m = random.randint(5, 9); cl = [random.randrange(4) for _ in range(m)]; g = [random.choice([None, 0, 1, 2, 3]) for _ in range(4)]
    Y = [0] * m
    for u in range(m):
        if g[cl[u]] is not None:
            for x in range(m):
                if cl[x] == g[cl[u]]: Y[x] |= 1 << u
    P = pred(Y)
    if not W(Y, P): continue
    c += 1; R = quot(Y, P); K = closure(R); E = sum(1 << x for x in range(m) if not P[x]); N = E | image(E, K)
    O = [K[x] if N >> x & 1 else N for x in range(m)]
    good &= irr(O) and trans(O) and disjoint(levels(E, R, m)) and not (total(Y) and E)
J(good, f"{c} random relations with W on 5-9 things: order, disjoint levels, no model of D2W")

# atoms with equality only: a relation fixed by all permutations outside F = {0..k-1} is given by its types
def types(k, pts):
    t = lambda a, b: (a if a < k else 'o', b if b < k else 'o', a == b)
    ks = sorted({t(a, b) for a in pts for b in pts}, key=str)
    for ch in itertools.product((0, 1), repeat=len(ks)):
        s = {q for q, v in zip(ks, ch) if v}; yield tuple(sum(1 << b for b in pts if t(a, b) in s) for a in pts)
cnt = hit = 0
for k in (0, 1, 2):
    for Y in types(k, range(k + 3)): cnt += 1; hit += total(Y) and irr(Y) and trans(Y)
J(hit == 0, f"atoms with equality only, at most 2 fixed: none of {cnt} symmetric relations satisfies D1")

# pairs of atoms 01|23|45, pair 01 fixed: one-one relations (also many-valued ones) unchanged by the two exchanges
sw = [(0, 1, 3, 2, 4, 5), (0, 1, 2, 3, 5, 4)]; cnt = 0; good = True
for g in itertools.product([None] + list(range(6)), repeat=6):         # g(u) = the only predecessor of u, if any
    if all(g[s[u]] == (None if g[u] is None else s[g[u]]) for s in sw for u in range(6)) and set(range(6)) <= set(g):
        cnt += 1; good &= None not in g
J(cnt and good, f"pairs, one pair fixed: all {cnt} symmetric total relations with at most one predecessor have every thing as a value (window of 3 pairs)")

# rules on the numbers, window
R = range(12)
wv = lambda r: any(r(x, u) and r(y, u) and r(v, x) and not r(v, y) for x in R for y in R for u in R for v in R)
tv = lambda r: any(r(x, y) and r(y, z) and not r(x, z) for x in R for y in R for z in R)
um = lambda r: any(r(x, u) and r(y, u) and x != y for x in R for y in R for u in R)
lt, s1, db = (lambda x, y: x < y), (lambda x, y: y == x + 1), (lambda x, y: y == 2 * x)
pr = lambda x, y: y // 2 == x // 2 + 1
J(wv(lt) and not tv(lt) and not wv(s1) and tv(s1) and not wv(db) and tv(db) and not wv(pr) and um(pr),
  "numbers below 12: x<y breaks W; x+1 and 2x keep W and break transitivity; the pairs keep W and break one-oneness")
print(f"{no[1]} of {no[0]} pass")
