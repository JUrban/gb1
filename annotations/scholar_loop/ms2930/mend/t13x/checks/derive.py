"""The derivations.  Notation: K = A->(B->A), S = (A->(B->C))->((A->B)->(A->C)), N = (~B->~A)->(A->B)."""
from kernel import *

# ---------- Part 1: K, S, N in each system ----------
def long_to_KSN(s, P, Q, U):
    """s.axioms['G'] = {P->(Q->T)}->(U->T) with P = A->(B->A), Q = the inner formula."""
    I = s.imp
    # G with T := P', the bracket P->(Q->T) being itself of the form  A->(B->A)
    P1 = I(P, I(Q, P)); assert P1 == sub(P, {'A': P, 'B': Q})
    g1 = s.ax('G', T=P)                                     # {P->(Q->P)}->(U->P)
    g2 = s.ax('G', A=P, B=Q, U=Q, T=P)                      # {(P->(Q->P))->(Q->P)}->(Q->P)
    # g1 with U:=Q is the antecedent of  {P1->(Q->P)}->(U->P)
    s.lem['UP'] = s.mp(s.ax('G', A=P, B=Q, T=P), s.inst(g1, U=Q))   # U->P
    s.lem['K'] = s.mp(s.L('UP', U=s.lem['UP'].f), s.lem['UP'])      # P, i.e. A->(B->A)
    k = s.L('K', A=Q, B='W')                                        # Q->(W->Q)
    k2 = s.mp(s.L('K', A=k.f, B=P), k)                              # P->(Q->(W->Q))
    g3 = s.mp(s.ax('G', T=I('W', Q)), k2)                           # U->(W->Q)
    th = s.lem['K']
    s.lem['F'] = s.mp(s.inst(s.mp(s.inst(g3, U=th.f), th), W=th.f), th)     # Q
    # S: C := P makes the first member an instance of K
    f = s.L('F', C='P'); s.lem['S'] = s.inst(s.mp(f, s.L('K', A=s.neg('P'), B='Q')), P='A', Q='B', R='C')
    # N: Q := a theorem, R := C
    s_, n = s, s.neg
    T0 = th.f; H = I(n('B'), n('A'))
    f = s.L('F', C='B', Q=T0, R='B', P='A')     # (~B->(T0->~A))->((B->(T0->B))->((A->T0)->(A->B)))
    a = pre(s, n('B'), s.L('K', A=n('A'), B=T0))                    # (~B->~A)->(~B->(T0->~A))
    x = syl(s, a, f)                                                # H->((B->(T0->B))->((A->T0)->(A->B)))
    x = cut(s, x, s.L('K', A='B', B=T0))
    s.lem['N'] = cut(s, x, s.mp(s.L('K', A=T0, B='A'), th))

# rules derived from K and S
def syl(s, p, q):
    X, Y = s.split(p.f); Y2, Z = s.split(q.f); assert Y == Y2
    return s.mp(pre(s, X, q), p)
def pre(s, H, q):
    Y, Z = s.split(q.f); return s.mp(s.L('S', A=H, B=Y, C=Z), s.mp(s.L('K', A=q.f, B=H), q))
def cut(s, p, t):                    # X->(Y->Z), Y / X->Z
    X, r = s.split(p.f); Y, Z = s.split(r); assert Y == t.f
    return s.mp(s.mp(s.L('S', A=X, B=Y, C=Z), p), s.mp(s.L('K', A=Y, B=X), t))

def luk_to_KSN(s, get1, get2, get3):
    """From (A->B)->((B->C)->(A->C)), (~A->A)->A, A->(~A->B); get_i(...) return instances."""
    I, n, mp, A, B, C = s.imp, s.neg, s.mp, 'A', 'B', 'C'
    def ch(p, q):
        X, Y = s.split(p.f); _, Z = s.split(q.f); return mp(mp(get1(X, Y, Z), p), q)
    def suf(p, Z):
        X, Y = s.split(p.f); return mp(get1(X, Y, Z), p)
    def put(name, t, f): assert t.f == f, (name, text(t.f)); s.lem[name] = t
    # l2: (A->~B)->(((A->C)->D)->(B->D))
    x = suf(get3(B, C), I(A, C))                                # ((~B->C)->(A->C))->(B->(A->C))
    x = ch(get1(A, n(B), C), x)                                 # (A->~B)->(B->(A->C))
    put('l2', ch(x, get1(B, I(A, C), 'D')), I(I(A, n(B)), I(I(I(A, C), 'D'), I(B, 'D'))))
    # l3: A->(((~A->B)->C)->(D->C))
    put('l3', ch(get3(A, n('D')), s.L('l2', A=n(A), B='D', C=B, D=C)), I(A, I(I(I(n(A), B), C), I('D', C))))
    # l4: (((~A->A)->A)->X)->X
    Lt = get2(A); Lf = Lt.f
    x = mp(s.L('l3', A=Lf, B=Lf, C=Lf, D=n('X')), Lt); x = mp(x, get2(Lf))      # ~X->Lf
    x = mp(get1(n('X'), Lf, 'X'), x)                                            # (Lf->X)->(~X->X)
    put('l4', ch(x, get2('X')), I(I(Lf, 'X'), 'X'))
    put('K', ch(s.L('l3', A=A, B=A, C=A, D=B), s.L('l4', X=I(B, A))), I(A, I(B, A)))
    # assertion A->((A->B)->B)
    x = ch(s.L('K', A=A, B=n(B)), get1(n(B), A, B)); X = I(I(A, B), B); L2 = get2(B).f
    x = ch(x, get1(I(A, B), I(n(B), B), B)); put('as', ch(x, s.L('l4', A=B, X=X)), I(A, X))
    # exchange
    x = get1(A, I(B, C), C)
    put('ex', ch(x, suf(s.L('as', A=B, B=C), I(A, C))), I(I(A, I(B, C)), I(B, I(A, C))))
    pre2 = lambda H, p: mp(mp(s.L('ex', A=I(H, s.split(p.f)[0]), B=p.f, C=I(H, s.split(p.f)[1])), get1(H, *s.split(p.f))), p)
    # contraction
    X = I(A, B); e = mp(s.L('ex', A=X, B=n(X), C=B), get3(X, B))                # ~X->(X->B)
    x = ch(ch(get1(A, X, B), suf(e, X)), get2(X)); put('co', x, I(I(A, X), X))
    # S
    x = s.L('ex'); y = mp(s.L('ex', A=I(A, B), B=I(B, I(A, C)), C=I(A, I(A, C))), get1(A, B, I(A, C)))
    z = pre2(I(A, B), s.L('co', B=C)); put('S', ch(ch(x, y), z), I(I(A, I(B, C)), I(I(A, B), I(A, C))))
    # N
    x = ch(get1(n(B), n(A), B), suf(get3(A, B), I(n(B), B))); put('N', ch(x, pre2(A, get2(B))), I(I(n(B), n(A)), I(A, B)))

def nicod_to_luk(s):
    """Only substitution and Nicod's rule  X, X/(Y/Z) / Z.  Leaves luk1, luk2, luk3 and three facts on the stroke."""
    n, I, mp = s.neg, s.imp, s.mp
    J = lambda a, b: ('nand', a, b); pi = lambda d: J(d, J(d, d)); St = lambda a, b, e: J(J(e, b), n(J(a, e)))
    ax = lambda a, b, c, d, e: s.ax('Nic', A=a, B=b, C=c, D=d, E=e)
    def imp(p, W, d='D'):               # X/(Y/Z)  gives  (W/Y)/((X/W)/(X/W))
        _, X, (_, Y, Z) = p.f; return mp(ax(X, Y, Z, d, W), p)
    # identity
    P = lambda a, b, c: J(a, J(b, c)); d = 'D'; q = 'G'
    def back(p, a, b, c, dd):           # V/((a/(b/c))/W)  gives  (W/pi(dd))/V
        _, V, (_, P0, W) = p.f; assert P0 == P(a, b, c)
        i1 = imp(ax(a, b, c, dd, 'E'), W)                     # (W/pi)/((P0/W)/(P0/W))
        return mp(imp(i1, V), p)
    def two(a, b, c, dd, e):            # (S/pi(dd))/(a/(b/c))
        return back(ax(a, b, c, q, e), q, q, q, dd)
    p0 = P('A', 'B', 'C')
    big = back(two(p0, St('G1', 'G1', 'E1'), pi('D1'), d, 'E'), 'A', 'B', 'C', d)   # ((B'/C')/pi)/(S'/pi)
    small = two(d, d, d, 'D1', 'E1')                                             # (S/pi(D1))/pi(d)
    want = big.f[1]
    fix = {'G1': d}
    big = s.inst(big, **fix); assert big.f[1] == small.f
    idt = mp(big, small); assert idt.f == pi(d); s.lem['id'] = s.inst(idt, D='A')
    idn = lambda a: s.L('id', A=a)
    s.lem['sw'] = imp(idn('A'), 'B')                          # (B/A)/((A/B)/(A/B)):  B/A -> A/B
    assert s.lem['sw'].f == I(J('B', 'A'), J('A', 'B'))
    flip = lambda p: mp(s.L('sw', B=p.f[1], A=p.f[2]), p)
    def ch(p, r):                       # X->Y, Y->Z / X->Z
        X, Y = s.split(p.f); Y2, Z = s.split(r.f); assert Y == Y2 and p.f == I(X, Y) and r.f == I(Y, Z)
        return mp(imp(p, n(Z)), flip(r))
    def second(p):                      # P/(Q/R) / P/(R/R)
        _, X, (_, Q, R) = p.f
        w = mp(imp(Thm_sw(R, Q), X), p)     # (R/Q)/X
        w = flip(w)                                            # X/(R/Q)
        return mp(imp(w, n(R)), flip(idn(R)))                  # (R/R)/R  gives  X/(R/R)
    Thm_sw = lambda a, b: s.L('sw', B=a, A=b)                  # a/b -> b/a
    s.lem['ax2'] = second(ax('A', 'B', 'C', 'D', 'E'))         # A/(B/C) -> ((E/B) -> (A/E))
    assert s.lem['ax2'].f == I(J('A', J('B', 'C')), I(J('E', 'B'), J('A', 'E')))
    def suf(p, X):                      # U->V / (V->X)->(U->X)
        U, V = s.split(p.f); return ch(Thm_sw(V, n(X)), imp(p, n(X)))
    A, B, C = 'ABC'
    x = s.L('ax2', C=B, E=n(C))                                # (A->B)->(((C/C)/B)->(A->C))
    s.lem['luk1'] = ch(x, suf(Thm_sw(B, n(C)), I(A, C)))
    assert s.lem['luk1'].f == I(I(A, B), I(I(B, C), I(A, C)))
    s.lem['luk2'] = flip(idn(n(A))); assert s.lem['luk2'].f == I(I(n(A), A), A)
    # ~B -> (B/C)
    w = flip(idn(J(B, C)))                                     # ((B/C)(B/C))/(B/C)
    w = second(flip(mp(imp(Thm_sw(C, B), n(J(B, C))), w)))     # .../(C/B), then /(B/B)
    s.lem['nl'] = flip(w); assert s.lem['nl'].f == I(n(B), J(B, C)), text(s.lem['nl'].f)
    y = n(A); w = flip(idn(n(y)))                              # ~~~A -> ~A
    w = mp(imp(w, A), idn(A)) ; w = flip(w)                    # A -> ~~A
    assert w.f == I(A, n(n(A))); s.lem['dn'] = w
    s.lem['luk3'] = ch(w, s.L('nl', B=n(A), C=n(B))); assert s.lem['luk3'].f == I(A, I(n(A), B))
    s.lem['nr'] = ch(s.L('nl', B=B, C=A), Thm_sw(B, A))        # ~B -> (A/B)
    w = flip(idn(n(B)))                                        # ~~B -> B
    s.lem['st'] = ch(imp(w, A), Thm_sw(n(n(B)), A)); assert s.lem['st'].f == I(J(A, B), I(A, n(B)))

def wr_to_KSN(s):
    """From T: (A v A)->A, Add: A->(B v A), Pe: (A v B)->(B v A), Su: (A->B)->((C v A)->(C v B)); X->Y is ~X v Y."""
    O = lambda a, b: ('or', a, b); I, n, mp = s.imp, s.neg, s.mp; A, B, C = 'ABC'
    pre = lambda D, p: mp(s.ax('Su', A=s.split(p.f)[0], B=s.split(p.f)[1], C=D), p)       # X->Y / (DvX)->(DvY)
    ch = lambda p, q: mp(pre(n(s.split(p.f)[0]), q), p)
    pe = lambda a, b: s.ax('Pe', A=a, B=b); ta = lambda a: s.ax('T', A=a); add = lambda a, b: s.ax('Add', A=a, B=b)
    def put(name, t, f): assert t.f == f, (name, text(t.f)); s.lem[name] = t
    put('id', ch(add(A, A), ta(A)), I(A, A))
    put('dni', mp(pe(n(n(A)), n(A)), s.L('id', A=n(A))), I(A, n(n(A))))
    lem = mp(pe(n(A), A), s.L('id'))                                         # A v ~A
    put('dne', mp(pe(A, n(n(n(A)))), mp(pre(A, s.L('dni', A=n(A))), lem)), I(n(n(A)), A))
    put('K', add(A, n(B)), I(A, I(B, A)))
    addr = lambda a, b: ch(add(a, b), pe(b, a))                              # a->(a v b)
    # (A v (B v C)) -> (B v (A v C)), without the associative law
    X = O(B, O(A, C)); x = pre(A, pre(B, add(C, A))); y = pe(A, X)
    z = pre(X, ch(addr(A, C), add(O(A, C), B))); put('ass', ch(ch(ch(x, y), z), ta(X)), I(O(A, O(B, C)), X))
    x = ch(pe(A, O(A, B)), pre(O(A, B), addr(A, B))); put('co', ch(x, ta(O(A, B))), I(O(A, O(A, B)), O(A, B)))
    ex = s.L('ass', A=n(A), B=n(B)); su = s.ax('Su', A=B, B=I(A, C), C=n(A))
    put('S', ch(ch(ex, su), pre(n(I(A, B)), s.L('co', A=n(A), B=C))), I(I(A, I(B, C)), I(I(A, B), I(A, C))))
    put('N', ch(pe(n(n(B)), n(A)), pre(n(A), s.L('dne', A=B))), I(I(n(B), n(A)), I(A, B)))
    put('orl', addr(A, B), I(A, O(A, B))); put('orr', add(B, A), I(B, O(A, B)))
    put('ore', ch(ch(pe(A, B), pre(B, s.L('dni'))), pe(B, n(n(A)))), I(O(A, B), I(n(A), B)))

# ---------- Part 2: completeness from K, S, N ----------
# derivation terms: ('h', formula) | ('t', Thm) | ('m', major, minor, formula)
def fm(t): return t[1] if t[0] == 'h' else t[1].f if t[0] == 't' else t[3]
def app(s, a, *bs):
    for b in bs:
        x, y = s.split(fm(a)); assert x == fm(b)
        a = ('t', s.mp(a[1], b[1])) if a[0] == b[0] == 't' else ('m', a, b, y)
    return a
def lam(s, h, t):                      # deduction theorem
    memo = {}
    def go(t):
        if id(t) in memo: return memo[id(t)][0]
        r = go2(t); memo[id(t)] = (r, t); return r
    def uses(t): return t == ('h', h) if t[0] == 'h' else t[0] == 'm' and (uses(t[1]) or uses(t[2]))
    def go2(t):
        if t == ('h', h):
            i = s.inst(s.lem['I'], A=h); return ('t', i)
        f = fm(t)
        if not uses(t): return app(s, ('t', s.L('K', A=f, B=h)), t)
        a, b = s.split(fm(t[1])); return app(s, ('t', s.L('S', A=h, B=a, C=b)), go(t[1]), go(t[2]))
    return go(t)
def basics(s):
    I, n = s.imp, s.neg; A, B, C = 'ABC'; T = lambda name, **m: ('t', s.L(name, **m)); H = lambda f: ('h', f)
    s.lem['I'] = s.mp(s.mp(s.L('S', B=I(A, A), C=A), s.L('K', B=I(A, A))), s.L('K', B=A))
    def put(name, hyps, body, goal):
        for h in reversed(hyps): body = lam(s, h, body)
        assert body[0] == 't' and body[1].f == goal, name; s.lem[name] = body[1]
    ap = lambda *a: app(s, *a)
    put('efq', [n(A)], ap(T('N', A=A, B=B), ap(T('K', A=n(A), B=n(B)), H(n(A)))), I(n(A), I(A, B)))
    h = n(n(A)); put('DNE', [h], ap(ap(T('N', A=h, B=A), ap(T('efq', A=n(A), B=n(h)), H(h))), H(h)), I(h, A))
    put('DNI', [], ap(T('N', A=A, B=h), T('DNE', A=n(A))), I(A, h))
    g = n(n(I(A, B))); b = ap(T('DNI', A=B), ap(ap(T('DNE', A=I(A, B)), H(g)), H(A)))
    put('nimp', [A], ap(T('N', B=n(I(A, B)), A=n(B)), lam(s, g, b)), I(A, I(n(B), n(I(A, B)))))
    b = ap(T('DNI', A=B), ap(H(I(A, B)), ap(T('DNE'), H(n(n(A))))))
    put('cp', [I(A, B)], ap(T('N', A=n(B), B=n(A)), lam(s, n(n(A)), b)), I(I(A, B), I(n(B), n(A))))
    f, g = I(A, C), I(n(A), C); c = ap(H(g), ap(ap(T('cp', B=C), H(f)), H(n(C)))); t = I(A, A)
    b = lam(s, n(C), ap(T('efq', A=C, B=n(t)), H(n(C)), c))
    put('cases', [f, g], ap(T('N', A=t, B=C), b, T('I')), I(f, I(g, C)))
    # tables: X^x -> (Y^y -> (X*Y)^v)
    s.tab = {}
    def tab(op, x, y, body, v):
        X, Y = (A if x else n(A)), (B if y else n(B)); F = ('%s' % op, A, B); g = F if v else n(F)
        t = lam(s, X, lam(s, Y, body)); assert t[0] == 't' and t[1].f == I(X, I(Y, g)), (op, x, y); s.tab[op, x, y] = t[1]
    a, na, b, nb = H(A), H(n(A)), H(B), H(n(B))
    if s.mode == 'imp':
        for y in (1, 0): tab('imp', 0, y, ap(T('efq'), na), 1)
        tab('imp', 1, 1, ap(T('K', A=B, B=A), b), 1); tab('imp', 1, 0, ap(T('nimp'), a, nb), 0)
    if s.mode == 'or':
        for y in (1, 0): tab('or', 1, y, ap(T('orl'), a), 1)
        tab('or', 0, 1, ap(T('orr'), b), 1); F = ('or', A, B)
        k = lam(s, F, ap(T('ore'), H(F), na)); tab('or', 0, 0, ap(T('cp', A=F, B=B), k, nb), 0)
    if s.mode == 'nand':
        for y in (1, 0): tab('nand', 0, y, ap(T('nl', B=A, C=B), na), 1)
        tab('nand', 1, 0, ap(T('nr'), nb), 1); F = ('nand', A, B)
        k = lam(s, F, ap(T('st'), H(F), a)); tab('nand', 1, 1, ap(T('cp', A=F, B=n(B)), k, ap(T('DNI', A=B), b)), 0)
def kalmar(s, f):
    """A derivation of f in the system s, for any identical f in its signs."""
    ls = sorted(letters(f)); T = lambda t: ('t', t); n = s.neg
    def row(v):
        memo = {}
        def go(g):                       # derivation of g or of ~g from the literals
            if g in memo: return memo[g]
            if isinstance(g, str): r = ('h', g if v[g] else n(g))
            elif g[0] == 'not':
                r = go(g[1])
                if value(g[1], v): r = app(s, T(s.L('DNI', A=g[1])), r)
            else:
                x, y = bool(value(g[1], v)), bool(value(g[2], v))
                r = app(s, T(s.inst(s.tab[g[0], x, y], A=g[1], B=g[2])), go(g[1]), go(g[2]))
            memo[g] = r; return r
        return go(f)
    def elim(i, v):
        if i == len(ls): return row(v)
        p = ls[i]; a = lam(s, p, elim(i + 1, {**v, p: True})); b = lam(s, n(p), elim(i + 1, {**v, p: False}))
        return app(s, T(s.L('cases', A=p, C=f)), a, b)
    r = elim(0, {}); assert r[0] == 't' and r[1].f == f, "not identical"; return r[1]
