"""The laws of numbers from the equations of page 107 (r03-r13)."""
from kernel import *
TH = {}
def put(n, t, stmt=None):
    need(not t.H and not fv(t.c), n + ": open"); need(stmt is None or t.c == stmt, n + ": other statement"); TH[n] = t; return t
a, b, c, d, e, n = 'abcden'
X0 = put('S a != 0', axiom('S a != 0 (page 104)', All('a', Not(eq(S(a), Z)))))
X1 = put('S injective', axiom('S injective (page 104)', All('a b', Imp(eq(S(a), S(b)), eq(a, b)))))
A0 = put('a+0', axiom('a+0 = a (r03)', All('a', eq(add(a, Z), a))))
A1 = put('a+Sn', axiom('a+Sn = S(a+n) (r03)', All('a n', eq(add(a, S(n)), S(add(a, n))))))
M0 = put('a.0', axiom('b.0 = 0 (r08)', All('a', eq(mul(a, Z), Z))))
M1 = put('a.Sn', axiom('b.Sn = b.n+b (r07)', All('a n', eq(mul(a, S(n)), add(mul(a, n), a)))))
O0 = put('le0', axiom('a<=0 iff a=0 (Z(0)={0}, r12)', All('a', Iff(le(a, Z), eq(a, Z)))))
O1 = put('leS', axiom('a<=Sb iff a<=b or a=Sb (Z(Sb)=Z(b)+{Sb}, r12)', All('a b', Iff(le(a, S(b)), Or(le(a, b), eq(a, S(b)))))))
O2 = put('lt', axiom('a<b iff a<=b & a!=b (r13)', All('a b', Iff(lt(a, b), And(le(a, b), Not(eq(a, b)))))))
def I(x, A, base, step): return induct(x, A, cc(sub(A, x, Z), *base), cc(sub(A, x, S(x)), hyp(A), *step))
# laws of the semiring, by induction
z1 = put('0+n', I(n, eq(add(Z, n), n), [inst(A0, Z)], [inst(A1, Z, n)]))
t = I(n, eq(add(S(a), n), S(add(a, n))), [inst(A0, S(a)), inst(A0, a)], [inst(A1, S(a), n), inst(A1, a, n)])
z2 = put('Sa+n', gen(a, t))
t = I(b, eq(add(a, b), add(b, a)), [inst(A0, a), inst(z1, a)], [inst(A1, a, b), inst(z2, b, a)])
CA = put('a+b=b+a', gen(a, t))
t = I(c, eq(add(add(a, b), c), add(a, add(b, c))), [inst(A0, add(a, b)), inst(A0, b)],
      [inst(A1, add(a, b), c), inst(A1, b, c), inst(A1, a, add(b, c))])
AA = put('(a+b)+c=a+(b+c)', gen(a, gen(b, t)))
z3 = put('0.n', I(n, eq(mul(Z, n), Z), [inst(M0, Z)], [inst(M1, Z, n), inst(A0, mul(Z, n))]))
an = mul(a, n)
t = I(n, eq(mul(S(a), n), add(an, n)), [inst(M0, S(a)), inst(M0, a), inst(A0, Z)],
      [inst(M1, S(a), n), inst(M1, a, n), inst(A1, add(an, n), a), inst(A1, add(an, a), n), inst(AA, an, n, a),
       inst(AA, an, a, n), inst(CA, a, n)])
z4 = put('Sa.n', gen(a, t))
t = I(b, eq(mul(a, b), mul(b, a)), [inst(M0, a), inst(z3, a)], [inst(M1, a, b), inst(z4, b, a)])
CM = put('a.b=b.a', gen(a, t))
t = I(c, eq(mul(a, add(b, c)), add(mul(a, b), mul(a, c))), [inst(A0, b), inst(M0, a), inst(A0, mul(a, b))],
      [inst(A1, b, c), inst(M1, a, add(b, c)), inst(M1, a, c), inst(AA, mul(a, b), mul(a, c), a)])
D = put('a.(b+c)', gen(a, gen(b, t)))
t = I(c, eq(mul(mul(a, b), c), mul(a, mul(b, c))), [inst(M0, mul(a, b)), inst(M0, b), inst(M0, a)],
      [inst(M1, mul(a, b), c), inst(M1, b, c), inst(D, a, mul(b, c), b)])
AM = put('(a.b).c=a.(b.c)', gen(a, gen(b, t)))
enable_ring([A0, A1, M0, M1, CA, AA, CM, AM, D])
# order: from the membership equations to the difference
cs = Or(eq(d, Z), Ex('e', eq(d, S(e))))
CS = put('0 or successor', induct(d, cs, taut(sub(cs, d, Z)), taut(sub(cs, d, S(d)), wit(Ex('e', eq(S(d), S(e))), [d]))))
def split(goal, u, f0, f1):
    """cases u = 0, u = S e"""
    return cases(goal, eq(u, Z), Ex('e', eq(u, S(e))), inst(CS, u), f0, lambda h: choose(h, 'e', f1))
def dif(x, y): return Ex('d', eq(y, add(x, d)))
def sdif(x, y): return Ex('d', eq(y, add(x, S(d))))
q = Imp(eq(add(a, c), add(b, c)), eq(a, b))
t = induct(c, q, taut(sub(q, c, Z)), taut(sub(q, c, S(c)), hyp(q), inst(X1, add(a, c), add(b, c))))
addc = gen(a, gen(b, t))
eqc = put('a+c=b+c iff a=b', show_all('a b c', [], lambda: taut(Iff(eq(add(a, c), add(b, c)), eq(a, b)),
      inst(addc, a, b, c), disch(eq(a, b), cc(eq(add(a, c), add(b, c)), hyp(eq(a, b)))))), CANCEL[0])
q = Iff(le(a, b), dif(a, b))
bs = taut(sub(q, b, Z), inst(O0, a), disch(eq(a, Z), wit(dif(a, Z), [Z], hyp(eq(a, Z)))),
     disch(dif(a, Z), choose(hyp(dif(a, Z)), 'd', lambda h: split(eq(a, Z), d,
        lambda k: taut(eq(a, Z), cc(eq(Z, add(a, Z)), h, k)),
        lambda k: taut(eq(a, Z), cc(eq(Z, add(a, S(e))), h, k), ring(add(a, S(e)), S(add(a, e))),
                       inst(X0, add(a, e)))))))
dS = dif(a, S(b))
s1 = disch(dif(a, b), choose(hyp(dif(a, b)), 'd', lambda h: wit(dS, [S(d)], cc(eq(S(b), S(add(a, d))), h))))
s2 = disch(eq(a, S(b)), wit(dS, [Z], hyp(eq(a, S(b)))))
s3 = disch(dS, choose(hyp(dS), 'd', lambda h: split(Or(dif(a, b), eq(a, S(b))), d,
        lambda k: taut(Or(dif(a, b), eq(a, S(b))), cc(eq(S(b), add(a, Z)), h, k)),
        lambda k: taut(Or(dif(a, b), eq(a, S(b))), wit(dif(a, b), [e], cc(eq(S(b), add(a, S(e))), h, k), inst(X1, b, add(a, e)))))))
LE = put('a<=b iff b=a+d for some d', gen(a, induct(b, q, bs, taut(sub(q, b, S(b)), hyp(q), inst(O1, a, b), s1, s2, s3))))
# a = a+Sd is impossible
nd = show_all('a d', [], lambda: taut(Not(eq(a, add(a, S(d)))), inst(X0, d), inst(addc, Z, S(d), a)))
sd = sdif(a, b)
r1 = disch(And(dif(a, b), Not(eq(a, b))), choose(taut(dif(a, b), hyp(And(dif(a, b), Not(eq(a, b))))), 'd', lambda h:
     split(sd, d, lambda k: taut(sd, hyp(And(dif(a, b), Not(eq(a, b)))), cc(eq(b, add(a, Z)), h, k)),
           lambda k: wit(sd, [e], cc(eq(b, add(a, S(e))), h, k)))))
r2 = disch(sd, choose(hyp(sd), 'd', lambda h: taut(And(dif(a, b), Not(eq(a, b))), wit(dif(a, b), [S(d)], h),
     inst(nd, a, d), disch(eq(a, b), cc(eq(a, add(a, S(d))), hyp(eq(a, b)), h)))))
LT = put('a<b iff b=a+Sd for some d', gen(a, gen(b, taut(Iff(lt(a, b), sd), inst(O2, a, b), inst(LE, a, b), r1, r2))))
def by(x, y, dd, *ths):
    """x<y with the difference S dd"""
    return taut(lt(x, y), inst(LT, x, y), wit(sdif(x, y), [dd], *ths))
def diff(h, v, fn):
    """from h: x<y take v with y = x+Sv"""
    x, y = h.c[1], h.c[2]; return choose(taut(sdif(x, y), h, inst(LT, x, y)), v, fn)
irr = put('not a<a', show_all('a', [], lambda: taut(Not(lt(a, a)), inst(O2, a, a))))
tr = put('a<b & b<c -> a<c', show_all('a b c', [lt(a, b), lt(b, c)], lambda h, k: diff(h, 'd', lambda u: diff(k, 'e', lambda v:
     by(a, c, add(d, S(e)), cc(eq(c, add(add(a, S(d)), S(e))), u, v))))))
q = Or(dif(a, b), sdif(b, a)); qS = sub(q, b, S(b))
bs = split(sub(q, b, Z), a, lambda k: taut(sub(q, b, Z), wit(dif(a, Z), [Z], k)),
           lambda k: taut(sub(q, b, Z), wit(sdif(Z, a), [e], k)))
st = cases(qS, dif(a, b), sdif(b, a), hyp(q), lambda h: choose(h, 'd', lambda u: taut(qS, wit(dS, [S(d)], cc(eq(S(b), S(add(a, d))), u)))),
     lambda h: choose(h, 'd', lambda u: split(qS, d, lambda k: taut(qS, wit(dS, [Z], cc(eq(a, add(b, S(Z))), u, k))),
        lambda k: taut(qS, wit(sdif(S(b), a), [e], cc(eq(a, add(b, S(S(e)))), u, k))))))
tq = gen(a, induct(b, q, bs, st))
tri = put('a<b or a=b or b<a', show_all('a b', [], lambda: taut(Or(lt(a, b), eq(a, b), lt(b, a)), inst(tq, a, b), inst(LE, a, b), inst(O2, a, b), inst(LT, b, a))))
m1 = disch(lt(a, b), diff(hyp(lt(a, b)), 'd', lambda u: by(add(a, c), add(b, c), d, cc(eq(add(b, c), add(add(a, S(d)), c)), u))))
m2 = disch(lt(add(a, c), add(b, c)), diff(hyp(lt(add(a, c), add(b, c))), 'd', lambda u: by(a, b, d, u, inst(addc, b, add(a, S(d)), c))))
ltc = put('a+c<b+c iff a<b', gen(a, gen(b, gen(c, taut(Iff(lt(add(a, c), add(b, c)), lt(a, b)), m1, m2)))))
pos = put('0<Sa', show_all('a', [], lambda: by(Z, S(a), a)))
n0 = put('not a<0', show_all('a', [lt(a, Z)], lambda h: diff(h, 'd', lambda u: taut(F, u, inst(X0, add(a, d))))))
enable_cancel([eqc, ltc, X0, pos, n0])
def nz(*x): return And(*[Not(eq(y, Z)) for y in x])
eqm = put('a=b -> c.a=c.b', show_all('a b c', [eq(a, b)], lambda h: cc(eq(mul(c, a), mul(c, b)), h)))
ltm = put('c!=0 & a<b -> c.a<c.b', show_all('a b c', [nz(c), lt(a, b)], lambda h, k: diff(k, 'd', lambda u: split(lt(mul(c, a), mul(c, b)), c,
      lambda w: taut(lt(mul(c, a), mul(c, b)), h, w),
      lambda w: by(mul(c, a), mul(c, b), add(mul(e, d), add(e, d)), cc(eq(mul(c, b), add(mul(c, a), S(add(mul(e, d), add(e, d))))),
                   u, w, ring(mul(S(e), add(a, S(d))), add(mul(S(e), a), S(add(mul(e, d), add(e, d)))))))))))
def asym(x, y): return taut(Not(And(lt(x, y), lt(y, x))), inst(tr, x, y, x), inst(irr, x))
ltd = put('c!=0 & c.a<c.b -> a<b', show_all('a b c', [nz(c), lt(mul(c, a), mul(c, b))], lambda h, k: taut(lt(a, b), h, k, inst(tri, a, b),
      inst(ltm, b, a, c), inst(eqm, a, b, c), asym(mul(c, a), mul(c, b)), inst(O2, mul(c, a), mul(c, b)))))
eqd = put('c!=0 & c.a=c.b -> a=b', show_all('a b c', [nz(c), eq(mul(c, a), mul(c, b))], lambda h, k: taut(eq(a, b), h, k, inst(tri, a, b),
      inst(ltm, a, b, c), inst(ltm, b, a, c), inst(O2, mul(c, a), mul(c, b)), inst(O2, mul(c, b), mul(c, a)))))
