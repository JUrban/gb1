"""Checks for the four steps changed after the referee: F17 (second half), C2, C3, C5.
The derivations here are not entered in TH, so that the counts of the older checks stay as they were."""
from itertools import combinations, product
from fractions_cuts import *
def lt_(x, y): return y[1] * x[0] < y[0] * x[1]
def eq_(x, y): return y[1] * x[0] == y[0] * x[1]
def closed(t, f): return t.c == f and not t.H and not fv(t.c)
def f17():
    a = show_all('n p q', [], lambda: taut(Not(L(p, q, Z, n))))          # nothing lies below (0,n)
    b = show_all('m p q', [], lambda: taut(Not(L(m, Z, p, q))))          # nothing lies above (m,0)
    ok = closed(a, All('n p q', Not(L(p, q, Z, n)))) and closed(b, All('m p q', Not(L(m, Z, p, q))))
    R = range(5); full = [x for x in product(R, R) if 0 not in x]
    def F3(M): return all(not (eq_(x, y) and eq_(y, z)) or eq_(x, z) for x in M for y in M for z in M)
    for bad in [x for x in product(R, R) if 0 in x]:                     # admit one pair with a member 0
        M = full + [bad]
        broken = (not F3(M), not any(lt_(bad, y) for y in M), not any(lt_(y, bad) for y in M))
        ok &= broken[0] if bad == (0, 0) else F3(M) and (broken[2] if bad[0] == 0 else broken[1])
    return ok
def c2():
    # derived from exactly (3) for C, (3) for D, C1 for D, F7 (and: members of C, D are fractions)
    C1D = All('m n p q', Imp(nz(m, n), DD(p, q), E(m, n, p, q), DD(m, n)))
    hs = [dom(C), dom(DD), k3(C), k3(DD), C1D, C(p, q), Not(DD(p, q)), DD(m, n)]
    h = [hyp(A) for A in hs]
    t = taut(C(m, n), *h[5:], inst(h[0], p, q), inst(h[1], m, n), inst(h[2], m, n, p, q), inst(h[3], p, q, m, n),
             inst(h[4], p, q, m, n), inst(FT, m, n, p, q), taut(Imp(E(m, n, p, q), E(p, q, m, n))))
    ok = t.c == C(m, n) and t.H <= set(hs)
    # all pairs of sets of six fractions: with the premises comparable, without any one of them not always
    G = [(1, 2), (2, 4), (1, 1), (2, 2), (2, 1), (4, 2)]; I = range(6)
    down = [sum(1 << i for i in I if lt_(G[i], G[j])) for j in I]; same = [sum(1 << i for i in I if eq_(G[i], G[j])) for j in I]
    cl = lambda X, w: all(w[j] & ~X == 0 for j in I if X >> j & 1)
    fail = [0] * 4
    for X, Y in product(range(64), repeat=2):
        pr_ = (cl(X, down), cl(Y, down), cl(Y, same)); comparable = not X & ~Y or not Y & ~X
        if not comparable:
            fail[0] += all(pr_)
            for k in range(3): fail[k + 1] += all(pr_[j] for j in range(3) if j != k)
    return ok and fail[0] == 0 and all(fail[1:])
def c3():
    # truth table: F1 (x~x) and F7 for x, x exclude x<x
    f7 = lambda l, e, g: (l or e or g) and not (l and e) and not (l and g) and not (e and g)
    ok = all(not l for l, e in product((False, True), repeat=2) if e and f7(l, e, l))
    # the situation against the old step: "<" holding always.  F4, F8, F10 hold, (2) fails; F7 with F1 is violated
    G = list(product(range(1, 4), repeat=2)); every = lambda x, y: True
    F4 = all(every(x, z) for x in G for y in G for z in G if every(x, y) and every(y, z))
    F8 = all(every(x, (x[0] + y[0], x[1] + y[1])) and every((x[0] + y[0], x[1] + y[1]), y) for x in G for y in G)
    F10 = all(every((x[0], 2 * x[1]), x) for x in G)
    two_fails = all(every(x, (1, 1)) for x in G); f7f1 = all(eq_(x, x) and f7(every(x, x), eq_(x, x), every(x, x)) for x in G)
    ok &= F4 and F8 and F10 and two_fails and not f7f1
    ok &= closed(gen('a', gen('b', inst(nzs, 'a', 'b'))), All('a b', Imp(nz('a'), nz(add('a', 'b')))))   # mediant is a fraction
    return ok and all(not lt_(x, x) for x in product(range(1, 30), repeat=2))
def c5_letters():
    """One cut K of the family, the union V, the cut D, an E: four set letters, no index and no numbering."""
    KK = lambda x, y: P('K', x, y); V = lambda x, y: P('V', x, y)
    kv, kc = incl(KK, V), Cut(KK); hv, hk = hyp(kv), hyp(kc); got = []
    got.append((choose(part(hk, k1(KK)), 'm n', lambda g: wit(k1(V), [m, n], g, inst(hv, m, n))), k1(V), {kv, kc}))
    vd = incl(V, DD)
    got.append((choose(part(hyp(Cut(DD)), k2(DD)), 'm n', lambda g: wit(k2(V), [m, n], g, inst(hyp(vd), m, n))), k2(V), {vd, Cut(DD)}))
    x3 = [KK(p, q), nz(m, n), L(m, n, p, q)]
    got.append((taut(V(m, n), *map(hyp, x3), inst(part(hk, k3(KK)), m, n, p, q), inst(hv, m, n)), V(m, n), {kv, kc, *x3}))
    got.append((choose(taut(up(KK, m, n), hyp(KK(m, n)), inst(part(hk, k4(KK)), m, n)), 'g h',
                lambda y: wit(up(V, m, n), ['g', 'h'], y, inst(hv, 'g', 'h'))), up(V, m, n), {kv, kc, KK(m, n)}))
    return all(t.c == f and t.H <= H for t, f, H in got)
def c5_model():
    """Sets built from 13 cells (0,1) {1} (1,2) ... {6} (6,oo): every non-empty family of cuts; every E."""
    N = 13; FULL = (1 << N) - 1; I = range(N)
    def isp(X):
        mem = [i for i in I if X >> i & 1]
        return (X != 0, X != FULL, all(X & ((1 << i) - 1) == (1 << i) - 1 for i in mem), all(i % 2 == 0 or X >> (i + 1) for i in mem))
    cuts = [X for X in range(FULL + 1) if all(isp(X))]; ok = len(cuts) == 6; n_ = 0
    for k in range(1, 7):
        for fam in combinations(cuts, k):
            W = 0
            for X in fam: W |= X
            n_ += 1; ok &= all(isp(W)) and all(not X & ~W for X in fam)
            ok &= all(not W & ~Y for Y in range(FULL + 1) if all(not X & ~Y for X in fam))
    # the hypotheses are used: the empty family violates (1); all cuts below n = 1, 2, 3, ... together violate (2)
    ok &= not isp(0)[0] and all(any(x[0] < k * x[1] for k in range(1, 41)) for x in product(range(1, 40), repeat=2))
    return ok, n_
