"""Checks for the step F13-F16, changed after the referee: (a) closure, (b) first member, (c) exchange and second
member, (d) both members.  Nothing here is entered in TH, so the counts of the older checks stay as they were."""
from itertools import product
from fractions_cuts import *
def th(key): return next(TH[k] for k in TH if k.split()[0] == key)
def closed(t, f): return t.c == f and not t.H and not fv(t.c)
OPS = {'+': sm, '.': pr}
def a_closure():
    ok = True
    for op in OPS.values():
        def pf(h):
            mem = [inst(nzm, q, m), inst(nzs, mul(q, m), mul(p, n)), inst(nzm, m, p), inst(nzm, n, q)]
            return taut(nz(*op(m, n, p, q)), h, *mem)
        H = nz(m, n, p, q)
        CL[op] = show_all('m n p q', [H], pf); ok &= closed(CL[op], All('m n p q', Imp(H, nz(*op(m, n, p, q)))))
    return ok
CL, SND = {}, {}
FST = {(sm, E): 'F13', (sm, L): 'F14', (pr, E): 'F15', (pr, L): 'F16'}
def b_first():      # the statements F13-F16 themselves, written out again (the older check did not compare them)
    return all(closed(th(k), All('m n p q r s', Imp(six, R(m, n, r, s), R(*op(m, n, p, q), *op(r, s, p, q))))) for (op, R), k in FST.items())
def c_second():
    ok = True
    for op in OPS.values():
        l, g = op(m, n, p, q), op(p, q, m, n); A = And(eq(l[0], g[0]), eq(l[1], g[1]))
        ok &= closed(show_all('m n p q', [], lambda: taut(A, ring(l[0], g[0]), ring(l[1], g[1]))), All('m n p q', A))
    for (op, R), k in FST.items():      # y R w -> x+y R x+w, from the law for the first member at (y, x, w)
        C_ = R(*op(m, n, p, q), *op(m, n, r, s))
        SND[op, R] = show_all('m n p q r s', [six, R(p, q, r, s)], lambda z, h: taut(C_, z, h, inst(th(k), p, q, m, n, r, s)))
        ok &= closed(SND[op, R], All('m n p q r s', Imp(six, R(p, q, r, s), C_)))
    return ok
def d_both():       # x R1 z and y R2 w -> x+y R3 z+w, through z+y, by F3-F6
    ok = True; eight = nz(m, n, p, q, r, s, u, v)
    for op in OPS.values():
        for R1, R2, law in ((E, E, 'F3'), (L, L, 'F4'), (E, L, 'F5'), (L, E, 'F6')):
            R3 = E if R1 is E and R2 is E else L
            def pf(z, h, k):
                X, M, Y = op(m, n, p, q), op(r, s, p, q), op(r, s, u, v)
                one_ = taut(R1(*X, *M), z, h, inst(th(FST[op, R1]), m, n, p, q, r, s))
                two_ = taut(R2(*M, *Y), z, k, inst(SND[op, R2], r, s, p, q, u, v))
                fr = [taut(nz(*w), z, inst(CL[op], *i)) for w, i in ((X, (m, n, p, q)), (M, (r, s, p, q)), (Y, (r, s, u, v)))]
                return taut(R3(*X, *Y), *fr, one_, two_, inst(th(law), *X, *M, *Y))
            f = All('m n p q r s u v', Imp(eight, R1(m, n, r, s), R2(p, q, u, v), R3(*op(m, n, p, q), *op(r, s, u, v))))
            ok &= closed(show_all('m n p q r s u v', [eight, R1(m, n, r, s), R2(p, q, u, v)], pf), f)
    return ok
def lt_(x, y): return y[1] * x[0] < y[0] * x[1]
def eq_(x, y): return y[1] * x[0] == y[0] * x[1]
G = list(product(range(1, 5), repeat=2))
def holds(op):
    """(closed, first member, exchange, second member) on fractions with members 1-4"""
    V = {(x, y): op(x, y) for x in G for y in G}
    def side(f): return all(R(f(x, y), f(z, y)) for R in (eq_, lt_) for x in G for z in G if R(x, z) for y in G)
    return (all(0 not in w for w in V.values()), side(lambda x, y: V[x, y]), all(V[x, y] == V[y, x] for x in G for y in G), side(lambda x, y: V[y, x]))
def small():
    return all(holds(f) == (True,) * 4 for f in (lambda x, y: (y[1]*x[0] + y[0]*x[1], x[1]*y[1]), lambda x, y: (x[0]*y[0], x[1]*y[1])))
def against():
    # the situation against the old step: x o y = (q.m, n) respects ~ and < in x, not in y; now the exchange (c) is violated
    one_sided = holds(lambda x, y: (y[1] * x[0], x[1])) == (True, True, False, False)
    # exchange alone does not do either: the mediant
    med = holds(lambda x, y: (x[0] + y[0], x[1] + y[1])) == (True, False, True, False)
    # closure is used in (d): with (0,0) in the middle F3 fails
    return one_sided and med and eq_((1, 1), (0, 0)) and eq_((0, 0), (2, 1)) and not eq_((1, 1), (2, 1))
