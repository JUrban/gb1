"""Referee checks, written without the first reader's code.  proof/checks/proofs.txt is read only as data."""
import itertools, os, re, sys, time
sys.setrecursionlimit(100000)
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
N_ = lambda a: ('n', a)
I_ = lambda a, b: ('i', a, b)
O_ = lambda a, b: ('o', a, b)
J = lambda a, b: ('s', a, b)


def parse(text):
    tk = re.findall(r"->|[()~/v]|[A-Z]\d*", text)
    pos = [0]

    def one():
        t = tk[pos[0]]
        pos[0] += 1
        if t == '~':
            return N_(one())
        if t == '(':
            a = one()
            if tk[pos[0]] == ')':
                pos[0] += 1
                return a
            o = tk[pos[0]]
            pos[0] += 1
            b = one()
            assert tk[pos[0]] == ')'
            pos[0] += 1
            return ({'->': 'i', '/': 's', 'v': 'o'}[o], a, b)
        return t
    f = one()
    assert pos[0] == len(tk), text
    return f


def sub(f, m):
    if isinstance(f, str):
        return m.get(f, f)
    return (f[0],) + tuple(sub(x, m) for x in f[1:])


def letters(f):
    return {f} if isinstance(f, str) else set().union(*map(letters, f[1:]))


def val(f, v):
    if isinstance(f, str):
        return v[f]
    if f[0] == 'n':
        return not val(f[1], v)
    a, b = val(f[1], v), val(f[2], v)
    return {'i': not a or b, 'o': a or b, 's': not (a and b)}[f[0]]


def taut(f):
    L = sorted(letters(f))
    return all(val(f, dict(zip(L, r))) for r in itertools.product((0, 1), repeat=len(L)))


# theorems: made only by axiom, substitution and detachment
class T:
    def __init__(s, f):
        s.f = f

    def __call__(s, **m):
        return T(sub(s.f, m))


def mp(maj, mi, mode):
    f = maj.f
    if mode == 'i':
        assert f[0] == 'i' and f[1] == mi.f
        return T(f[2])
    if mode == 'o':
        assert f[0] == 'o' and f[1] == ('n', mi.f)
        return T(f[2])
    assert f[0] == 's' and f[1] == mi.f and f[2][0] == 's'
    return T(f[2][2])


count = [0]


def check(name, fn):
    count[0] += 1
    t0 = time.time()
    try:
        msg = fn()
        print(f"J{count[0]:02d} PASS {name}: {msg} ({time.time() - t0:.0f}s)")
    except Exception as e:
        print(f"J{count[0]:02d} FAIL {name}: {type(e).__name__} {str(e)[:100]}")


K = parse("(A->(B->A))")
S = parse("((A->(B->C))->((A->B)->(A->C)))")
NN = parse("((~B->~A)->(A->B))")
F = parse("((~C->(Q->~P))->((C->(Q->R))->((P->Q)->(P->R))))")
G = I_(I_(K, I_(F, 'T')), I_('U', 'T'))
pi = lambda d: J(d, J(d, d))
ng = lambda x: J(x, x)
im = lambda x, y: J(x, ng(y))
Sig = lambda a, b, e: J(J(e, b), ng(J(a, e)))
NIC = J(J('A', J('B', 'C')), J(pi('D'), Sig('A', 'B', 'E')))


def c_form():
    assert taut(G) and taut(NIC) and taut(F)
    r17 = parse("((A/(B/C))/((D/(D/D))/((E/B)/((A/E)/(A/E)))))")
    assert r17 == NIC
    return "long formula and Nicod's (brackets as read in the photograph) are identical"


check("axioms", c_form)

got = {}


def c_long():
    g = T(G)
    s1 = g(T=K)
    K1 = I_(K, I_(F, K))
    assert K1 == sub(K, {'A': K, 'B': F})
    s2 = g(A=K, B=F, T=K)
    assert s2.f == I_(I_(K1, I_(F, K)), I_('U', K))
    uk = mp(s2, s1(U=F), 'i')
    k = mp(uk(U=uk.f), uk, 'i')
    assert k.f == K
    ded = lambda h, x: mp(k(A=x.f, B=h), x, 'i')                       # x gives h->x
    w = k(A=F, B='W')
    s4 = mp(g(T=I_('W', F)), ded(K, w), 'i')
    a = mp(s4(U=k.f), k, 'i')
    f = mp(a(W=k.f), k, 'i')
    assert f.f == F
    f5 = f(C='P')
    s_ = mp(f5, k(A=N_('P'), B='Q'), 'i')(P='A', Q='B', R='C')
    assert s_.f == S

    def pre(h, q):                                                      # y->z gives (h->y)->(h->z)
        return mp(s_(A=h, B=q.f[1], C=q.f[2]), ded(h, q), 'i')
    syl = lambda p, q: mp(pre(p.f[1], q), p, 'i')                       # x->y, y->z
    cut = lambda p, t: mp(mp(s_(A=p.f[1], B=t.f, C=p.f[2][2]), p, 'i'), ded(p.f[1], t), 'i')
    t = k.f
    f6 = f(C='B', R='B', P='A', Q=t)
    first = pre(N_('B'), k(A=N_('A'), B=t))
    At = mp(k(A=t, B='A'), k, 'i')
    n = cut(cut(syl(first, f6), k(A='B', B=t)), At)
    assert n.f == NN
    got.update(K=k, S=s_, N=n)
    return "section 1, steps 1-6 as written, give K, F, S, N from the long formula alone"


check("long formula", c_long)

ax = T(NIC)
nm = {}


def rule_i(p, W, D='D'):
    _, X, (_, Y, Z) = p.f
    r = mp(ax(A=X, B=Y, C=Z, D=D, E=W), p, 's')
    assert r.f == J(J(W, Y), ng(J(X, W)))
    return r


def c_123():
    rule_i(ax, 'W')
    s2a = rule_i(ax, 'W')                                              # (W/pi)/((P/W)/(P/W))
    assert s2a.f == J(J('W', pi('D')), ng(J(NIC[1], 'W')))
    s2b = rule_i(s2a, 'V')                                             # (V/(P/W)) -> ((W/pi)/V)
    assert s2b.f == J(J('V', J(NIC[1], 'W')), ng(J(J('W', pi('D')), 'V')))
    nm['ii'] = s2b

    def ii(p, d):                                                       # V/((a/(b/c))/W) gives (W/pi(d))/V
        _, V, (_, P, W) = p.f
        _, a, (_, b, c) = P
        r = mp(s2b(A=a, B=b, C=c, D=d, V=V, W=W), p, 's')
        assert r.f == J(J(W, pi(d)), V)
        return r
    nm['iif'] = ii
    return "rule (i), rule (ii), and (Sigma/pi)/P follow as said"


check("2.1-2.3", c_123)


def three(a, b, c, d, e):                                              # (Sigma(a,b,e)/pi(d))/(a/(b/c))
    return nm['iif'](ax(A=a, B=b, C=c, D='M', E=e), d)


def c_4():
    ii = nm['iif']
    P0 = J('A', J('B', 'C'))
    S1 = Sig('D', 'D', 'H')
    p1 = J(S1, pi('G'))
    big = ii(three(P0, S1, pi('G'), 'D', 'E'), 'D')
    literal = J(J(p1, pi('D')), J(Sig('A', 'B', 'E'), pi('D')))
    mended = J(J(p1, pi('D')), J(Sig(P0, S1, 'E'), pi('D')))
    assert big.f == mended
    assert big.f != literal
    anyS = J(J(J('X', pi('G')), pi('D')), J(Sig('A', 'B', 'E'), pi('D')))
    assert not taut(anyS) and not taut(literal)
    nm['big'] = big
    return "with Sigma as DEFINED, 2.4 is not identical for Sigma1 := a letter, so false; with Sigma of the new P it follows"


check("2.4", c_4)


def c_5():
    small = three('D', 'D', 'D', 'G', 'H')
    assert small.f == nm['big'].f[1]
    idt = mp(nm['big'], small, 's')
    assert idt.f == pi('D')
    nm['id'] = idt
    return "pi(D) detached; the middle term of 2.4 is discarded, so the slip does not reach the result"


check("2.5", c_5)


def c_67():
    idn = lambda a: nm['id'](D=a)
    sw = rule_i(idn('A'), 'B')
    assert sw.f == im(J('B', 'A'), J('A', 'B'))
    flip = lambda p: mp(sw(B=p.f[1], A=p.f[2]), p, 's')

    def chain(p, q):                                                    # X->Y, Y->Z
        X, Z = p.f[1], q.f[2][1]
        return mp(rule_i(p, ng(Z)), flip(q), 's')

    def XY(p):
        _, X, (_, Y, Z) = p.f
        r = mp(rule_i(p, ng(Y)), flip(idn(Y)), 's')
        assert r.f == im(X, Y)
        return r

    def XZ(p):
        _, X, (_, Y, Z) = p.f
        q = flip(mp(rule_i(sw(B=Z, A=Y), X), p, 's'))
        r = XY(q)
        assert r.f == im(X, Z)
        return r
    a7 = XZ(ax)
    assert a7.f == im(J('A', J('B', 'C')), im(J('E', 'B'), J('A', 'E')))

    def suffix(p, X):                                                   # U->V gives (V->X)->(U->X)
        U, V = p.f[1], p.f[2][1]
        return chain(sw(B=V, A=ng(X)), rule_i(p, ng(X)))
    x = a7(C='B', E=ng('C'))
    l1 = chain(x, suffix(sw(B='B', A=ng('C')), J('A', ng('C'))))
    assert l1.f == im(im('A', 'B'), im(im('B', 'C'), im('A', 'C')))
    nm.update(sw=sw, flip=flip, chain=chain, XY=XY, XZ=XZ, idn=idn, l1=l1, suffix=suffix)
    return "swap, chain rule, X->Y, X->Z (need (i) and pi(D) besides the swap) and Lukasiewicz 1"


check("2.6-2.7", c_67)


def c_8():
    flip, XY, XZ, idn, chain = (nm[k] for k in ('flip', 'XY', 'XZ', 'idn', 'chain'))
    ab = J('A', 'B')
    w = flip(idn(ab))
    nl = flip(XY(w))
    nr = flip(XZ(w))
    assert nl.f == im(ng('A'), ab) and nr.f == im(ng('B'), ab)
    nn = ng(ng('A'))
    u = flip(idn(nn))
    assert u.f == J(ng(nn), nn)
    v = mp(rule_i(u, 'A'), idn('A'), 's')
    dn = flip(v)
    assert dn.f == im('A', nn)
    l3 = chain(dn, nl(A=ng('A'), B=ng('B')))
    assert l3.f == im('A', im(ng('A'), 'B'))
    l2 = flip(idn(ng('A')))
    assert l2.f == im(im(ng('A'), 'A'), 'A')
    # link used by 4(b) for the stroke, both letters true: (A/B) -> (A -> ~B); from ~~B -> B
    dne = flip(idn(ng('B')))
    assert dne.f == im(ng(ng('B')), 'B')
    st = chain(rule_i(dne, 'A'), nm['sw'](B=ng(ng('B')), A='A'))
    assert st.f == im(ab, im('A', ng('B')))
    nm.update(nl=nl, nr=nr, st=st)
    return "the three formulas of 8 as written; also (A/B)->(A->~B), which answer.md never names"


check("2.8", c_8)

proofs = {}


def c_txt():
    text = open(os.path.join(ROOT, "proof/checks/proofs.txt"), encoding="utf8").read()
    out = []
    ok_ax = {'long': [G], 'Nicod': [NIC],
             'Lukasiewicz': [parse(x) for x in ("((A->B)->((B->C)->(A->C)))", "((~A->A)->A)", "(A->(~A->B))")],
             'Whitehead-Russell': [parse(x) for x in ("(~(AvA)vA)", "(~Av(BvA))", "(~(AvB)v(BvA))", "(~(~AvB)v(~(CvA)v(CvB)))")]}
    for block in text.split("== ")[1:]:
        lines = block.strip().split("\n")
        name = lines[0].split(":")[0]
        mode = {'long': 'i', 'Lukasiewicz': 'i', 'Nicod': 's', 'Whitehead-Russell': 'o'}[name]
        th, keep = {}, {}
        for ln in lines[1:]:
            m = re.match(r"\s+(\w) is line (\d+)", ln)
            if m:
                keep[m[1]] = th[int(m[2])]
                continue
            m = re.match(r"(\d+)\. (.*?)\s+\[(.*)\]$", ln)
            n, f, why = int(m[1]), parse(m[2]), m[3]
            if why.startswith("axiom"):
                assert f in ok_ax[name], n
                th[n] = T(f)
            elif "detached" in why:
                a, b = map(int, re.findall(r"\d+", why))
                th[n] = mp(th[a], th[b], mode)
            else:
                a, rest = why.split(", put ")
                env = {p.split(":=")[0]: parse(p.split(":=")[1]) for p in rest.split(", ")}
                th[n] = th[int(a)](**env)
            assert th[n].f == f, (name, n)
        imp = {'i': I_, 's': im, 'o': lambda a, b: O_(N_(a), b)}[mode]
        neg = ng if mode == 's' else N_
        want = {'K': imp('A', imp('B', 'A')), 'S': imp(imp('A', imp('B', 'C')), imp(imp('A', 'B'), imp('A', 'C'))),
                'N': imp(imp(neg('B'), neg('A')), imp('A', 'B'))}
        assert {k: v.f for k, v in keep.items()} == want, name
        proofs[name] = keep
        out.append(f"{name} {len(th)}")
    assert len(proofs) == 4
    return "proofs.txt, every line replayed by my code, K S N at the end: " + ", ".join(out)


check("proofs.txt", c_txt)


def complete(base, mode, links, formulas):
    """Kalmar from K, S, N with my own lemmas and deduction theorem.  links: stroke lemmas."""
    imp = I_ if mode == 'i' else im
    neg = N_ if mode == 'i' else ng
    k, s, n = base['K'], base['S'], base['N']
    det = lambda a, b: mp(a, b, mode)
    Ii = det(det(s(A='A', B=imp('A', 'A'), C='A'), k(A='A', B=imp('A', 'A'))), k(A='A', B='A'))
    # derivation: ('p', f) premise | ('t', thm) | ('d', major, minor, f)
    fm = lambda d: d[1] if d[0] == 'p' else d[1].f if d[0] == 't' else d[3]

    def app(a, *bs):
        for b in bs:
            f = fm(a)
            x, y = f[1], (f[2] if mode == 'i' else f[2][2])
            assert f == imp(x, y) and x == fm(b)
            a = ('t', det(a[1], b[1])) if a[0] == 't' and b[0] == 't' else ('d', a, b, y)
        return a

    def ded(h, d, memo=None):
        memo = {} if memo is None else memo
        if id(d) in memo:
            return memo[id(d)][0]
        if d == ('p', h):
            r = ('t', Ii(A=h))
        elif d[0] in 'pt':
            r = app(('t', k(A=fm(d), B=h)), d)
        else:
            y, z = fm(d[2]), d[3]
            r = app(('t', s(A=h, B=y, C=z)), ded(h, d[1], memo), ded(h, d[2], memo))
        memo[id(d)] = (r, d)
        return r

    def thm(hyps, d, goal):
        for h in reversed(hyps):
            d = ded(h, d)
        assert d[0] == 't' and d[1].f == goal
        return d[1]
    P = lambda f: ('p', f)
    t = lambda th, **m: ('t', th(**m))
    A, B, C = 'ABC'
    top = imp(A, A)
    efq = thm([neg(A)], app(t(n, A=A, B=B), app(t(k, A=neg(A), B=neg(B)), P(neg(A)))), imp(neg(A), imp(A, B)))
    nnA = neg(neg(A))
    x = app(t(efq, A=neg(A), B=neg(top)), P(nnA))
    dne = thm([nnA], app(app(t(n, A=top, B=A), x), t(Ii, A=A)), imp(nnA, A))
    dni = app(t(n, A=A, B=neg(neg(A))), t(dne, A=neg(A)))[1]
    nnP = neg(neg(A))
    b = app(t(dni, A=B), app(P(imp(A, B)), app(t(dne), P(nnP))))
    cp = thm([imp(A, B)], app(t(n, A=neg(B), B=neg(A)), ded(nnP, b)), imp(imp(A, B), imp(neg(B), neg(A))))
    f1, f2 = imp(A, C), imp(neg(A), C)
    na = app(t(cp, B=C), P(f1), P(neg(C)))
    nna = app(t(cp, A=neg(A), B=C), P(f2), P(neg(C)))
    bot = app(t(efq, A=neg(A), B=neg(top)), nna, na)
    cases = thm([f1, f2], app(t(n, A=top, B=C), ded(neg(C), bot), t(Ii, A=A)), imp(f1, imp(f2, C)))
    x = app(P(imp(A, B)), P(A))
    nimp = thm([A, neg(B)], app(t(cp, A=imp(A, B), B=B), ded(imp(A, B), x), P(neg(B))), imp(A, imp(neg(B), neg(imp(A, B)))))

    def proof(f):
        L = sorted(letters(f))

        def row(v):
            def go(g):
                if isinstance(g, str):
                    return P(g if v[g] else neg(g))
                if g[0] == 'n':
                    d = go(g[1])
                    return app(t(dni, A=g[1]), d) if val(g[1], v) else d
                _, a, c = g
                x, y = val(a, v), val(c, v)
                da, dc = go(a), go(c)
                if g[0] == 'i':
                    if not x:
                        return app(t(efq, A=a, B=c), da)
                    if y:
                        return app(t(k, A=c, B=a), dc)
                    return app(t(nimp, A=a, B=c), da, dc)
                if not x:
                    return app(t(links['nl'], A=a, B=c), da)
                if not y:
                    return app(t(links['nr'], A=a, B=c), dc)
                h = J(a, c)
                q = app(t(links['st'], A=a, B=c), P(h), da)
                return app(t(cp, A=h, B=neg(c)), ded(h, q), app(t(dni, A=c), dc))
            return go(f)

        def elim(i, v):
            if i == len(L):
                return row(v)
            p = L[i]
            a = ded(p, elim(i + 1, {**v, p: 1}))
            c = ded(neg(p), elim(i + 1, {**v, p: 0}))
            return app(t(cases, A=p, C=f), a, c)
        r = elim(0, {})
        assert r[0] == 't' and r[1].f == f
    for f in formulas:
        proof(f)
    return len(formulas)


def allf(binop, un, L, size):
    by = {0: list(L)}
    for k in range(1, size + 1):
        by[k] = [N_(x) for x in by[k - 1]] if un else []
        by[k] += [(binop, x, y) for i in range(k) for x in by[i] for y in by[k - 1 - i]]
    return [f for k in by for f in by[k] if taut(f)]


def c_kl():
    a = complete(got, 'i', {}, allf('i', True, 'AB', 4))
    b = complete(got, 'i', {}, allf('i', True, 'ABC', 3))
    return f"from the long formula alone: {a} identical formulas (2 letters, <=4 signs) and {b} (3 letters, <=3) proved"


check("completeness, long", c_kl)


def c_kn():
    a = complete(proofs['Nicod'], 's', nm, allf('s', False, 'AB', 5))
    b = complete(proofs['Nicod'], 's', nm, allf('s', False, 'ABC', 3))
    return f"Nicod: {a} identical stroke formulas (2 letters, <=5) and {b} (3 letters, <=3) proved"


check("completeness, Nicod", c_kn)


def matrices():
    """Finite tables keeping the rules and verifying the axiom must verify every identical formula."""
    import numpy as np
    t_start = time.time()
    out = []
    def ksn(imp, neg):
        return [imp('A', imp('B', 'A')), imp(imp('A', imp('B', 'C')), imp(imp('A', 'B'), imp('A', 'C'))), imp(imp(neg('B'), neg('A')), imp('A', 'B'))]
    taus_s = ksn(im, ng) + allf('s', False, 'AB', 3)
    taus_i = ksn(I_, N_) + allf('i', True, 'AB', 2)
    for name, taus in (("Nicod", taus_s), ("long", taus_i)):
        models, cut_at, t_start = 0, None, time.time()
        for m in (2, 3):
            seen = 0
            def ev(f, env, T2, T1):
                if isinstance(f, str):
                    return env[f]
                if f[0] == 'n':
                    return T1[ev(f[1], env, T2, T1)]
                return T2[ev(f[1], env, T2, T1) * m + ev(f[2], env, T2, T1)]
            envs = {}

            def valid(f, T2, T1, D):
                L = tuple(sorted(letters(f)))
                if L not in envs:
                    g = np.array(list(itertools.product(range(m), repeat=len(L)))).T
                    envs[L] = dict(zip(L, g))
                return D[ev(f, envs[L], T2, T1)].all()
            tri = np.array(list(itertools.product(range(m), repeat=3))).T
            for tab in itertools.product(range(m), repeat=m * m):
                if cut_at:
                    break
                seen += 1
                T2 = np.array(tab)
                for d in range(1, m):                                 # designated values 0..d-1 (up to renaming)
                    D = np.arange(m) < d
                    x, y, z = tri
                    if name == "Nicod":
                        if (D[x] & D[T2[x * m + T2[y * m + z]]] & ~D[z]).any():
                            continue
                        negs = [None]
                    else:
                        if (D[x] & D[T2[x * m + y]] & ~D[y]).any():
                            continue
                        negs = itertools.product(range(m), repeat=m)
                    for t1 in negs:
                        T1 = None if t1 is None else np.array(t1)
                        if time.time() - t_start > 20:
                            cut_at = (m, seen)
                            break
                        if valid(NIC if name == "Nicod" else G, T2, T1, D):
                            models += 1
                            for f in taus:
                                assert valid(f, T2, T1, D), (name, m, tab, t1, d, f)
        assert models
        out.append(f"{name}: {models} models of 2 and 3 values, none falsifies any of {len(taus)} identical formulas" + (f" (stopped by time bound in the {cut_at[0]}-valued tables after {cut_at[1]} of {cut_at[0] ** (cut_at[0] ** 2)})" if cut_at else " (all tables)"))
    return "; ".join(out)


check("matrices", matrices)
