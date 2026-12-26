"""Finite pieces of the argument of answer.md (R280).  Relations on 0..n-1 are lists of successor bit masks."""
import itertools

def rels(n):
    return itertools.product(range(1 << n), repeat=n)

def has(Y, x, y): return Y[x] >> y & 1

def preds(Y):
    n = len(Y)
    return [sum(1 << x for x in range(n) if has(Y, x, u)) for u in range(n)]

def W(Y):            # Y(x,u) & Y(y,u) & Y(v,x) -> Y(v,y): things with a common successor have the same predecessors
    n = len(Y); P = preds(Y)
    return all(not (Y[x] & Y[y]) or P[x] == P[y] for x in range(n) for y in range(x))

def W_literal(Y):
    r = range(len(Y))
    return all(not (has(Y, x, u) and has(Y, y, u) and has(Y, v, x)) or has(Y, v, y) for x in r for y in r for u in r for v in r)

def umk(Y):
    n = len(Y); P = preds(Y)
    return all(bin(a).count("1") <= 1 for a in Y) and all(bin(a).count("1") <= 1 for a in P)

def total(Y): return all(Y)
def irr(R): return all(not has(R, x, x) for x in range(len(R)))
def trans(R): return all(R[y] & ~R[x] == 0 for x in range(len(R)) for y in range(len(R)) if has(R, x, y))

def chain(Y, a):     # K(a, .) of p. 125: least set with a, closed along Y
    s = 1 << a
    while True:
        t = s
        for x in range(len(Y)):
            if s >> x & 1: t |= Y[x]
        if t == s: return s
        s = t

def later(Y):        # x < y : y in the chain of a successor of x
    n = len(Y); K = [chain(Y, a) for a in range(n)]
    out = []
    for x in range(n):
        m = 0
        for z in range(n):
            if has(Y, x, z): m |= K[z]
        out.append(m)
    return out

def restrict(R, N): return [R[x] & N if N >> x & 1 else 0 for x in range(len(R))]
def completed(Y, e): # things outside the chain N of e are put below all of N
    N = chain(Y, e); L = later(Y)
    return [L[x] & N if N >> x & 1 else N for x in range(len(Y))], N

res = []
def out(k, ok, text): print(f"{k} {'PASS' if ok else 'FAIL'} {text}")

# K01 no finite model of any of the three formulas
c = [0, 0, 0]
for n in range(1, 5):
    for Y in rels(n):
        if not total(Y): continue
        c[0] += irr(Y) and trans(Y)
        if 0 in preds(Y):
            c[1] += umk(Y); c[2] += W(Y)
out("K01", c == [0, 0, 0], f"D1, D2, D2w have no model with 1-4 things {c}")

# K02
ok = all(W(Y) == W_literal(Y) for n in (1, 2, 3) for Y in rels(n)) and all(W(Y) for n in range(1, 5) for Y in rels(n) if umk(Y))
weaker = [Y for Y in rels(2) if W(Y) and not umk(Y)]
out("K02", ok and bool(weaker), f"Umkeind implies W (1-4 things), not conversely (e.g. {weaker[0]})")

# K03, K04, K05
cnt = 0; ok3 = ok4 = True; bad = None; cw = 0
for n in range(1, 5):
    for Y in rels(n):
        P = preds(Y); w = W(Y)
        if 0 not in P: continue
        for e in range(n):
            if P[e]: continue
            N = chain(Y, e); L = restrict(later(Y), N)
            if w:
                cnt += 1
                ok3 &= irr(L) and trans(L) and all(restrict(Y, N)[x] & ~L[x] == 0 for x in range(n))
                C, N = completed(Y, e)
                ok4 &= irr(C) and trans(C) and all(C[x] for x in range(n) if Y[x] or not N >> x & 1)
            elif bad is None and not irr(L): bad = (Y, e)
out("K03", ok3, f"with W and e without predecessor, 'y in the chain of a successor of x' orders the chain of e ({cnt} cases, 1-4 things)")
out("K04", ok4, "with the other things put below that chain it orders the whole domain, and no thing with a Y-successor and none outside is last")
out("K05", bad is not None, f"control: without W the relation can fail to be irreflexive {bad}")

# K06 a one-one mapping with a loop outside the chain: 0->1->2->(3) , 4->4 (window; 3 is the edge)
Y = [2, 4, 8, 0, 16]
L = later(Y); C, N = completed(Y, 0)
out("K06", umk(Y) and has(L, 4, 4) and irr(restrict(L, N)) and irr(C) and trans(C) and bool(C[4]),
    "a loop outside the chain makes the uncompleted '<' reflexive; completed it is an order")

# K07 struck formula of p. 121 r04-r06
def ext(X):
    n = len(X)
    return any(all(X[i] & ~Y[i] == 0 for i in range(n)) and irr(Y) and trans(Y) for Y in rels(n))
ok = True; f = 0
for n in (1, 2, 3):
    for X in rels(n):
        if irr(X):
            e = ext(X); f += not e; ok &= e == irr(later(X))
out("K07", ok and not ext([2, 1]), f"struck p.121: an irreflexive relation lies in an order exactly if it has no cycle ({f} failures, 1-3 things)")

# K08 D1 -> D2: F a partial function inside an order, a a thing: F is one-one on the chain of a, a is no value there
ok = True; cnt = 0
for n in range(1, 5):
    for R in rels(n):
        if not (irr(R) and trans(R)): continue
        for F in itertools.product(*[[None] + [y for y in range(n) if has(R, x, y)] for x in range(n)]):
            M = [0 if y is None else 1 << y for y in F]
            for a in range(n):
                N = chain(M, a); v = [F[x] for x in range(n) if N >> x & 1 and F[x] is not None]
                G = [M[x] if N >> x & 1 else 1 << x for x in range(n)]
                cnt += 1
                ok &= len(set(v)) == len(v) and a not in v and umk(G) and preds(G)[a] == 0
out("K08", ok, f"a function F inside an order, F on the chain of a and identity elsewhere: one-one, a no value ({cnt} cases, 1-4 things)")

# K09 the rational numbers: relations invariant under the order automorphisms that fix 0 (one parameter)
def sg(t): return (t > 0) - (t < 0)
def typ(x, y): return (sg(x), sg(y), sg(x - y))
pts = range(-4, 5)       # four points on either side of 0 give every order type of four points and 0
types = sorted({typ(x, y) for x in pts for y in pts}); ix = {t: i for i, t in enumerate(types)}
quad = {(ix[typ(x, u)], ix[typ(y, u)], ix[typ(v, x)], ix[typ(v, y)]) for x in pts for y in pts for u in pts for v in pts}
quad = [(1 << a | 1 << b | 1 << d, 1 << g) for a, b, d, g in quad]
succ = [sum(1 << i for t, i in ix.items() if t[0] == s) for s in (-1, 0, 1)]
pred = [sum(1 << i for t, i in ix.items() if t[1] == s) for s in (-1, 0, 1)]
w = d2 = 0
for r in range(1 << len(types)):
    if all(r & m for m in succ):
        nop = any(not r & m for m in pred)
        if all(r & m != m or r & g for m, g in quad):
            w += 1; d2 += nop
lt = sum(1 << i for t, i in ix.items() if t[2] < 0)
out("K09", len(types) == 13 and d2 == 0 and w > 0 and all(lt & m for m in succ),
    f"rational numbers, one parameter: 2^{len(types)} invariant relations, {w} total with W, {d2} of them leave a thing without predecessor; '<' satisfies D1")

# K10 layers of pairs: functions on three pairs that commute with the exchanges of pairs 1 and 2; pair 0 is fixed
flip = lambda p: [x ^ 1 if x // 2 == p else x for x in range(6)]
s1, s2 = flip(1), flip(2); ok = True; c = d = 0
for f in itertools.product(range(6), repeat=6):
    if all(f[s[x]] == s[f[x]] for s in (s1, s2) for x in range(6)):
        c += 1
        if len(set(f)) == 6:
            d += 1; ok &= all(f[x] // 2 == x // 2 for x in range(6))
# the layered relation (n,i)->(n+1,j) in a window of five layers
Y = [(3 << (2 * (x // 2 + 1))) & 1023 for x in range(10)]
ok2 = W(Y) and not umk(Y) and preds(Y)[0] == 0
out("K10", ok and ok2 and d > 0, f"pairs: {c} commuting functions, the {d} one-one ones keep every pair; the layered relation has W, is not one-one")
