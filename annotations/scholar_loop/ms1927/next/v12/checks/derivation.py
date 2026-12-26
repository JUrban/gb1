"""The derivation of page 037 r12-r13 from the definitions of pages 035-037.  Each lemma is a kernel theorem."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kernel import *
from auto import auto, neg
import kernel
def v(n, t=I): return ('v', n, t)
def P1(n): return v(n, PRED)
def ap(f, *a):
    for x in a: f = ('app', f, x)
    return nf(f)
def al(xs, A):
    for x in reversed(xs): A = ('all', x[2], close(A, x))
    return A
def ex(x, A): return ('ex', x[2], close(A, x))
def lam(xs, A):
    for x in reversed(xs): A = ('lam', x[2], close(A, x))
    return A
def imp(*a): return a[0] if len(a) == 1 else ('imp', a[0], imp(*a[1:]))
def an(*a): return a[0] if len(a) == 1 else ('and', a[0], an(*a[1:]))
def iff(a, b): return ('and', ('imp', a, b), ('imp', b, a))
def eq(a, b): return ('eq', a, b)
a, b, c, d, m, n, p, q, x, y, z, w = [v(k) for k in 'abcdmnpqxyzw']
x1, y1, z1 = v('x1'), v('y1'), v('z1')           # bound names of the definitions, used nowhere else
P, Q, P2, Q2, X = [P1(k) for k in ('P', 'Q', 'P2', 'Q2', 'X')]; R, S = v('R', REL), v('S', REL)
def at(th, *ts):
    for t in ts: th = allE(th, t)
    return th
def gen(xs, th):
    for t in reversed(xs): th = allI(t, th)
    return th
def split(t): return [andE(t, 1)] + split(andE(t, 2)) if t.c[0] == 'and' else [t]
def join(ts): return ts[0] if len(ts) == 1 else andI(ts[0], join(ts[1:]))
def disch(As, th):
    for A in reversed(As): th = impI(A, th)
    return th
# ---- definitions
def corr(r, P, Q):        # r pairs the P one-one with the Q (page 035 r10-r13)
    return an(al([x1], imp(ap(P, x1), ex(y1, an(ap(Q, y1), ap(r, x1, y1))))), al([y1], imp(ap(Q, y1), ex(x1, an(ap(P, x1), ap(r, x1, y1))))),
              al([x1, y1, z1], imp(an(ap(P, x1), ap(Q, y1), ap(Q, z1), ap(r, x1, y1), ap(r, x1, z1)), eq(y1, z1))),
              al([x1, z1, y1], imp(an(ap(P, x1), ap(P, z1), ap(Q, y1), ap(r, x1, y1), ap(r, z1, y1)), eq(x1, z1))))
EQN = define('Eqn', lam([P, Q], ex(R, corr(R, P, Q))))
EXT = constant('Ext', fn(fn(PRED, O), I))                                     # extension of a predicate of predicates, a thing
NUM = define('Num', lam([P], ap(EXT, lam([X], ap(EQN, X, P)))))               # page 036 r01-r02
ZERO = define('Zero', ap(NUM, lam([x], neg(eq(x, x)))))                       # page 036 r10-r12
def less(P, Q, x): return al([y1], iff(ap(P, y1), an(neg(eq(y1, x)), ap(Q, y1)))) # page 036 r16-r17
F = define('F', lam([m, n], ex(P, ex(Q, an(eq(m, ap(NUM, P)), eq(n, ap(NUM, Q)), ex(x, an(ap(Q, x), less(P, Q, x))))))))  # r19-r21
def hered(P): return al([x1, y1], imp(an(ap(P, x1), ap(F, x1, y1)), ap(P, y1)))
PHI = define('Phi', lam([m, n], al([P], imp(ap(P, m), hered(P), ap(P, n)))))  # page 037 r00-r05
def N(n): return lam([m], ap(PHI, m, n))                                      # Phi(m,n) taken as predicate of m (r15)
# ---- the one principle that is not pure logic
EXTAX = axiom('Ext', al([P, Q], iff(eq(ap(EXT, lam([X], ap(EQN, X, P))), ap(EXT, lam([X], ap(EQN, X, Q)))),
                                    al([X], iff(ap(EQN, X, P), ap(EQN, X, Q))))))
T = {}; INFO = {}
def keep(name, th, goal):
    assert th.c == nf(goal) and not th.hyps and not fv(th.c), name
    T[name] = th; INFO[name] = kernel.STEPS[0]
def eqn_from(r, P, Q, facts):   # Eqn P Q by the relation r
    g = split_goal(corr(r, P, Q)); t = join([auto(facts, k) for k in g])
    return conv(exI(ex(S, corr(S, P, Q)), r, t), ap(EQN, P, Q))
def split_goal(A):
    A = nf(A); r = []
    for _ in range(3): r.append(A[1]); A = A[2]
    return r + [A]
def with_corr(P, Q, r, k):      # from Eqn P Q get r with its four properties, prove k(facts), discharge
    h = conv(assume(ap(EQN, P, Q)), ex(r, corr(r, P, Q))); return exE(h, r, k(split(assume(nf(corr(r, P, Q))))))
def build():
    # A1-A3 equinumerosity is an equivalence relation
    keep('A1 refl', gen([P], eqn_from(lam([x, y], eq(x, y)), P, P, [])), al([P], ap(EQN, P, P)))
    A = ap(EQN, P, Q); B = ap(EQN, Q, X)
    keep('A2 symm', gen([P, Q], impI(A, with_corr(P, Q, R, lambda f: eqn_from(lam([x, y], ap(R, y, x)), Q, P, f)))),
         al([P, Q], imp(A, ap(EQN, Q, P))))
    comp = lam([x, y], ex(z, an(ap(Q, z), ap(R, x, z), ap(S, z, y))))
    keep('A3 trans', gen([P, Q, X], disch([A, B], with_corr(P, Q, R, lambda f: with_corr(Q, X, S, lambda g: eqn_from(comp, P, X, f + g))))),
         al([P, Q, X], imp(A, B, ap(EQN, P, X))))
    # A4 equal numbers iff equinumerous
    E = eq(ap(NUM, P), ap(NUM, Q)); ax = at(EXTAX, P, Q); raw = ax.c[1][1]
    i = impE(andE(ax, 1), conv(assume(E), raw)); i = impE(andE(at(i, P), 1), at(T['A1 refl'], P))
    h = assume(A); u = impI(ap(EQN, X, P), impE(impE(at(T['A3 trans'], X, P, Q), assume(ap(EQN, X, P))), h))
    k = impI(ap(EQN, X, Q), impE(impE(at(T['A3 trans'], X, Q, P), assume(ap(EQN, X, Q))), impE(at(T['A2 symm'], P, Q), h)))
    j = conv(impE(andE(ax, 2), allI(X, andI(u, k))), E)
    keep('A4 number', gen([P, Q], andI(impI(E, i), impI(A, j))), al([P, Q], iff(E, A)))
    # A5, A6 take away / add one thing on both sides
    hy = [ap(Q, x), ap(Q2, z), less(P, Q, x), less(P2, Q2, z)]; hs = [assume(nf(t)) for t in hy]
    r = lam([a, b], ('or', ap(R, a, b), an(ap(R, a, z), ap(R, x, b))))
    keep('A5 less one', gen([P, Q, P2, Q2, x, z], disch(hy + [ap(EQN, Q, Q2)], with_corr(Q, Q2, R, lambda f: eqn_from(r, P, P2, f + hs)))),
         al([P, Q, P2, Q2, x, z], imp(*hy, ap(EQN, Q, Q2), ap(EQN, P, P2))))
    r = lam([a, b], ('or', an(eq(a, x), eq(b, z)), an(ap(P, a), ap(P2, b), ap(R, a, b))))
    keep('A6 plus one', gen([P, Q, P2, Q2, x, z], disch(hy + [ap(EQN, P, P2)], with_corr(P, P2, R, lambda f: eqn_from(r, Q, Q2, f + hs)))),
         al([P, Q, P2, Q2, x, z], imp(*hy, ap(EQN, P, P2), ap(EQN, Q, Q2))))
    # B1-B3 F is one-valued, one-one, and 0 follows none
    def openF(s, t, P, Q, x, k):
        e = conv(assume(ap(F, s, t)), Fdef(s, t))
        A1 = nf(put(e.c[2], P)); A2 = nf(put(A1[2], Q)); A3 = A2[2][2]; A4 = nf(put(A3[2], x))
        f = split(assume(A2)); g = split(andE(andE(assume(A2), 2), 2)) ; body = k(f[0], f[1], andE(assume(A4), 1), andE(assume(A4), 2))
        body = exE(andE(andE(assume(A2), 2), 2), x, body)
        return exE(e, P, exE(assume(A1), Q, body))
    def Fdef(s, t): return nf(('app', ('app', DEFS['F'], s), t))
    def num(way, P, Q, th): return impE(andE(at(T['A4 number'], P, Q), way), th)
    def one(ta, tb, lem, first):      # F(ta), F(tb) share a letter; conclude equality of the other letters
        def k1(e1, e2, h1, l1):
            def k2(g1, g2, h2, l2):
                (sh1, sh2, o1, o2) = (e1, g1, e2, g2) if first else (e2, g2, e1, g1)
                U, V, U2, V2 = (P, P2, Q, Q2) if first else (Q, Q2, P, P2)
                e = auto([sh1, sh2], eq(ap(NUM, U), ap(NUM, V)))
                t = at(T[lem], P, Q, P2, Q2, x, z)
                for hh in (h1, h2, l1, l2, num(1, U, V, e)): t = impE(t, hh)
                return auto([o1, o2, num(2, U2, V2, t)], eq(ta[1], tb[1]) if first else eq(ta[0], tb[0]))
            return openF(tb[0], tb[1], P2, Q2, z, k2)
        return openF(ta[0], ta[1], P, Q, x, k1)
    keep('B1 F one-valued', gen([a, b, c], disch([ap(F, a, b), ap(F, a, c)], one((a, b), (a, c), 'A6 plus one', True))),
         al([a, b, c], imp(ap(F, a, b), ap(F, a, c), eq(b, c))))
    keep('B2 F one-one', gen([a, b, c], disch([ap(F, a, c), ap(F, b, c)], one((a, c), (b, c), 'A5 less one', False))),
         al([a, b, c], imp(ap(F, a, c), ap(F, b, c), eq(a, b))))
    emp = lam([x], neg(eq(x, x)))
    def k0(e1, e2, h1, l1):
        e = num(1, Q, emp, auto([conv(refl(ZERO), eq(ZERO, ap(NUM, emp))), e2], eq(ap(NUM, Q), ap(NUM, emp))))
        return impE(impI(e.c, with_corr(Q, emp, R, lambda f: auto(f + [h1], BOT))), e)
    keep('B3 zero first', gen([a], impI(ap(F, a, ZERO), openF(a, ZERO, P, Q, x, k0))), al([a], neg(ap(F, a, ZERO))))
    # C1-C4 the series
    ph = lambda s, t: ap(PHI, s, t)
    def Pdef(s, t): return nf(('app', ('app', DEFS['Phi'], s), t))
    keep('C1 Phi(m,m)', gen([m], conv(gen([P], disch([ap(P, m), hered(P)], assume(ap(P, m)))), ph(m, m))), al([m], ph(m, m)))
    t = at(conv(assume(ph(m, a)), Pdef(m, a)), P); t = impE(impE(t, assume(ap(P, m))), assume(hered(P)))
    t = impE(at(assume(hered(P)), a, b), andI(t, assume(ap(F, a, b))))
    keep('C2 Phi passes on', gen([m, a, b], disch([ph(m, a), ap(F, a, b)], conv(gen([P], disch([ap(P, m), hered(P)], t)), ph(m, b)))),
         al([m, a, b], imp(ph(m, a), ap(F, a, b), ph(m, b))))
    def induct(s, t, C, base, step):  # Phi(s,t), C(s), C hereditary / C(t)   (page 037 r20-r21)
        u = at(conv(assume(ph(s, t)), Pdef(s, t)), C); return impE(impE(u, base), step)
    C = lam([x], ('or', eq(m, x), ex(p, an(ap(F, p, x), ph(m, p)))))
    step = auto([T['C1 Phi(m,m)'], T['C2 Phi passes on']], hered(C))
    keep('C3 last step', gen([m, n], impI(ph(m, n), induct(m, n, C, auto([], ap(C, m)), step))), al([m, n], imp(ph(m, n), ap(C, n))))
    keep('D1 series one longer', auto([T[k] for k in ('B2 F one-one', 'C1 Phi(m,m)', 'C2 Phi passes on', 'C3 last step')], D1 := al([a, b, m], imp(ap(F, a, b), iff(ph(m, b), ('or', ph(m, a), eq(m, b)))))), D1)
    # D2 Phi is transitive one step at the front; D3 no finite number comes again
    C = lam([x], ph(a, x))
    t = induct(b, c, C, impE(impE(at(T['C2 Phi passes on'], a, a, b), at(T['C1 Phi(m,m)'], a)), assume(ap(F, a, b))), auto([T['C2 Phi passes on']], hered(C)))
    keep('D2 front step', gen([a, b, c], disch([ap(F, a, b), ph(b, c)], t)), al([a, b, c], imp(ap(F, a, b), ph(b, c), ph(a, c))))
    C = lam([x], neg(ex(p, an(ap(F, p, x), ph(x, p)))))
    step = auto([T[k] for k in ('B2 F one-one', 'D2 front step', 'C3 last step', 'C1 Phi(m,m)')], hered(C))
    keep('D3 no return', gen([n], impI(ph(ZERO, n), induct(ZERO, n, C, auto([T['B3 zero first']], ap(C, ZERO)), step))), al([n], imp(ph(ZERO, n), ap(C, n))))
    # E1 beginning, E2 step, E3 the theorem
    def mkF(s, t, P, Q, x, e1, e2, h, l):
        i3 = exI(ex(w, an(ap(Q, w), less(P, Q, w))), x, andI(h, l)); th = andI(e1, andI(e2, i3))
        i2 = exI(ex(Q2, an(eq(s, ap(NUM, P)), eq(t, ap(NUM, Q2)), ex(w, an(ap(Q2, w), less(P, Q2, w))))), Q, th)
        return conv(exI(ex(P2, ex(Q2, an(eq(s, ap(NUM, P2)), eq(t, ap(NUM, Q2)), ex(w, an(ap(Q2, w), less(P2, Q2, w)))))), P, i2), ap(F, s, t))
    nN = lambda s: ap(NUM, N(s))
    e = mkF(ZERO, nN(ZERO), emp, N(ZERO), ZERO, conv(refl(ZERO), eq(ZERO, ap(NUM, emp))), refl(nN(ZERO)), at(T['C1 Phi(m,m)'], ZERO),
            auto([T['C3 last step'], T['B3 zero first']], less(emp, N(ZERO), ZERO)))
    keep('E1 beginning', e, ap(F, ZERO, nN(ZERO)))
    C = lam([x], an(ph(ZERO, x), ap(F, x, nN(x))))
    ha = assume(nf(ap(C, a))); hf = assume(ap(F, a, b)); fin = impE(impE(at(T['C2 Phi passes on'], ZERO, a, b), andE(ha, 1)), hf)
    e1 = impE(impE(at(T['B1 F one-valued'], a, b, nN(a)), hf), andE(ha, 2))
    l = auto([at(T['D1 series one longer'], a, b), at(T['D3 no return'], b), fin, hf], less(N(a), N(b), b))
    s = andI(fin, mkF(b, nN(b), N(a), N(b), b, e1, refl(nN(b)), at(T['C1 Phi(m,m)'], b), l))
    A = an(ap(C, a), ap(F, a, b)); g = assume(A); s = impE(impE(disch([ap(C, a), ap(F, a, b)], s), andE(g, 1)), andE(g, 2))
    keep('E2 step', gen([a, b], impI(A, s)), hered(C))
    t = andE(induct(ZERO, n, C, andI(at(T['C1 Phi(m,m)'], ZERO), T['E1 beginning']), T['E2 step']), 2)
    t = subst(impE(auto([], imp(eq(a, nN(n)), eq(nN(n), a))), assume(eq(a, nN(n)))), lam([x], ap(F, n, x)), t)
    keep('E3 THEOREM', gen([n, a], disch([ph(ZERO, n), eq(a, nN(n))], t)), THEOREM)
    # G1 exactly one next number, itself finite and new
    f = at(T['E3 THEOREM'], n, nN(n)); f = impE(impE(f, assume(ph(ZERO, n))), refl(nN(n)))
    G = an(ap(F, n, a), ph(ZERO, a), neg(ph(a, n)), al([b], imp(ap(F, n, b), eq(b, a))))
    g = auto([f, assume(ph(ZERO, n))] + [T[k] for k in ('B1 F one-valued', 'C2 Phi passes on')] + [at(T['D3 no return'], nN(n))],
             nf(('app', lam([a], G), nN(n))))
    keep('G1 next number', gen([n], impI(ph(ZERO, n), exI(ex(a, G), nN(n), g))), al([n], imp(ph(ZERO, n), ex(a, G))))
THEOREM = al([n, a], imp(ap(PHI, ZERO, n), eq(a, ap(NUM, N(n))), ap(F, n, a)))
if __name__ == '__main__':
    import time; t0 = time.time()
    try: build()
    finally:
        for k in T: print(k, INFO[k], sorted(T[k].ax))
        print(round(time.time() - t0, 1), 's')
