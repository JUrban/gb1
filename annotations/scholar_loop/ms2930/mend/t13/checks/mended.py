"""Checks of the three mended steps: 1.6, 2.8, 4(a)."""
import itertools, random
from kernel import *
import derive as D
J = lambda a, b: ("nand", a, b); n2 = lambda a: J(a, a); im = lambda a, b: J(a, n2(b)); pi = lambda d: im(d, d)
A, B, C = "ABC"

def match(f, sch, m=None):
    m = {} if m is None else m
    if isinstance(sch, str): return m.setdefault(sch, f) == f
    return not isinstance(f, str) and f[0] == sch[0] and len(f) == len(sch) and all(match(x, y, m) for x, y in zip(f[1:], sch[1:]))

# ---- 1.6
def step16(s):
    """t := K itself, the theorem against which the old wording failed; N from F, K, S by exactly the citations of the step."""
    Kf = s.lem["K"].f; t = Kf; I, n = s.imp, s.neg
    old_fails = not match(I(A, t), Kf)
    c1 = s.L("K", A=t, B=A); assert c1.f == I(t, I(A, t)) and match(c1.f, Kf)
    At = s.mp(c1, s.lem["K"]); assert At.f == I(A, t)
    BtB = s.L("K", A=B, B=t); assert BtB.f == I(B, I(t, B))
    f = s.L("F", C=B, R=B, P=A, Q=t)
    assert f.f == I(I(n(B), I(t, n(A))), I(BtB.f, I(At.f, I(A, B))))
    first = D.pre(s, n(B), s.L("K", A=n(A), B=t)); assert first.f == I(I(n(B), n(A)), I(n(B), I(t, n(A))))
    x = D.cut(s, D.cut(s, D.syl(s, first, f), BtB), At)
    assert x.f == I(I(n(B), n(A)), I(A, B)); r = replay(x, s.mode, s.axioms)
    return f"N in {r} lines" if old_fails else False

# ---- 2.8
def step28(s):
    """The three formulas from 5, rule (i) of 1, the swap and X->Y, X->Z of 6, in the order the step gives."""
    mp = s.mp; idn = lambda a: s.L("id", A=a); assert s.lem["id"].f == pi(A)
    def i(p, W):                                   # X/(Y/Z)  gives  (W/Y)/((X/W)/(X/W))
        _, X, (_, Y, Z) = p.f; r = mp(s.ax("Nic", A=X, B=Y, C=Z, D="D", E=W), p)
        assert r.f == J(J(W, Y), n2(J(X, W))); return r
    sw = i(idn(A), B); assert sw.f == im(J(B, A), J(A, B))
    swap = lambda p: mp(s.inst(sw, B=p.f[1], A=p.f[2]), p)
    def XY(p):                                     # X/(Y/Z) gives X->Y
        _, X, (_, Y, Z) = p.f; r = mp(i(p, n2(Y)), swap(idn(Y))); assert r.f == im(X, Y); return r
    def XZ(p):                                     # X/(Y/Z) gives X->Z, by way of X/(Z/Y)
        _, X, (_, Y, Z) = p.f; q = swap(mp(i(s.inst(sw, B=Z, A=Y), X), p)); assert q.f == J(X, J(Z, Y))
        r = XY(q); assert r.f == im(X, Z); return r
    ab = J(A, B); w = swap(idn(ab)); assert w.f == J(n2(ab), J(A, B))
    a = XY(w); assert a.f == im(n2(ab), A); a = swap(a); assert a.f == im(n2(A), ab)
    b = XZ(w); assert b.f == im(n2(ab), B); b = swap(b); assert b.f == im(n2(B), ab)
    nn = n2(n2(A)); u = swap(idn(nn)); assert u.f == im(n2(nn), n2(A))
    v = mp(i(u, A), idn(A)); assert v.f == J(n2(nn), A); c = swap(v); assert c.f == im(A, nn)
    a2 = s.inst(a, A=n2(A), B=n2(B)); assert a2.f == im(nn, im(n2(A), B))
    second = mp(i(c, n2(im(n2(A), B))), swap(a2)); assert second.f == im(A, im(n2(A), B))       # chain rule
    third = swap(idn(n2(A))); assert third.f == im(im(n2(A), A), A)
    return "lines: " + ", ".join(str(replay(x, "nand", s.axioms)) for x in (a, b, c, second, third))

def tables28():
    """All 2- and 3-valued tables that keep Nicod's rule: where 1, 5, 6 hold, do the three formulas of 8 hold?  Also: does 7 hold somewhere without them?"""
    three = [im(n2(A), J(A, B)), im(n2(B), J(A, B)), im(A, n2(n2(A)))]
    seven = [im(J(A, J(B, C)), im(J("E", B), J(A, "E"))), im(im(A, B), im(im(B, C), im(A, C)))]
    sat = old = new = 0
    for k in (2, 3):
        V = range(k)
        def val(f, v, T): return v[f] if isinstance(f, str) else T[k * val(f[1], v, T) + val(f[2], v, T)]
        def ok(f, T, Ds):
            L = sorted(letters(f)); return all(val(f, dict(zip(L, r)), T) in Ds for r in itertools.product(V, repeat=len(L)))
        for m in range(1, k):
            Ds = set(range(m))
            for T in itertools.product(V, repeat=k * k):
                t = lambda x, y: T[k * x + y]; i_ = lambda x, y: t(x, t(y, y)); tr = list(itertools.product(V, repeat=3))
                if any(x in Ds and t(x, t(y, z)) in Ds and z not in Ds for x, y, z in tr): continue
                h7 = all(ok(f, T, Ds) for f in seven); h3 = all(ok(f, T, Ds) for f in three)
                prem = ok(pi(A), T, Ds) and ok(im(J(B, A), J(A, B)), T, Ds) and all(
                    t(x, t(y, z)) not in Ds or (i_(x, y) in Ds and i_(x, z) in Ds and all(t(t(w, y), n) in Ds for w in V for n in [t(t(x, w), t(x, w))])) for x, y, z in tr)
                old += h7 and not h3; sat += prem; new += prem and not h3
    return sat, old, new

# ---- 4(a)
class Refused(Exception): pass
def check(s, prems, der):
    """der: lines (formula, reason); reason ('prem',), ('thm', Thm), ('det', major, minor).  No other reason is admitted."""
    for n, (f, r) in enumerate(der):
        if r[0] == "prem": ok = f in prems
        elif r[0] == "thm": ok = r[1].f == f and replay(r[1], s.mode, s.axioms) > 0
        elif r[0] == "det": ok = r[1] < n and r[2] < n and der[r[1]][0] == s.imp(der[r[2]][0], f)
        else: ok = False
        if not ok: raise Refused(f"line {n + 1}")
    return True
def deduce(s, h, der):
    """The induction of 4(a), case by case: from a derivation of its last line from h and others one of h -> last line from the others."""
    out, at = [], []
    def add(f, *r): out.append((f, r)); return len(out) - 1
    for f, r in der:
        if f == h: t = s.inst(s.lem["I"], A=h); at.append(add(t.f, "thm", t)); continue
        if r[0] in ("prem", "thm"):
            a = add(f, *r); k = s.L("K", A=f, B=h); at.append(add(s.imp(h, f), "det", add(k.f, "thm", k), a)); continue
        y = der[r[2]][0]; q = s.L("S", A=h, B=y, C=f); x = add(s.imp(s.imp(h, y), s.imp(h, f)), "det", add(q.f, "thm", q), at[r[1]])
        at.append(add(s.imp(h, f), "det", x, at[r[2]]))
    return out
def theorem(s, der):
    th = []
    for f, r in der: th.append(r[1] if r[0] == "thm" else s.mp(th[r[1]], th[r[2]]))
    return th[-1]
def random_der(s, rnd):
    I, n = s.imp, s.neg; pool = [A, B, C, n(A), I(A, B), n(B)]; a, b, c = (rnd.choice(pool) for _ in range(3))
    prems = list(dict.fromkeys([a, I(a, b), I(b, I(a, c))])); rnd.shuffle(prems)
    der = [(p, ("prem",)) for p in prems]
    for th in (s.L("K", A=c, B=a), s.L("K", A=a, B=c), s.L("S", A=a, B=b, C=c)): der.append((th.f, ("thm", th)))
    for _ in range(14):
        have = {f for f, _ in der}
        poss = [(i, j) for i, (f, _) in enumerate(der) for j, (g, _) in enumerate(der) if f[0] == s.imp(A, B)[0] and any(f == s.imp(g, z) and z not in have for z in tails(f))]
        if not poss: break
        i, j = rnd.choice(poss); z = [z for z in tails(der[i][0]) if der[i][0] == s.imp(der[j][0], z)][0]; der.append((z, ("det", i, j)))
    return prems, der
def tails(f): return [f[2]] if f[0] != "nand" else [f[2][2]] if f[2][0] == "nand" else []
def step4a(systems):
    rnd = random.Random(13); n = m = 0
    for s in systems:
        for _ in range(25):
            prems, der = random_der(s, rnd); check(s, prems, der); goal = der[-1][0]; m += sum(r[0] == "det" for _, r in der); left = list(prems)
            while left:
                h = left.pop(); der = deduce(s, h, der); goal = s.imp(h, goal); check(s, left, der); assert der[-1][0] == goal
            t = theorem(s, der); replay(t, s.mode, s.axioms); assert t.f == goal and taut(goal); n += 1
    return f"{n} derivations with {m} detachments"
def refused(s, sN):
    """The referee's two situations are no derivations from premises in the sense of (a), and (a)'s own cases hold in his table."""
    def no(sys_, prems, der):
        try: check(sys_, prems, der); return False
        except Refused: return True
    ok = no(s, [A], [(A, ("prem",)), (B, ("sub", 0, {A: B}))]) and not taut(s.imp(A, B))
    maj = J(A, J(B, C)); ok &= no(sN, [A, maj], [(A, ("prem",)), (maj, ("prem",)), (C, ("det", 1, 0))])
    w = lambda x: 3 if x == 4 else x                                  # the referee's five-valued table, entered afresh
    def t(a, b): return {(3, 0): 4, (1, 4): 3}.get((a, b), 3 & ~(w(a) & w(b)))
    Ds = (3, 4); R = range(5); i = lambda a, b: t(a, t(b, b)); T3 = list(itertools.product(R, repeat=3))
    old = [(h, x, y, z) for h, x, y, z in itertools.product(R, repeat=4) if i(h, x) in Ds and i(h, t(x, t(y, z))) in Ds and i(h, z) not in Ds]
    new = [(h, y, z) for h, y, z in T3 if i(h, y) in Ds and i(h, i(y, z)) in Ds and i(h, z) not in Ds]
    val = lambda f, v: v[f] if isinstance(f, str) else t(val(f[1], v), val(f[2], v))
    ok &= all(val(sN.lem[k].f, dict(zip("ABC", r))) in Ds for k in "KS" for r in T3)
    ok &= all(i(z, i(h, z)) in Ds and i(h, h) in Ds for h, z in itertools.product(R, repeat=2))
    return f"his table: old case fails at {len(old)} places, the case of (a) at {len(new)}" if ok and old and not new else False
def uses(systems, formulas):
    """Every derivation from premises that (b)-(d) hand to the deduction theorem detaches along Y->Z only."""
    lam, c = D.lam, [0]
    def watch(s, h, t):
        seen, st = set(), [t]
        while st:
            x = st.pop()
            if id(x) in seen: continue
            seen.add(id(x))
            if x[0] == "m": assert D.fm(x[1]) == s.imp(D.fm(x[2]), x[3]); c[0] += 1; st += [x[1], x[2]]
            else: assert x[0] == "h" or isinstance(x[1], Thm)
        return lam(s, h, t)
    D.lam = watch
    try:
        for s in systems:
            old = dict(s.lem); D.basics(s); s.lem.update(old)
            for f in formulas(s): D.kalmar(s, f)
    finally: D.lam = lam
    return f"{c[0]} detachments looked at"

def run(attempt, sysG, sysN, systems, formulas):
    attempt(lambda: step16(sysG), "1.6 for t := K: A->t is no case of K, t->(A->t) is; t detached; N follows by the step's citations")
    attempt(lambda: step28(sysN), "2.8 as written, from 5, rule (i) of 1 and 6: ~A->(A/B), ~B->(A/B), A->~~A, his second, his third")
    def tb():
        sat, old, new = tables28(); return f"1, 5, 6 hold in {sat} tables, a formula of 8 fails in {new} of them; tables this small with 7 and without a formula of 8: {old}" if sat and not new else False
    attempt(tb, "2.8, all 2- and 3-valued tables keeping Nicod's rule: where 1, 5, 6 hold, ~A->(A/B), ~B->(A/B), A->~~A hold")
    attempt(lambda: step4a(systems), "4(a) carried out case by case on random derivations from premises in the five systems, all premises removed, result replayed")
    attempt(lambda: refused(systems[0], sysN), "4(a): substitution in a premise, and X, X/(Y/Z) / Z from premises, are refused")
    attempt(lambda: uses(systems, formulas), "4(b)-(d): the derivations from premises used there contain only premises, theorems and detachment along Y->Z")
