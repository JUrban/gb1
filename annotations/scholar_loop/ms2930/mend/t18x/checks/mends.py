"""Checks for the mended steps C1, C3, C5.
"Letters only": < and ~ are mere relation letters R, T, so that a derivation can use nothing about them except the
facts put in as hypotheses; the hypotheses of the theorem are then compared with the list the step cites."""
import itertools
import kernel as KN
from fractions_cuts import *
x, y, w = 'x', 'y', 'w'
def R(a_, b_): return P('R', a_, b_)
def Q(a_, b_): return P('T', a_, b_)
F4 = All('x y w', Imp(R(x, y), R(y, w), R(x, w)))
F5 = All('x y w', Imp(Q(x, y), R(y, w), R(x, w)))
F7 = All('x y', And(Or(R(x, y), Q(x, y), R(y, x)), Not(And(R(x, y), Q(x, y))), Not(And(R(x, y), R(y, x))), Not(And(Q(x, y), R(y, x)))))
F8 = All('x y', Imp(R(x, y), Ex('w', And(R(x, w), R(w, y)))))
F10 = All('y', Ex('x', R(x, y)))
M = lambda t: P('C', t)
P3 = All('x y', Imp(M(y), R(x, y), M(x)))
P4 = All('x', Imp(M(x), Ex('w', And(M('w'), R(x, 'w')))))

def c1_letters():
    def pf(h, k):                                   # h: x in C, k: y ~ x
        return choose(taut(Ex('w', And(M(w), R(x, w))), h, inst(hyp(P4), x)), 'w', lambda g:
            taut(M(y), g, k, inst(hyp(F5), y, x, w), inst(hyp(P3), y, w)))
    t = show_all('x y', [M(x), Q(y, x)], pf)
    return t.H == {F5, P3, P4} and t.c == All('x y', Imp(M(x), Q(y, x), M(y)))

def c1_situation():
    """X = the fractions below (1,1) with (1,1) itself: derived for all fractions: (3) holds, (4) fails, (2,2) is not in X"""
    X = lambda a_, b_: And(nz(a_, b_), Or(L(a_, b_, one, one), And(eq(a_, one), eq(b_, one))))
    def none(h):                                    # h: (g,h) in X and (1,1) < (g,h)
        g, k = 'g', 'h'
        same = And(eq(g, one), eq(k, one))
        e_ = disch(same, cc(eq(g, k), taut(eq(g, one), hyp(same)), taut(eq(k, one), hyp(same))))
        return taut(F, h, inst(FT, g, k, one, one), taut(Imp(same, E(g, k, one, one)), e_))
    n4 = disch(k4(X), choose(taut(up(X, one, one), inst(hyp(k4(X)), one, one)), 'g h', none))
    def below(h, z_, l):                            # (p,q) in X, (m,n) < (p,q): (m,n) < (1,1)
        same = And(eq(p, one), eq(q, one))
        e_ = disch(same, cc(eq(p, q), taut(eq(p, one), hyp(same)), taut(eq(q, one), hyp(same))))
        return taut(X(m, n), h, z_, l, inst(FLL, m, n, p, q, one, one), inst(FLE, m, n, p, q, one, one),
                    taut(Imp(same, E(p, q, one, one)), e_))
    t3 = show_all('m n p q', [X(p, q), nz(m, n), L(m, n, p, q)], below)
    out22 = taut(And(X(one, one), E(two, two, one, one), Not(X(two, two))))
    return all(not t.H for t in (n4, t3, out22)) and n4.c == Not(k4(X)) and t3.c == k3(X)

def c3_letters():
    u_ = 'u'
    B = lambda t: R(t, u_)
    k_1 = Ex('x', B(x)); k_2 = Ex('x', Not(B(x)))
    k_3 = All('x y', Imp(B(y), R(x, y), B(x))); k_4 = All('x', Imp(B(x), Ex('w', And(B(w), R(x, w)))))
    s1 = inst(hyp(F10), u_)
    s2 = wit(k_2, [u_], inst(hyp(F7), u_, u_))
    s3 = show_all('x y', [B(y), R(x, y)], lambda h, k: taut(B(x), h, k, inst(hyp(F4), x, y, u_)))
    s4 = show_all('x', [B(x)], lambda h: choose(taut(Ex('w', And(R(x, w), R(w, u_))), h, inst(hyp(F8), x, u_)), 'w',
         lambda g: wit(Ex('w', And(B(w), R(x, w))), [w], g)))
    t = gen(u_, taut(And(k_1, k_2, k_3, k_4), s1, s2, s3, s4))
    return (s1.H, s2.H, s3.H, s4.H) == ({F10}, {F7}, {F4}, {F8}) and t.H == {F4, F7, F8, F10}

def c3_situation():
    """every point below every point: F4, F8, F10 hold, (2) fails; F7 is violated"""
    pts = range(3); r = {(a_, b_) for a_ in pts for b_ in pts}
    f4 = all((a_, c_) in r for a_, b_ in r for c_ in pts if (b_, c_) in r)
    f8 = all(any((a_, c_) in r and (c_, b_) in r for c_ in pts) for a_, b_ in r)
    f10 = all(any((a_, b_) in r for a_ in pts) for b_ in pts)
    no2 = all((a_, 0) in r for a_ in pts)
    # F7 asks exactly one of x<x, x~x, x<x: impossible if x<x, whatever ~ is
    f7 = any(sum(((0, 0) in r, same, (0, 0) in r)) == 1 for same in (False, True))
    return f4 and f8 and f10 and no2 and not f7

def c5_member():
    """K, D, V are set letters (any sets of fractions); no index occurs.  V stands for the union."""
    Kk = lambda a_, b_: P('K', a_, b_); V = lambda a_, b_: P('V', a_, b_)
    hK, hKV, hVD = hyp(Cut(Kk)), hyp(incl(Kk, V)), hyp(incl(V, DD))
    s0 = part(hK, dom(Kk))
    s1 = choose(part(hK, k1(Kk)), 'm n', lambda g: wit(k1(V), [m, n], g, inst(hKV, m, n)))
    s2 = choose(part(hD, k2(DD)), 'm n', lambda g: wit(k2(V), [m, n], g, inst(hVD, m, n)))
    s3 = show_all('m n p q', [Kk(p, q), nz(m, n), L(m, n, p, q)], lambda h, z_, l:
         taut(V(m, n), h, z_, l, inst(part(hK, k3(Kk)), m, n, p, q), inst(hKV, m, n)))
    s4 = show_all('m n', [Kk(m, n)], lambda h: choose(taut(up(Kk, m, n), h, inst(part(hK, k4(Kk)), m, n)), 'g h',
         lambda g: wit(up(V, m, n), ['g', 'h'], g, inst(hKV, 'g', 'h'))))
    kv = {Cut(Kk), incl(Kk, V)}
    return s0.H <= kv and s1.H == kv and s3.H == kv and s4.H == kv and s2.H == {Cut(DD), incl(V, DD)}

def c5_families():
    """all relations on 3 points, all families (arbitrary sets of cuts); what happens without 'not empty', without the bound"""
    pts = range(3); prs = [(i, j) for i in pts for j in pts]
    subs = [frozenset(i for i in pts if b >> i & 1) for b in range(8)]
    bad = seen = noD = 0
    for bits in range(512):
        r = {p_ for k, p_ in enumerate(prs) if bits >> k & 1}
        def cut(c_): return (0 < len(c_) < 3 and all(i in c_ for i, j in r if j in c_)
                             and all(any((i, j) in r for j in c_) for i in c_))
        cuts = [c_ for c_ in subs if cut(c_)]
        for k in range(1, len(cuts) + 1):
            for fam in itertools.combinations(cuts, k):
                un = frozenset().union(*fam)
                if any(all(c_ <= d_ for c_ in fam) for d_ in cuts):
                    seen += 1
                    least_ = all(c_ <= un for c_ in fam) and all(un <= e_ for e_ in cuts if all(c_ <= e_ for c_ in fam))
                    bad += not (cut(un) and least_)
                else: noD += not cut(un)
    return bad, seen, noD

def results():
    yield c1_letters(), "C1 mended: derived with < and ~ as letters from exactly F5, (3), (4)"
    yield c1_situation(), "C1: the referee's set {below (1,1)} + (1,1) has (3), not (2,2), and violates (4) (derived)"
    yield c3_letters(), "C3 mended: derived with < and ~ as letters, (1) from F10, (2) from F7, (3) from F4, (4) from F8"
    yield c3_situation(), "C3: 'all below all' has F4, F8, F10 without (2), and violates F7"
    yield c5_member(), "C5 mended: what one member K and the bound D give the union, derived for any sets K, D, no index"
    bad, seen, noD = c5_families()
    yield bad == 0 and seen > 0 and noD > 0, f"C5 for arbitrary sets of cuts, all relations on 3 points: {bad} failures in {seen} families; without the bound {noD}"
