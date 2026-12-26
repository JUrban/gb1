"""Checks of steps 2.4 and 2.6 as mended.  Each line is made only by what the step cites; results are replayed by the kernel."""
import itertools
from kernel import *
J = lambda a, b: ("nand", a, b); n2 = lambda a: J(a, a); im = lambda a, b: J(a, n2(b)); pi = lambda d: im(d, d)
Sig = lambda a, b, e: J(J(e, b), n2(J(a, e)))
P_ = lambda a, b, c: J(a, J(b, c))

class Steps:
    """Section 2 up to step 5, as the text gives it."""
    def __init__(s, nic, **hyp):
        s.s = System("Nicod", "nand", {"Nic": nic, **hyp})
    def ax(s, a, b, c, d, e):
        t = s.s.ax("Nic", A=a, B=b, C=c, D=d, E=e); assert t.f == J(P_(a, b, c), J(pi(d), Sig(a, b, e))); return t
    def i(s, p, w, d="D"):                         # (i): X/(Y/Z) gives (W/Y)/((X/W)/(X/W))
        _, x, (_, y, z) = p.f; r = s.s.mp(s.ax(x, y, z, d, w), p); assert r.f == J(J(w, y), n2(J(x, w))); return r
    def ii(s, p, d="D"):                           # (ii): V/(P/W) gives (W/pi(d))/V, P = a/(b/c)
        _, v, (_, p0, w) = p.f; _, a, (_, b, c) = p0
        t = s.i(s.ax(a, b, c, d, "E"), w); r = s.s.mp(s.i(t, v), p); assert r.f == J(J(w, pi(d)), v); return r
    def three(s, a, b, c, d, e):                   # 3: (Sigma/pi(d))/(a/(b/c))
        r = s.ii(s.ax(a, b, c, "H", e), d); assert r.f == J(J(Sig(a, b, e), pi(d)), P_(a, b, c)); return r
    def four(s, s1, a="A", b="B", c="C", d1="D1", d="D", e="E", d3="D"):
        p0 = P_(a, b, c); t = s.three(p0, s1, pi(d1), d3, e); return s.ii(t, d)
    def five(s):
        s1 = Sig("D", "D", "E"); small = s.three("D", "D", "D", "D1", "E"); big = s.four(s1)
        assert small.f == big.f[1] and big.f[2][2] == pi("D"); return s.s.mp(big, small)
    def rep(s, t): return replay(t, "nand", s.s.axioms)

def step24(nic):
    s = Steps(nic); p0 = P_("A", "B", "C"); s1 = "G"                       # Sigma_1 a letter: the referee's situation
    new = J(J(J(s1, pi("D1")), pi("D")), J(J(J("E", s1), n2(J(p0, "E"))), pi("D")))
    old = J(J(J(s1, pi("D1")), pi("D")), J(Sig("A", "B", "E"), pi("D")))
    t = s.four(s1); assert t.f == new and taut(new) and not taut(old)
    q = s.five(); assert q.f == pi("D")
    return f"4: {s.rep(t)} lines, 5: {s.rep(q)} lines; the old wording is not identical"

def step26(nic):
    """The premises H1, H2, H3 stand for theorems; nothing is substituted in them."""
    X, Y, Z = "XYZ"; hyp = {"H1": P_(X, Y, Z), "H2": im(X, Y), "H3": im(Y, Z)}
    s = Steps(nic, **hyp); mp = s.s.mp; five = s.five(); idn = lambda a: s.s.inst(five, D=a)
    h1, h2, h3 = (s.s.ax(h) for h in hyp)
    sw = lambda a, b: s.i(idn(a), b)                                       # (b/a)->(a/b)
    assert sw("A", "B").f == im(J("B", "A"), J("A", "B"))
    swap = lambda p: mp(sw(p.f[2], p.f[1]), p)
    def xy(p):
        _, x, (_, y, z) = p.f; m = swap(idn(y)); assert m.f == J(n2(y), y)
        r = mp(s.i(p, n2(y)), m); assert r.f == im(x, y); return r
    def xz(p):
        _, x, (_, y, z) = p.f; w = s.i(sw(y, z), x); assert w.f == J(P_(x, y, z), n2(J(J(z, y), x)))
        q = swap(mp(w, p)); assert q.f == P_(x, z, y); r = xy(q); assert r.f == im(x, z); return r
    def chain(p, q):
        _, x, (_, y, _) = p.f; _, y2, (_, z, _) = q.f; assert y == y2 and p.f == im(x, y) and q.f == im(y, z)
        w = s.i(p, n2(z)); assert w.f == im(J(n2(z), y), im(x, z)); r = mp(w, swap(q)); assert r.f == im(x, z); return r
    def suffix(p, z):
        _, x, (_, y, _) = p.f; r = chain(sw(n2(z), y), s.i(p, n2(z))); assert r.f == im(im(y, z), im(x, z)); return r
    out = [xy(h1), xz(h1), chain(h2, h3), suffix(h2, Z)]
    # 7 by the citations it has: the axiom, X->Z, C:=B, E:=~C, exchange by the swap
    A, B, C = "ABC"; a7 = xz(s.ax(A, B, B, "D", n2(C))); assert a7.f == im(im(A, B), im(J(n2(C), B), im(A, C)))
    l1 = chain(a7, suffix(sw(n2(C), B), im(A, C))); assert l1.f == im(im(A, B), im(im(B, C), im(A, C)))
    return "lines: X->Y {}, X->Z {}, chain {}, (Y->Z)->(X->Z) {}, then 7 {}".format(*(s.rep(t) for t in out + [l1]))

def tables26():
    """All 2- and 3-valued tables that keep Nicod's rule.  Old citation: the swap.  New citations: 5, rule (i), Nicod's rule."""
    old = oldfail = new = newfail = viol = 0
    for k in (2, 3):
        V = range(k); V3 = list(itertools.product(V, repeat=3))
        for m in range(1, k):
            for T in itertools.product(V, repeat=k * k):
                t = lambda x, y: T[k * x + y]; D = lambda x: x < m; I = lambda x, y: t(x, t(y, y))
                if any(D(x) and D(t(x, t(y, z))) and not D(z) for x, y, z in V3): continue
                swp = all(D(I(t(b, a), t(a, b))) for a in V for b in V)
                c5 = all(D(I(a, a)) for a in V)
                ci = all(not D(t(x, t(y, z))) or all(D(I(t(w, y), t(x, w))) for w in V) for x, y, z in V3)
                if not (swp or (c5 and ci)): continue
                claim = swp and all((not D(t(x, t(y, z))) or (D(I(x, y)) and D(I(x, z))))
                                    and (not (D(I(x, y)) and D(I(y, z))) or D(I(x, z)))
                                    and (not D(I(x, y)) or D(I(I(y, z), I(x, z)))) for x, y, z in V3)
                if swp:
                    old += 1; oldfail += not claim; viol += (not claim) and not (c5 and ci)
                if c5 and ci: new += 1; newfail += not claim
    return old, oldfail, viol, new, newfail

def run(attempt, nic):
    attempt(lambda: step24(nic), "2.4 as mended, with Sigma_1 a letter: made from 3 by (ii); 5 then follows from it and 3")
    attempt(lambda: step26(nic), "2.6 as mended: X->Y, X->Z, chain rule, (Y->Z)->(X->Z) from theorems by 5, (i), Nicod's rule; 7 from them")
    def tb():
        o, of, v, n, nf = tables26()
        return f"swap in {o} tables, a rule of 6 fails in {of}, all {v} of these violate 5 or (i); 5 and (i) in {n} tables, 6 fails in {nf}" if of and v == of and n and not nf else False
    attempt(tb, "2.6, all 2- and 3-valued tables keeping Nicod's rule: the swap alone is not enough, 5 with (i) is")
