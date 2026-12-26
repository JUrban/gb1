"""Checks for the marked steps F3, F17, C2, C3, C5.  Each function returns (ok, text)."""
import itertools
import kernel as KN
from fractions_cuts import *

def less(x, y): return y[1] * x[0] < y[0] * x[1]
def equi(x, y): return y[1] * x[0] == y[0] * x[1]

def f3():
    """F3 from q != 0 alone: derived in the checker, and computed with 0 allowed for m, n, p, r, s"""
    def pf(z, h, k):
        A, B, C_ = mul(q, mul(s, m)), mul(mul(s, p), n), mul(q, mul(r, n))
        g1 = taut(eq(A, B), h, inst(eqm, mul(q, m), mul(p, n), s))
        g2 = taut(eq(B, C_), k, inst(eqm, mul(s, p), mul(r, q), n))
        return taut(E(m, n, r, s), z, cc(eq(A, C_), g1, g2), inst(eqd, mul(s, m), mul(r, n), q))
    t = show_all('m n p q r s', [nz(q), E(m, n, p, q), E(p, q, r, s)], pf)
    ok = not t.H and t.c == All('m n p q r s', Imp(nz(q), E(m, n, p, q), E(p, q, r, s), E(m, n, r, s)))
    zero = 0
    for a_, b_, c_, d_, e_, f_ in itertools.product(range(5), repeat=6):
        if d_ and equi((a_, b_), (c_, d_)) and equi((c_, d_), (e_, f_)):
            ok &= equi((a_, b_), (e_, f_)); zero += b_ == 0 or f_ == 0
    return ok and zero > 0, f"F3 derived from q != 0 alone; holds also in the {zero} cases below 5 with n = 0 or s = 0"

def f17():
    """a pair with a member 0 admitted: which law fails"""
    a1 = show_all('n p q', [], lambda: taut(Not(L(p, q, Z, n))))
    a2 = show_all('m p q', [], lambda: taut(Not(L(m, Z, p, q))))
    ok = not a1.H and not a2.H
    G = [(i, j) for i in range(1, 9) for j in range(1, 9)]
    for w in [(i, j) for i in range(9) for j in range(9) if i * j == 0]:
        X = G + [w]
        noF3 = any(equi(x, w) and equi(w, y) and not equi(x, y) for x in G for y in G)
        noF9 = not any(less(w, x) for x in X); noF10 = not any(less(x, w) for x in X)
        ok &= noF3 if w == (0, 0) else noF10 if w[0] == 0 else noF9
        ok &= noF3 == (w == (0, 0))
    return ok, "F17: nothing below (0,n), nothing above (m,0) (derived); with (0,0) F3 fails, with (0,n) F10, with (m,0) F9 (members < 9)"

def c2():
    """a chain of 4 classes with 2 equivalent members each, all 256 sets, all pairs (C, D)"""
    el = [(i, h) for i in range(4) for h in (0, 1)]; R8 = range(8); A = range(256)
    lo = [sum(1 << j for j in R8 if el[j][0] < el[i][0]) for i in R8]
    sa = [sum(1 << j for j in R8 if el[j][0] == el[i][0]) for i in R8]
    p3 = [all(lo[i] & ~X == 0 for i in R8 if X >> i & 1) for X in A]
    c1 = [all(sa[i] & ~X == 0 for i in R8 if X >> i & 1) for X in A]
    def holds(d3, d1, c3):
        cs_ = [X for X in A if p3[X] or not c3]; ds = [X for X in A if (p3[X] or not d3) and (c1[X] or not d1)]
        return all(X & ~Y == 0 or Y & ~X == 0 for X in cs_ for Y in ds)
    ok = holds(1, 1, 1) and not holds(0, 1, 1) and not holds(1, 0, 1) and not holds(1, 1, 0)
    return ok, "C2 from (3) for D, C1 for D, (3) for C on all pairs of 256 sets; fails when any one of the three is dropped"

def c3():
    """what C3 cites, on the fractions; and the referee's kind of situation"""
    G = [(i, j) for i in range(1, 8) for j in range(1, 8)]; ok = True
    for u_ in G:
        B_ = [x for x in G if less(x, u_)]
        ok &= less((u_[0], 2 * u_[1]), u_) and not less(u_, u_)
        for x in B_:
            md = (x[0] + u_[0], x[1] + u_[1]); ok &= min(md) > 0 and less(x, md) and less(md, u_)
            ok &= all(less(y, u_) for y in G if less(y, x))
    # "everything below everything" has F4, F8, F10 and then the set below u is the set of all fractions, against (2);
    # it is excluded now, since there x ~ x (F1) and x < x hold together, against F7
    al = lambda x, y: True
    ok &= all(al(u_, u_) and equi(u_, u_) for u_ in G)
    return ok, "C3: the four properties below each fraction (members < 8); the relation with F4, F8, F10 but without (2) violates F1 with F7"

def c5():
    """cells (0,1) {1} (1,2) {2} (2,oo), each in 2 equivalent parts: 1024 sets, any sets with the property, not only cuts"""
    ce = [(i, h) for i in range(5) for h in (0, 1)]; N_ = range(10); A = range(1024)
    lo = [sum(1 << j for j in N_ if ce[j][0] < ce[i][0] or ce[j][0] == ce[i][0] and ce[i][0] % 2 == 0) for i in N_]
    hi = [sum(1 << j for j in N_ if ce[j][0] > ce[i][0] or ce[j][0] == ce[i][0] and ce[i][0] % 2 == 0) for i in N_]
    mem = lambda X: [i for i in N_ if X >> i & 1]
    q3 = [all(lo[i] & ~X == 0 for i in mem(X)) for X in A]; q4 = [all(hi[i] & X for i in mem(X)) for X in A]
    ok = all(Q[X | Y] for Q in (q3, q4) for X in A if Q[X] for Y in A if Q[Y])
    cuts = [X for X in A if 0 < X < 1023 and q3[X] and q4[X]]; ok &= len(cuts) == 2
    fams = 0
    for k in range(1, len(cuts) + 1):
        for fam in itertools.combinations(cuts, k):
            U_ = 0
            for X in fam: U_ |= X
            fams += 1; ok &= U_ in cuts and all(X & ~U_ == 0 for X in fam)
            ok &= all(U_ & ~Y == 0 for Y in A if all(X & ~Y == 0 for X in fam))
    return ok, f"C5: (3) and (4) pass from any two of 1024 sets to the union; {fams} families of cuts of the model: union a cut and least"

ALL = [f3, f17, c2, c3, c5]
