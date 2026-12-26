"""Fractions (107 r15-r18) and cuts (r19): the laws, derived from arith.py by the rules of kernel.py."""
from arith import *
m, p, q, r, s, u, v = 'mpqrsuv'
one = S(Z); two = S(one); three = S(two)
def L(m, n, p, q): return lt(mul(q, m), mul(p, n))     # (m,n) < (p,q)       r16, r17
def E(m, n, p, q): return eq(mul(q, m), mul(p, n))     # (m,n) equivalent (p,q)  r18
allnz = nz(m, n, p, q); six = nz(m, n, p, q, r, s)
put('F1 (m,n)~(m,n)', show_all('m n', [], lambda: taut(E(m, n, m, n))))
put('F2 ~ symmetric', show_all('m n p q', [E(m, n, p, q)], lambda h: taut(E(p, q, m, n), h)))
# the common pattern of the four transitive laws: multiply by q, by s and n, cancel q
def trans(R1, R2, R3):
    def pf(z, h, k):
        A, B, C = mul(q, mul(s, m)), mul(mul(s, p), n), mul(q, mul(r, n))
        facts = [z, h, k, inst(eqm, mul(q, m), mul(p, n), s), inst(ltm, mul(q, m), mul(p, n), s),
                 inst(eqm, mul(s, p), mul(r, q), n), inst(ltm, mul(s, p), mul(r, q), n)]
        rel = eq if R3 is E else lt
        mid = [taut((eq if R1 is E else lt)(A, B), *facts), taut((eq if R2 is E else lt)(B, C), *facts)]
        if R1 is E and R2 is E: g = cc(eq(A, C), *mid)
        elif R1 is E: g = repl(B, A, lambda w: lt(w, C), mid[1], mid[0])
        elif R2 is E: g = repl(B, C, lambda w: lt(A, w), mid[0], mid[1])
        else: g = taut(lt(A, C), *mid, inst(tr, A, B, C))
        return taut(R3(m, n, r, s), z, g, inst(eqd if R3 is E else ltd, mul(s, m), mul(r, n), q))
    return show_all('m n p q r s', [six, R1(m, n, p, q), R2(p, q, r, s)], pf)
# equals for equals in x<y, from trichotomy and transitivity through differences
eqlt = put('a=b & b<c -> a<c', show_all('a b c', [eq(a, b), lt(b, c)], lambda h, k: diff(k, 'd', lambda w: by(a, c, d, cc(eq(c, add(a, S(d))), h, w)))))
lteq = put('a<b & b=c -> a<c', show_all('a b c', [lt(a, b), eq(b, c)], lambda h, k: diff(h, 'd', lambda w: by(a, c, d, cc(eq(c, add(a, S(d))), k, w)))))
def repl(B, X, f, th, e_):
    g = f(X)
    if g[1] == X: return taut(g, th, e_, inst(eqlt, X, B, g[2]))
    return taut(g, th, e_, inst(lteq, g[1], B, X))
FEE = put('F3 ~ transitive', trans(E, E, E))
FLL = put('F4 < transitive', trans(L, L, L))
FEL = put('F5 x~y & y<z -> x<z', trans(E, L, L))
FLE = put('F6 x<y & y~z -> x<z', trans(L, E, L))
FT = put('F7 exactly one of x<y, x~y, y<x', show_all('m n p q', [], lambda: taut(
    And(Or(L(m, n, p, q), E(m, n, p, q), L(p, q, m, n)), Not(And(L(m, n, p, q), E(m, n, p, q))), Not(And(L(m, n, p, q), L(p, q, m, n))),
        Not(And(E(m, n, p, q), L(p, q, m, n)))),
    inst(tri, mul(q, m), mul(p, n)), inst(O2, mul(q, m), mul(p, n)), inst(O2, mul(p, n), mul(q, m)), asym(mul(q, m), mul(p, n)))))
FD = put('F8 the mediant lies between', show_all('m n p q', [L(m, n, p, q)], lambda h: taut(
    And(L(m, n, add(m, p), add(n, q)), L(add(m, p), add(n, q), p, q)), h)))
def nzsum(x, y):                                       # x != 0 -> x+y != 0
    return split(Imp(nz(x), nz(add(x, y))), x, lambda k: taut(Imp(nz(x), nz(add(x, y))), k),
        lambda k: taut(Imp(nz(x), nz(add(x, y))), disch(eq(add(x, y), Z),
            taut(F, tz(cc(eq(add(S('e'), y), Z), k, hyp(eq(add(x, y), Z))), y)))))
def tz(h, y):                                          # Se+y = 0 is impossible
    return taut(F, taut(eq(S(add('e', y)), Z), taut(eq(add(S('e'), y), Z), h)), inst(X0, add('e', y)))
nzs = put('a!=0 -> a+b!=0', gen(a, gen(b, nzsum(a, b))))
def pmul(x, y): return taut(Imp(nz(x, y), lt(Z, mul(x, y))), inst(ltm, Z, y, x), inst(tri, Z, y))
nzm = put('a!=0 & b!=0 -> a.b!=0', show_all('a b', [nz(a, b)], lambda h: taut(nz(mul(a, b)), h, pmul(a, b), inst(O2, Z, mul(a, b)))))
FU = put('F9 no greatest fraction', show_all('m n', [nz(m, n)], lambda h: taut(And(nz(add(m, m), n), L(m, n, add(m, m), n)), h, inst(nzs, m, m), pmul(m, n))))
FO = put('F10 no least fraction', show_all('m n', [nz(m, n)], lambda h: taut(And(nz(m, add(n, n)), L(m, add(n, n), m, n)), h, inst(nzs, n, n), pmul(m, n))))
FA = put('F11 below a whole number (Archimedes)', show_all('m n', [nz(m, n)], lambda h: split(L(m, n, S(m), one), n, lambda k: taut(L(m, n, S(m), one), h, k),
    lambda k: by(mul(one, m), mul(S(m), n), mul(S(m), e), cc(eq(mul(S(m), n), add(mul(one, m), S(mul(S(m), e)))), k, ring(mul(S(m), S(e)), add(mul(one, m), S(mul(S(m), e)))))))))
FN = put('F12 numbers among the fractions', show_all('m p', [], lambda: taut(And(Iff(L(m, one, p, one), lt(m, p)), Iff(E(m, one, p, one), eq(m, p))))))
def sm(m, n, p, q): return add(mul(q, m), mul(p, n)), mul(n, q)    # sum      [reader's: the page has only "usw."]
def pr(m, n, p, q): return mul(m, p), mul(n, q)                    # product  [reader's]
def cong(op, R, rel, law):
    def pf(z, h):
        return taut(R(*op(m, n, p, q), *op(r, s, p, q)), z, h, inst(law, mul(s, m), mul(r, n), mul(q, q)), inst(nzm, q, q), inst(law, mul(s, m), mul(r, n), mul(p, q)), inst(nzm, p, q))
    return show_all('m n p q r s', [six, R(m, n, r, s)], pf)
put('F13 x~z -> x+y~z+y', cong(sm, E, eq, eqm)); put('F14 x<z -> x+y<z+y', cong(sm, L, lt, ltm))
put('F15 x~z -> x.y~z.y', cong(pr, E, eq, eqm)); put('F16 x<z -> x.y<z.y', cong(pr, L, lt, ltm))
put('F17 0 admitted: ~ not transitive', taut(And(E(one, one, Z, Z), E(Z, Z, two, one), Not(E(one, one, two, one)))))
# ---- cuts.  C is a set of pairs: a function from two terms to a formula
def dom(C): return All('m n', Imp(C(m, n), nz(m, n)))
def k1(C): return Ex('m n', C(m, n))
def k2(C): return Ex('m n', And(nz(m, n), Not(C(m, n))))
def k3(C): return All('m n p q', Imp(C(p, q), nz(m, n), L(m, n, p, q), C(m, n)))
def k4(C): return All('m n', Imp(C(m, n), Ex('p q', And(C(p, q), L(m, n, p, q)))))
def Cut(C): return And(dom(C), k1(C), k2(C), k3(C), k4(C))
def part(t, f): return taut(f, t)
C = lambda x, y: P('C', x, y)
DD = lambda x, y: P('D', x, y)
def up(X, x, y): return Ex('g h', And(X('g', 'h'), L(x, y, 'g', 'h')))     # some member of X lies above (x,y)
def incl(X, Y): return All('m n', Imp(X(m, n), Y(m, n)))
def resp(X, hX):
    def pf(z, g, h):
        w = taut(up(X, p, q), inst(part(hX, k4(X)), p, q), g)
        return choose(w, 'r s', lambda y: taut(X(m, n), z, g, h, y, inst(part(hX, dom(X)), r, s), inst(part(hX, dom(X)), p, q),
            inst(FEL, m, n, p, q, r, s), inst(part(hX, k3(X)), m, n, r, s)))
    return show_all('m n p q', [nz(m, n), X(p, q), E(m, n, p, q)], pf)
hC, hD = hyp(Cut(C)), hyp(Cut(DD))
put('C1 a cut holds equivalent fractions together', disch(Cut(C), resp(C, hC)))
# C2: of two cuts one contains the other
def comp(no):
    """from (p,q) in C, not in D: D is part of C"""
    def pf(h):
        return taut(C(m, n), h, no, inst(part(hC, dom(C)), p, q), inst(part(hD, dom(DD)), m, n), inst(FT, m, n, p, q),
                    inst(part(hC, k3(C)), m, n, p, q), inst(part(hD, k3(DD)), p, q, m, n), inst(resp(DD, hD), p, q, m, n),
                    taut(Imp(E(m, n, p, q), E(p, q, m, n))))
    return show_all('m n', [DD(m, n)], pf)
def em(vs, A):
    """All vs A, or Ex vs not A"""
    ex = Ex(vs, Not(A)); us = vs.split()
    al = taut(A, hyp(Not(ex)), disch(Not(A), wit(ex, us, hyp(Not(A)))))
    for w in reversed(us): al = gen(w, al)
    return taut(Or(All(vs, A), ex), disch(Not(ex), al))
ar = Imp(C(p, q), DD(p, q)); goal = Or(incl(C, DD), incl(DD, C))
C2 = taut(goal, em('p q', ar), disch(Ex('p q', Not(ar)), choose(hyp(Ex('p q', Not(ar))), 'p q', lambda h: taut(goal, comp(taut(And(C(p, q), Not(DD(p, q))), h))))))
put('C2 two cuts: one contains the other', disch(Cut(C), disch(Cut(DD), C2)))
# C3: the fractions below (u,v) are a cut; C4: this keeps the order
def Pr(x, y): return lambda a_, b_: And(nz(a_, b_), L(a_, b_, x, y))
def cut_intro(X, extra, w1, t1, w2, t2, t3, t4):
    """collect the five clauses"""
    return taut(Cut(X), show_all('m n', [X(m, n)], lambda h: taut(nz(m, n), h)), wit(k1(X), w1, *t1), wit(k2(X), w2, *t2),
                show_all('m n p q', [X(p, q), nz(m, n), L(m, n, p, q)], t3), show_all('m n', [X(m, n)], t4), *extra)
B = Pr(u, v); z = hyp(nz(u, v))
put('C3 the fractions below a fraction are a cut', show_all('u v', [nz(u, v)], lambda z: cut_intro(B, [], [u, add(v, v)], [z, inst(FO, u, v)], [u, v], [z],
    lambda h, g, k: taut(B(m, n), h, g, k, z, inst(FLL, m, n, p, q, u, v)),
    lambda h: wit(up(B, m, n), [add(m, u), add(n, v)], h, z, inst(FD, m, n, u, v), inst(nzs, m, u), inst(nzs, n, v)))))
A2 = Pr(r, s); four = nz(u, v, r, s)
put('C4 (u,v)<=(r,s) iff the cut of the first is part of the cut of the second', show_all('u v r s', [four], lambda z: taut(
    Iff(Or(L(u, v, r, s), E(u, v, r, s)), incl(B, A2)),
    disch(Or(L(u, v, r, s), E(u, v, r, s)), show_all('m n', [B(m, n)], lambda h: taut(A2(m, n), z, h, hyp(Or(L(u, v, r, s), E(u, v, r, s))),
        inst(FLL, m, n, u, v, r, s), inst(FLE, m, n, u, v, r, s)))),
    disch(incl(B, A2), taut(Or(L(u, v, r, s), E(u, v, r, s)), z, inst(hyp(incl(B, A2)), r, s), inst(FT, u, v, r, s))))))
# C5: a family of cuts K_i (i in I), not empty, all part of one cut D: the union is a cut, and the least one
K = lambda i: (lambda x, y: P('K', i, x, y))
U = lambda x, y: Ex('i', And(P('I', 'i'), P('K', 'i', x, y)))
H1 = Ex('i', P('I', 'i')); H2 = All('i', Imp(P('I', 'i'), Cut(K('i')))); H4 = All('i m n', Imp(P('I', 'i'), P('K', 'i', m, n), DD(m, n)))
h1, h2, h4 = hyp(H1), hyp(H2), hyp(H4)
def member(h, goal, fn):
    """h: (x,y) in the union; fn gets the cut that holds it"""
    return choose(h, 'i', lambda w: taut(goal, fn(w, taut(Cut(K('i')), w, inst(h2, 'i')))))
u0 = show_all('m n', [U(m, n)], lambda h: member(h, nz(m, n), lambda w, k: taut(nz(m, n), w, inst(part(k, dom(K('i'))), m, n))))
u1 = choose(h1, 'i', lambda w: choose(part(taut(Cut(K('i')), w, inst(h2, 'i')), k1(K('i'))), 'm n', lambda g: wit(k1(U), [m, n], wit(U(m, n), ['i'], w, g))))
u2 = choose(part(hD, k2(DD)), 'm n', lambda g: wit(k2(U), [m, n], g, disch(U(m, n), choose(hyp(U(m, n)), 'i', lambda w: taut(F, g, w, inst(h4, 'i', m, n))))))
u3 = show_all('m n p q', [U(p, q), nz(m, n), L(m, n, p, q)], lambda h, z, l: member(h, U(m, n), lambda w, k: wit(U(m, n), ['i'], w, z, l, inst(part(k, k3(K('i'))), m, n, p, q))))
u4 = show_all('m n', [U(m, n)], lambda h: member(h, up(U, m, n), lambda w, k: choose(taut(up(K('i'), m, n), w, inst(part(k, k4(K('i'))), m, n)), 'g h',
        lambda y: wit(up(U, m, n), ['g', 'h'], y, wit(U('g', 'h'), ['i'], w, y)))))
EE = lambda x, y: P('E', x, y)
ub = All('i m n', Imp(P('I', 'i'), P('K', 'i', m, n), EE(m, n)))
least = disch(ub, show_all('m n', [U(m, n)], lambda h: choose(h, 'i', lambda w: taut(EE(m, n), w, inst(hyp(ub), 'i', m, n)))))
upper = show_all('i m n', [P('I', 'i'), P('K', 'i', m, n)], lambda h, g: wit(U(m, n), ['i'], h, g))
put('C5 for families numbered by numbers: bounded, so the union is the least upper bound', disch(H1, disch(H2, disch(H4, disch(Cut(DD),
    taut(And(Cut(U), upper.c, least.c), u0, u1, u2, u3, u4, upper, least))))))
# C6: none of the four properties follows from the others
def but(X, i):
    k = [k1(X), k2(X), k3(X), k4(X)]; k[i] = Not(k[i]); return And(dom(X), *k)
N0 = lambda x, y: F
one2 = Pr(one, one)
put('C6a not empty: the empty set', taut(but(N0, 0), show_all('m n', [F], lambda h: taut(nz(m, n), h)), disch(k1(N0), choose(hyp(k1(N0)), 'm n', lambda h: h)),
    wit(k2(N0), [one, one]), show_all('m n p q', [F, nz(m, n), L(m, n, p, q)], lambda h, *_: taut(F, h)), show_all('m n', [F], lambda h: taut(up(N0, m, n), h))))
N1 = lambda x, y: nz(x, y)
put('C6b not all: the set of all fractions', taut(but(N1, 1), show_all('m n', [nz(m, n)], lambda h: h), wit(k1(N1), [one, one]),
    disch(k2(N1), choose(hyp(k2(N1)), 'm n', lambda h: taut(F, h))), show_all('m n p q', [nz(p, q), nz(m, n), L(m, n, p, q)], lambda g, h, l: h),
    show_all('m n', [nz(m, n)], lambda h: wit(up(N1, m, n), [add(m, m), n], h, inst(FU, m, n)))))
N2 = lambda x, y: And(nz(x, y), L(one, one, x, y), L(x, y, two, one))
put('C6c downward closed: the fractions between 1 and 2', taut(but(N2, 2), show_all('m n', [N2(m, n)], lambda h: taut(nz(m, n), h)), wit(k1(N2), [three, two]),
    wit(k2(N2), [one, one]), disch(k3(N2), taut(F, inst(hyp(k3(N2)), one, one, three, two))),
    show_all('m n', [N2(m, n)], lambda h: wit(up(N2, m, n), [add(m, two), add(n, one)], h, inst(FD, m, n, two, one), inst(nzs, m, two), inst(nzs, n, one),
        inst(tr, n, m, add(m, one))))))
N3 = lambda x, y: And(nz(x, y), Not(L(one, one, x, y)))
put('C6d no greatest: the fractions up to 1', taut(but(N3, 3), show_all('m n', [N3(m, n)], lambda h: taut(nz(m, n), h)), wit(k1(N3), [one, one]), wit(k2(N3), [two, one]),
    show_all('m n p q', [N3(p, q), nz(m, n), L(m, n, p, q)], lambda h, z, l: taut(N3(m, n), h, z, l, inst(FLL, one, one, m, n, p, q))),
    disch(k4(N3), choose(taut(up(N3, one, one), inst(hyp(k4(N3)), one, one)), 'g h', lambda h: taut(F, h)))))
