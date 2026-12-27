import itertools, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nd import *

N = [0]


def check(text, fn):
    N[0] += 1
    try:
        ok = bool(fn())
    except Exception as e:
        ok = False
        text += " [" + type(e).__name__ + " " + str(e) + "]"
    print("K%02d %s %s" % (N[0], "PASS" if ok else "FAIL", text))


def closed(th, goal):
    return not th.h and th.c == goal


# ---------------- same extension (page 52 r03)
Px, Qx = P('P', 'x'), P('Q', 'x')
L = All('x', And(Imp(Px, Qx), Imp(Qx, Px)))
R = All('x', Iff(Px, Qx))


def same():
    h = allE(assume(L), 'a')
    d1 = impI(L, allI('x', 'a', iffI(andL(h), andR(h))))
    k = allE(assume(R), 'a')
    d2 = impI(R, allI('x', 'a', andI(iffL(k), iffR(k))))
    return closed(iffI(d1, d2), Iff(L, R))


check("page formula (x){(P->Q)&(Q->P)} <-> (x)(P<->Q), derivation", same)


# ---------------- one-ness (page 52 r06)
def Pt(t): return P('P', t)


A = Ex('x', And(Pt('x'), All('y', Imp(Pt('y'), Eq('x', 'y')))))
U = All('x', All('y', Imp(And(Pt('x'), Pt('y')), Eq('x', 'y'))))
B = And(Ex('x', Pt('x')), U)
C = Ex('x', All('y', Iff(Pt('y'), Eq('y', 'x'))))


def ab():
    body = And(Pt('a'), All('y', Imp(Pt('y'), Eq('a', 'y'))))
    h = assume(body)
    ex = exI(Ex('x', Pt('x')), 'a', andL(h))
    both = assume(And(Pt('b'), Pt('c')))
    ab_ = mp(allE(andR(h), 'b'), andL(both))
    ac_ = mp(allE(andR(h), 'c'), andR(both))
    bc = trans(sym(ab_), ac_)
    un = allI('x', 'b', allI('y', 'c', impI(And(Pt('b'), Pt('c')), bc)))
    return impI(A, exE(assume(A), 'a', andI(ex, un)))


def bc_():
    pa = assume(Pt('a'))
    u = andR(assume(B))
    # P b -> b = a
    hb = assume(Pt('b'))
    f = impI(Pt('b'), mp(allE(allE(u, 'b'), 'a'), andI(hb, pa)))
    # b = a -> P b
    e = assume(Eq('b', 'a'))
    g = impI(Eq('b', 'a'), rewrite(sym(e), 'w', Pt('w'), pa))
    body = allI('y', 'b', iffI(f, g))
    goal = exI(C, 'a', body)
    return impI(B, exE(andL(assume(B)), 'a', goal))


def ca():
    body = All('y', Iff(Pt('y'), Eq('y', 'a')))
    h = assume(body)
    pa = mp(iffR(allE(h, 'a')), refl('a'))
    hb = assume(Pt('b'))
    eqba = mp(iffL(allE(h, 'b')), hb)
    un = allI('y', 'b', impI(Pt('b'), sym(eqba)))
    return impI(C, exE(assume(C), 'a', exI(A, 'a', andI(pa, un))))


check("page formula of one-ness -> existence and uniqueness, derivation", lambda: closed(ab(), Imp(A, B)))
check("existence and uniqueness -> extension is one thing {a}, derivation", lambda: closed(bc_(), Imp(B, C)))
check("extension is one thing -> page formula, derivation", lambda: closed(ca(), Imp(C, A)))


# ---------------- two-ness (exercise, page 52 r07)
def body_D(a, b):
    return And(And(And(Not(Eq(a, b)), Pt(a)), Pt(b)), All('z', Imp(Pt('z'), Or(Eq(a, 'z'), Eq(b, 'z')))))


def body_E(a, b):
    return And(Not(Eq(a, b)), All('z', Iff(Pt('z'), Or(Eq('z', a), Eq('z', b)))))


D = Ex('x', Ex('y', body_D('x', 'y')))
E = Ex('x', Ex('y', body_E('x', 'y')))


def de():
    h = assume(body_D('a', 'b'))
    ne = andL(andL(andL(h)))
    pa = andR(andL(andL(h)))
    pb = andR(andL(h))
    cov = andR(h)
    goal_or = Or(Eq('c', 'a'), Eq('c', 'b'))
    pc = assume(Pt('c'))
    d = mp(allE(cov, 'c'), pc)
    l = orI1(sym(assume(Eq('a', 'c'))), Eq('c', 'b'))
    r = orI2(Eq('c', 'a'), sym(assume(Eq('b', 'c'))))
    f = impI(Pt('c'), orE(d, l, r))
    l2 = rewrite(sym(assume(Eq('c', 'a'))), 'w', Pt('w'), pa)
    r2 = rewrite(sym(assume(Eq('c', 'b'))), 'w', Pt('w'), pb)
    g = impI(goal_or, orE(assume(goal_or), l2, r2))
    cr = andI(ne, allI('z', 'c', iffI(f, g)))
    inner = exI(Ex('y', body_E('a', 'y')), 'b', cr)
    outer = exI(E, 'a', inner)
    s1 = exE(assume(Ex('y', body_D('a', 'y'))), 'b', outer)
    return impI(D, exE(assume(D), 'a', s1))


def ed():
    h = assume(body_E('a', 'b'))
    ne, cov = andL(h), andR(h)
    pa = mp(iffR(allE(cov, 'a')), orI1(refl('a'), Eq('a', 'b')))
    pb = mp(iffR(allE(cov, 'b')), orI2(Eq('b', 'a'), refl('b')))
    goal_or = Or(Eq('a', 'c'), Eq('b', 'c'))
    d = mp(iffL(allE(cov, 'c')), assume(Pt('c')))
    l = orI1(sym(assume(Eq('c', 'a'))), Eq('b', 'c'))
    r = orI2(Eq('a', 'c'), sym(assume(Eq('c', 'b'))))
    all_ = allI('z', 'c', impI(Pt('c'), orE(d, l, r)))
    cr = andI(andI(andI(ne, pa), pb), all_)
    inner = exI(Ex('y', body_D('a', 'y')), 'b', cr)
    outer = exI(D, 'a', inner)
    s1 = exE(assume(Ex('y', body_E('a', 'y'))), 'b', outer)
    return impI(E, exE(assume(E), 'a', s1))


check("two-ness formula -> extension is two different things, derivation", lambda: closed(de(), Imp(D, E)))
check("extension is two different things -> two-ness formula, derivation", lambda: closed(ed(), Imp(E, D)))


def semantic():
    for n in range(1, 7):
        for bits in itertools.product([0, 1], repeat=n):
            ext = [i for i in range(n) if bits[i]]
            one = any(bits[x] and all(not bits[y] or x == y for y in range(n)) for x in range(n))
            two = any(x != y and bits[x] and bits[y] and all(not bits[z] or z in (x, y) for z in range(n))
                      for x in range(n) for y in range(n))
            if one != (len(ext) == 1) or two != (len(ext) == 2):
                return False
    return True


check("one-ness and two-ness formulas mean exactly 1 and 2 things, all predicates on 1-6 things", semantic)


# ---------------- transitivity of < (page 46 r10, r14)
# Terms: a name, ('s', t), ('+', t, u).  An equation is made only by these rules.
class Q:
    def __init__(self, key, hyps, l, r):
        assert key is Q
        self.h, self.l, self.r = frozenset(hyps), l, r


def q(h, l, r): return Q(Q, h, l, r)
def plus(a, b): return ('+', a, b)
def s(a): return ('s', a)


def names(t):
    return {t} if isinstance(t, str) else set().union(*[names(u) for u in t[1:]])


def tsub(t, v, w):
    if isinstance(t, str): return w if t == v else t
    return (t[0],) + tuple(tsub(u, v, w) for u in t[1:])


def r1(a): return q((), plus(a, '1'), s(a))                      # a+1 = a'
def r2(a, b): return q((), plus(a, s(b)), s(plus(a, b)))         # a+b' = (a+b)'
def qass(l, r): return q({(l, r)}, l, r)
def qsym(e): return q(e.h, e.r, e.l)


def qtr(*es):
    e = es[0]
    for f in es[1:]:
        assert e.r == f.l, "chain"
        e = q(e.h | f.h, e.l, f.r)
    return e


def qs(e): return q(e.h, s(e.l), s(e.r))
def qplus(e, f): return q(e.h | f.h, plus(e.l, f.l), plus(e.r, f.r))
def qrefl(t): return q((), t, t)


def induct(v, l, r, base, step):
    assert (base.l, base.r) == (tsub(l, v, '1'), tsub(r, v, '1'))
    assert (step.l, step.r) == (tsub(l, v, s(v)), tsub(r, v, s(v)))
    rest = step.h - {(l, r)}
    for h in rest | base.h:
        assert v not in names(h[0]) | names(h[1])
    return q(rest | base.h, l, r)


def qinst(e, m):
    """substitution of names in an equation without hypotheses"""
    assert not e.h and not set(m) & set(m.values())
    l, r = e.l, e.r
    for v, w in m.items():
        l, r = tsub(l, v, w), tsub(r, v, w)
    return q((), l, r)


def assoc():
    a, b, c = 'a', 'b', 'c'
    l, r = plus(plus(a, b), c), plus(a, plus(b, c))
    base = qtr(r1(plus(a, b)), qsym(r2(a, b)), qplus(qrefl(a), qsym(r1(b))))
    ih = qass(l, r)
    step = qtr(r2(plus(a, b), c), qs(ih), qsym(r2(a, plus(b, c))), qplus(qrefl(a), qsym(r2(b, c))))
    return induct(c, l, r, base, step)


check("(a+b)+c = a+(b+c) for all numbers, induction from a+1=a', a+b'=(a+b)', derivation",
      lambda: not assoc().h and assoc().l == plus(plus('a', 'b'), 'c') and assoc().r == plus('a', plus('b', 'c')))


def transit():
    y_is = qass('y', plus('x', 'm'))
    z_is = qass('z', plus('y', 'n'))
    asc = assoc()
    asc_i = qinst(asc, {"a": "x", "b": "m", "c": "n"})
    res = qtr(z_is, qplus(y_is, qrefl('n')), asc_i)
    return (res.l, res.r) == ('z', plus('x', plus('m', 'n'))) and res.h == {('y', plus('x', 'm')), ('z', plus('y', 'n'))}


check("y = x+m and z = y+n give z = x+(m+n), hence x<y & y<z -> x<z, derivation", transit)

check("x<y as (Ez)(x+z=y) is the usual less and is transitive, numbers 1-30",
      lambda: all((any(x + k == y for k in range(1, 31)) == (x < y)) for x in range(1, 31) for y in range(1, 31))
      and all(not (x < y and y < z) or x < z for x in range(1, 31) for y in range(1, 31) for z in range(1, 31)))


# ---------------- the need of a sign for 'there is' (page 46 r16-r17)
def exists_not_universal():
    big, smaller = {0: False, 1: True}, {0: False}
    ex = lambda m: any(m.values())
    return ex(big) and not ex(smaller) and set(smaller) <= set(big) and all(big[k] == v for k, v in smaller.items())


check("(Ex)A(x) holds in {0,1}, A={1}, and fails in the part {0}: not preserved under parts", exists_not_universal)


# ---------------- number axioms (page 46 r21)
def no_finite():
    # an injective successor with a number that follows none
    for n in range(1, 8):
        for f in itertools.product(range(n), repeat=n):
            if len(set(f)) == n and any(e not in f for e in range(n)):
                return False
    return True


check("no unique, injective successor with a first number on 1-7 things (all maps)", no_finite)


def two_model():
    succ = {(1, 2), (2, 2)}
    D2 = (1, 2)
    a1 = all(any((x, y) in succ for y in D2) for x in D2)
    a2 = any(all((y, x) not in succ for y in D2) for x in D2)
    return a1 and a2


check("the two formulas of r21 alone have a model of 2 things (1 then 2, 2 then 2)", two_model)
