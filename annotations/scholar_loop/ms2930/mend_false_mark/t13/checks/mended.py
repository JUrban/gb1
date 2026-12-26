"""Checks of the marked steps 1.6, 2.5, 2.8, 4(a).  Every theorem is made by the kernel and replayed from the axioms."""
import itertools, random
from kernel import *
J = lambda a, b: ('nand', a, b); nn = lambda a: J(a, a); pi = lambda d: J(d, nn(d))
def instance(f, sch, m=None):
    m = {} if m is None else m
    if isinstance(sch, str): return m.setdefault(sch, f) == f
    return not isinstance(f, str) and f[0] == sch[0] and all(instance(x, y, m) for x, y in zip(f[1:], sch[1:]))

# ---------- 1.6, as it is written now ----------
def step16(s):
    Kf, Sf = s.lem['K'].f, s.lem['S'].f; n, I, A, B = s.neg, s.imp, 'A', 'B'; cnt = 0
    for t in (s.lem['K'], s.lem['S'], s.L('K', A='B', B='A')):
        T = t.f; assert not instance(I(A, T), Kf)                       # the old wording fails for these t
        c = s.inst(s.lem['K'], A=T, B=A); assert c.f == I(T, I(A, T))   # the case of K now cited
        at = s.mp(c, t); assert at.f == I(A, T)
        bt = s.inst(s.lem['K'], A=B, B=T); f = s.L('F', C=B, R=B, P=A, Q=T)
        H = I(n(B), n(A)); kk = s.inst(s.lem['K'], A=n(A), B=T)
        def lift(h, q): X, Y = s.split(q.f); return s.mp(s.L('S', A=h, B=X, C=Y), s.mp(s.L('K', A=q.f, B=h), q))
        x = s.mp(lift(H, f), lift(n(B), kk))                            # H -> (first member detached)
        for m in (bt, at):
            _, r = s.split(x.f); Y, Z = s.split(r); assert Y == m.f
            x = s.mp(s.mp(s.L('S', A=H, B=Y, C=Z), x), s.mp(s.L('K', A=Y, B=H), m))
        assert x.f == I(H, I(A, B)); replay(x, s.mode, s.axioms); cnt += 1
    return f"{cnt} theorems t"

# ---------- 2.1-2.5 literally, D1 a letter of its own ----------
def rule_i(s, p, W, d='D'):
    _, X, (_, Y, Z) = p.f; r = s.mp(s.ax('Nic', A=X, B=Y, C=Z, D=d, E=W), p); assert r.f == J(J(W, Y), nn(J(X, W))); return r
def step25(s):
    def ii(p):
        _, V, (_, P, W) = p.f; _, a, (_, b, c) = P
        r = s.mp(rule_i(s, rule_i(s, s.ax('Nic', A=a, B=b, C=c), W), V), p); assert r.f == J(J(W, pi('D')), V); return r
    Sg = lambda a, b, c, e: J(J(e, b), nn(J(a, e)))
    P0 = J('A', J('B', 'C'))
    three = ii(s.ax('Nic', D='G')); assert three.f == J(J(Sg('A', 'B', 'C', 'E'), pi('D')), P0)
    S1 = Sg('D', 'D', 'D', 'E1'); assert S1 == sub(Sg('A', 'B', 'C', 'E'), dict(A='D', B='D', C='D', E='E1'))
    four = ii(s.inst(three, A=P0, B=S1, C=pi('D1')))
    minor = J(J(S1, pi('D1')), pi('D')); assert four.f[1] == minor and four.f[2][2] == pi('D')
    m = {}; assert instance(minor, three.f, m) and m['D'] == 'D1' and m['A'] == m['B'] == m['C'] == 'D'
    small = s.inst(three, A='D', B='D', C='D', D='D1', E='E1'); assert small.f == minor
    two = s.inst(s.inst(three, D='D1', E='E1'), A='D', B='D', C='D'); assert two.f == minor   # one letter group after the other
    r = s.mp(four, small); assert r.f == pi('D'); return f"{replay(r, s.mode, s.axioms)} lines, D1 different from D"

# ---------- 2.8, as it is written now: only (i), 5, 6 ----------
def step28(s):
    idn = lambda a: s.L('id', A=a); I = s.imp; A, B = 'AB'
    assert s.lem['id'].f == pi('A') and s.lem['sw'].f == I(J('B', 'A'), J('A', 'B'))
    swap = lambda p: s.mp(s.L('sw', B=p.f[1], A=p.f[2]), p)
    def right(p):                                    # 6: X/(Y/Z) gives X->Z
        _, X, (_, Y, Z) = p.f; w = swap(s.mp(rule_i(s, s.L('sw', B=Z, A=Y), X), p)); assert w.f == J(X, J(Z, Y))
        r = s.mp(rule_i(s, w, nn(Z)), swap(idn(Z))); assert r.f == I(X, Z); return r
    def left(p):                                     # 6: X/(Y/Z) gives X->Y
        _, X, (_, Y, Z) = p.f; w = swap(s.mp(rule_i(s, s.L('sw', B=Z, A=Y), X), p)); return right(w)
    def chain(p, q):                                 # 6: chain rule
        (X, Y), (Y2, Z) = s.split(p.f), s.split(q.f); assert Y == Y2
        r = s.mp(rule_i(s, p, nn(Z)), swap(q)); assert r.f == I(X, Z); return r
    a = swap(idn(J(A, B))); assert a.f == J(nn(J(A, B)), J(A, B))
    la, lb = left(a), right(a); assert la.f == I(nn(J(A, B)), A) and lb.f == I(nn(J(A, B)), B)
    la, lb = swap(la), swap(lb); assert la.f == I(nn(A), J(A, B)) and lb.f == I(nn(B), J(A, B))
    n3 = nn(nn(nn(A))); c = swap(idn(nn(nn(A)))); assert c.f == I(n3, nn(A))
    d = rule_i(s, c, A); assert d.f == J(J(A, nn(A)), nn(J(n3, A)))
    e = s.mp(d, idn(A)); assert e.f == J(n3, A); e = swap(e); assert e.f == I(A, nn(nn(A)))
    g = s.inst(la, A=nn(A), B=nn(B)); assert g.f == I(nn(nn(A)), I(nn(A), B))
    two = chain(e, g); assert two.f == I(A, I(nn(A), B))
    three = swap(idn(nn(A))); assert three.f == I(I(nn(A), A), A)
    return "lines: " + ", ".join(str(replay(x, s.mode, s.axioms)) for x in (la, lb, e, two, three))

# ---------- 4(a): derivations from premises in the sense now given ----------
def check(s, der, prem):
    """der: list of (formula, reason); reason ('p',) premise | ('t', theorem) | ('m', i, j) detachment, line i being X->Y, line j X."""
    for k, (f, r) in enumerate(der):
        if r[0] == 'p': ok = f in prem
        elif r[0] == 't': ok = r[1].f == f
        elif r[0] == 'm': ok = r[1] < k and r[2] < k and der[r[1]][0] == s.imp(der[r[2]][0], f)
        else: ok = False
        if not ok: return False
    return True
def ded(s, der, H):
    """The induction of (a), line by line: from a derivation from G, H one of H->(its lines) from G."""
    out, at = [], []
    def add(f, r): out.append((f, r)); return len(out) - 1
    for f, r in der:
        if f == H: at.append(add(s.imp(H, H), ('t', s.inst(s.lem['I'], A=H))))
        elif r[0] in 'pt':
            i = add(f, r); k = s.L('K', A=f, B=H); at.append(add(s.imp(H, f), ('m', add(k.f, ('t', k)), i)))
        else:
            X = der[r[2]][0]; q = s.L('S', A=H, B=X, C=f); a = add(q.f, ('t', q))
            b = add(s.imp(s.imp(H, X), s.imp(H, f)), ('m', a, at[r[1]])); at.append(add(s.imp(H, f), ('m', b, at[r[2]])))
    return out
def step4a(systems):
    rnd = random.Random(4); tot = 0; far = 0
    for s in systems:
        I = s.imp
        for _ in range(60):
            pool = ['A', 'B', 'C', s.neg('A')]; pick = lambda: rnd.choice(pool)
            for _ in range(3): pool.append(I(pick(), pick()))
            x, y, z = pick(), pick(), pick()
            prem = list(dict.fromkeys([x, I(x, y), I(y, I(x, z)), I(z, pick())])); rnd.shuffle(prem)
            der = [(p, ('p',)) for p in prem]
            for _ in range(2): t = s.L('K', A=pick(), B=pick()); der.append((t.f, ('t', t)))
            for _ in range(8):                                    # detach wherever possible
                have = {f for f, _ in der}
                imps = [(j, *s.split(g)) for j, (g, _) in enumerate(der) if not isinstance(g, str) and len(g) == 3
                        and (s.mode != 'or' or g[1][0] == 'not') and (s.mode != 'nand' or g[2][0] == 'nand' and g[2][1] == g[2][2])]
                new = [(j, i, w) for i, (f, _) in enumerate(der) for j, u, w in imps if u == f and w not in have]
                if not new: break
                j, i, w = rnd.choice(new); der.append((w, ('m', j, i)))
            far += any(r[0] == 'm' for _, r in der); assert check(s, der, prem)
            left, goal = list(prem), der[-1][0]
            while left:
                H = left.pop(); der = ded(s, der, H); goal = I(H, goal); assert der[-1][0] == goal and check(s, der, left)
            th = []                                               # no premises left: the last line is a theorem
            for f, r in der: th.append(r[1] if r[0] == 't' else s.mp(th[r[1]], th[r[2]]))
            assert th[-1].f == goal and taut(goal); replay(th[-1], s.mode, s.axioms); tot += 1
    assert far == tot
    return f"{tot} random derivations"
def step4a_refused(s):
    """The two situations of the referee against the old wording are no derivations in the sense now given."""
    sb = [('A', ('p',)), ('B', ('sub', 0))]
    X, Y, Z = 'A', 'B', 'C'; ni = [(X, ('p',)), (J(X, J(Y, Z)), ('p',)), (Z, ('m', 1, 0))]
    ok = not check(s, sb, ['A']) and not check(s, ni, [X, ni[1][0]]) and check(s, [(X, ('p',)), (s.imp(X, Z), ('p',)), (Z, ('m', 1, 0))], [X, s.imp(X, Z)])
    # the referee's five-valued table (3, 4 designated): K, S valid, his rule holds
    v = lambda x: 3 if x == 4 else x
    t = [[4 if (a, b) == (3, 0) else 3 if (a, b) == (1, 4) else 3 & ~(v(a) & v(b)) for b in range(5)] for a in range(5)]
    D, R = (3, 4), range(5); i = lambda a, b: t[a][t[b][b]]
    ev = lambda f, m: m[f] if isinstance(f, str) else t[ev(f[1], m)][ev(f[2], m)]
    ok &= all(ev(s.lem[k].f, dict(zip("ABC", r))) in D for k in "KS" for r in itertools.product(R, repeat=3))
    ok &= all(z in D for x in D for y in R for z in R if t[x][t[y][z]] in D)
    bad = [(h, x, y, z) for h in R for x in R for y in R for z in R if i(h, x) in D and i(h, t[x][t[y][z]]) in D and i(h, z) not in D]
    return ok and len(bad) > 0 and all(y != z for h, x, y, z in bad)
