"""Referee's own checks.  Uses none of the first reader's code.
Formulas: letter (str) | ('N',x) | ('I',x,y) | ('O',x,y) | ('D',x,y)  (bar, arrow, or, stroke).
A theorem object comes into being only as an axiom instance, by substitution, or by detachment."""
import os, re, itertools
HERE = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.join(HERE, "..")
cnt = [0, 0]
def J(msg):
    def deco(fn):
        cnt[0] += 1
        try: r = fn(); ok = r is not False
        except Exception as e: ok, r = False, f"{type(e).__name__} {str(e)[:100]}"
        cnt[1] += ok
        print(f"J{cnt[0]:02d} {'PASS' if ok else 'FAIL'} {msg}" + (f" [{r}]" if isinstance(r, str) else ""))
    return deco
def sb(f, m): return m.get(f, f) if isinstance(f, str) else (f[0],) + tuple(sb(x, m) for x in f[1:])
def lets(f): return {f} if isinstance(f, str) else set().union(*map(lets, f[1:]))
def val(f, v):
    if isinstance(f, str): return v[f]
    if f[0] == 'N': return not val(f[1], v)
    a, b = val(f[1], v), val(f[2], v)
    return {'I': (not a) or b, 'O': a or b, 'D': not (a and b)}[f[0]]
def rows(f):
    L = sorted(lets(f)); return [dict(zip(L, r)) for r in itertools.product((True, False), repeat=len(L))]
def taut(f): return all(val(f, v) for v in rows(f))
def parse(s):
    i = 0
    def go():
        nonlocal i
        if s[i] == '~': i += 1; return ('N', go())
        if s[i] == '(':
            i += 1; a = go()
            for t, o in (('->', 'I'), (' v ', 'O'), ('/', 'D')):
                if s.startswith(t, i): i += len(t); break
            else: raise ValueError(s[i:i+9])
            b = go(); assert s[i] == ')'; i += 1; return (o, a, b)
        m = re.compile(r'[A-Z]\d?').match(s, i); i = m.end(); return m.group()
    f = go(); assert i == len(s); return f
class T:                      # theorem
    __slots__ = 'f',
class Sys:
    def __init__(s, mode, axs): s.mode = mode; s.axs = axs
    def n(s, a): return ('D', a, a) if s.mode == 'D' else ('N', a)
    def i(s, a, b): return ('I', a, b) if s.mode == 'I' else ('O', ('N', a), b) if s.mode == 'O' else ('D', a, ('D', b, b))
    def ax(s, k, **m): t = T(); t.f = sb(s.axs[k], m); return t
    def sub(s, t, **m): u = T(); u.f = sb(t.f, m); return u
    def mp(s, M, m):
        f = M.f; u = T()
        if s.mode == 'I': assert f[0] == 'I' and f[1] == m.f; u.f = f[2]
        elif s.mode == 'O': assert f[0] == 'O' and f[1] == ('N', m.f); u.f = f[2]
        else: assert f[0] == 'D' and f[1] == m.f and f[2][0] == 'D', "Nicod's rule"; u.f = f[2][2]
        return u
    def sp(s, f):
        if s.mode == 'O': assert f[1][0] == 'N'; return f[1][1], f[2]
        if s.mode == 'D': assert f[2][1] == f[2][2]; return f[1], f[2][1]
        return f[1], f[2]
def eq(t, f): assert t.f == f, "not the formula claimed"; return t
G = parse("(((A->(B->A))->(((~C->(Q->~P))->((C->(Q->R))->((P->Q)->(P->R))))->T))->(U->T))")
NIC = parse("((A/(B/C))/((D/(D/D))/((E/B)/((A/E)/(A/E)))))")
LUK = {'1': parse("((A->B)->((B->C)->(A->C)))"), '2': parse("(A->(~A->B))"), '3': parse("((~A->A)->A)")}
WR = {'T': parse("(~(A v A) v A)"), 'A': parse("(~A v (B v A))"), 'P': parse("(~(A v B) v (B v A))"), 'S': parse("(~(~A v B) v (~(C v A) v (C v B)))")}
sG, sN, sL, sW = Sys('I', {'G': G}), Sys('D', {'X': NIC}), Sys('I', LUK), Sys('O', WR)
def KSN(s):
    i, n = s.i, s.n
    return dict(K=i('A', i('B', 'A')), S=i(i('A', i('B', 'C')), i(i('A', 'B'), i('A', 'C'))), N=i(i(n('B'), n('A')), i('A', 'B')))

@J("the formulas the proof starts from are identical (long formula, Nicod's, Lukasiewicz's three, the four of W.-R.); K, S, N too")
def _(): return all(map(taut, [G, NIC, *LUK.values(), *WR.values(), *KSN(sG).values()]))

def ch(s, p, q):              # chain from K, S
    x, y = s.sp(p.f); y2, z = s.sp(q.f); assert y == y2
    return s.mp(s.mp(s.sub(s.S, A=x, B=y, C=z), s.mp(s.sub(s.K, A=q.f, B=x), q)), p)
# ---- the written steps of section 1, by hand
@J("section 1 redone by hand from the text: steps 1-6 give K, F, S, N from the long formula")
def _():
    s, i, n = sG, sG.i, sG.n; K0, F = G[1][1], G[1][2][1]
    st1 = s.ax('G', T=K0); K1 = i(K0, i(F, K0)); assert st1.f == i(K1, i('U', K0))
    st2 = eq(s.ax('G', A=K0, B=F, T=K0), i(i(K1, i(F, K0)), i('U', K0)))
    UK = s.mp(st2, s.sub(st1, U=F)); s.K = eq(s.mp(s.sub(UK, U=UK.f), UK), K0)
    k = s.sub(s.K, A=F, B='W'); g = s.mp(s.ax('G', T=i('W', F)), s.mp(s.sub(s.K, A=k.f, B=K0), k))
    s.F = eq(s.mp(s.mp(s.sub(g, U=k.f, W=k.f), k), k), F)
    s.S = s.sub(s.mp(s.sub(s.F, C='P'), s.sub(s.K, A=n('P'), B='Q')), P='A', Q='B', R='C'); eq(s.S, KSN(s)['S'])
    t = i('X', i('Y', 'X')); f = s.sub(s.F, C='B', Q=t, R='B', P='A'); H = i(n('B'), n('A'))
    pre = s.mp(s.sub(s.S, A=n('B'), B=n('A'), C=i(t, n('A'))), s.mp(s.sub(s.K, A=i(n('A'), i(t, n('A'))), B=n('B')), s.sub(s.K, A=n('A'), B=t)))
    c = ch(s, pre, f); At = s.mp(s.sub(s.K, A=t, B='A'), s.sub(s.K, A='X', B='Y'))
    for q in (s.sub(s.K, A='B', B=t), At):
        h, r = s.sp(c.f); y, z = s.sp(r)
        c = s.mp(s.mp(s.sub(s.S, A=h, B=y, C=z), c), s.mp(s.sub(s.K, A=y, B=h), q))
    s.N = eq(c, KSN(s)['N'])

D = lambda a, b: ('D', a, b)
pi = lambda d: D(d, D(d, d)); Sig = lambda a, b, e: D(D(e, b), D(D(a, e), D(a, e)))
s = sN
def r1(p, W): _, X, (_, Y, Z) = p.f; return s.mp(s.ax('X', A=X, B=Y, C=Z, E=W), p)
def r2(p, d='D'):
    _, V, (_, P, W) = p.f; _, a, (_, b, c) = P
    return eq(s.mp(r1(r1(s.ax('X', A=a, B=b, C=c, D=d), W), V), p), D(D(W, pi(d)), V))
def three(a, b, c, e, d): return eq(r2(s.ax('X', A=a, B=b, C=c, E=e, D='D2'), d), D(D(Sig(a, b, e), pi(d)), D(a, D(b, c))))
@J("section 2, steps 1-4 as written, step 4 with a single letter for Sigma_1 (it does hold for any formula)")
def _():
    X = D(D('A', D('B', 'C')), D('S1', pi('D1')))
    s.four = r2(three('S2', 'S2', 'S2', 'E', 'D') and three(X[1], 'S1', pi('D1'), 'E', 'D'))
    eq(s.four, D(D(D('S1', pi('D1')), pi('D')), D(Sig(X[1], 'S1', 'E'), pi('D'))))
@J("section 2, step 5: for a Sigma_1 that is any formula the line (Sigma_1/pi)/pi is NOT identical, so it is no case of 3")
def _():
    f = D(D('S1', pi('D1')), pi('D')); bad = [v for v in rows(f) if not val(f, v)]
    assert bad and all(not v['S1'] for v in bad); assert not taut(sb(f, {'S1': D('A', pi('A'))}))
@J("section 2, step 5 mended: Sigma_1 := (E1/D)/((D/E1)/(D/E1)) makes it the case P:=pi(D) of 3; detached: D/(D/D)")
def _():
    c3 = three('D', 'D', 'D', 'E1', 'D1'); s.idn = eq(s.mp(s.sub(s.four, S1=Sig('D', 'D', 'E1')), c3), pi('D'))
def idn(a): return s.sub(s.idn, D=a)
def sw(b, a): return eq(s.sub(r1(idn('A'), 'B'), A=a, B=b), s.i(D(b, a), D(a, b)))
def fl(p): return s.mp(sw(p.f[1], p.f[2]), p)
def cN(p, q): z = s.sp(q.f)[1]; return s.mp(r1(p, s.n(z)), fl(q))
def right(p): _, X, (_, Q, R) = p.f; return eq(s.mp(r1(fl(s.mp(r1(sw(R, Q), X), p)), s.n(R)), fl(idn(R))), s.i(X, R))
def left(p): _, X, (_, Q, R) = p.f; return eq(right(fl(s.mp(r1(sw(R, Q), X), p))), s.i(X, Q))
@J("section 2, steps 6-8: X->Z and X->Y from X/(Y/Z), Lukasiewicz's three, the three stroke lemmas, all from 5 and rule (i)")
def _():
    i, n = s.i, s.n; A, B, C = 'ABC'
    ax = right(s.ax('X')); eq(ax, i(D(A, D(B, C)), i(D('E', B), D(A, 'E')))); left(s.ax('X'))
    x = s.sub(ax, C=B, E=n(C)); w = sw(B, n(C)); AC = i(A, C)
    s.l1 = eq(cN(x, cN(sw(D(n(C), B), n(AC)), r1(w, n(AC)))), sb(i(i(A, B), i(i(B, C), i(A, C))), {}))
    s.l3 = eq(fl(idn(n(A))), i(i(n(A), A), A))
    # not-(A/B) -> A and -> B, turned round
    u = fl(idn(D(A, B))); s.nr = eq(fl(eq(right(u), i(n(D(A, B)), B))), i(n(B), D(A, B))); s.nl = eq(fl(left(u)), i(n(A), D(A, B)))
    dne = fl(idn(n(A))); dne = eq(dne, i(n(n(A)), A)); s.dn = eq(fl(s.mp(r1(s.sub(dne, A=n(A)), A), idn(A))), i(A, n(n(A))))
    s.l2 = eq(cN(s.dn, s.sub(s.nl, A=n(A), B=n(B))), i(A, i(n(A), B)))
    s.st = eq(cN(r1(s.sub(dne, A=B), A), sw(n(n(B)), A)), i(D(A, B), i(A, n(B))))

# ---- proofs.txt read and decided by a second program
def readproofs():
    out, cur, mode, axs, L, n = {}, None, None, None, None, 0
    for ln in open(os.path.join(BASE, "proof/checks/proofs.txt"), encoding="utf8"):
        ln = ln.rstrip("\n")
        if ln.startswith("== "):
            cur, a = re.match(r"== (.*?): axioms (.*)", ln).groups(); axs = {k: parse(f) for k, f in (x.split(": ") for x in a.split("; "))}
            L, mode = [None], {'N': 'D', 'W': 'O'}.get(cur[0], 'I'); out[cur] = (axs, {}); continue
        m = re.match(r"\s+(\w) is line (\d+)", ln)
        if m: out[cur][1][m[1]] = L[int(m[2])]; continue
        k, f, why = re.match(r"(\d+)\. (.*?)   \[(.*)\]$", ln).groups(); f = parse(f); assert int(k) == len(L); n += 1
        if why.startswith("axiom"): ok = f == axs[why[6:]]
        elif ", put " in why:
            a, b = why.split(", put "); ok = f == sb(L[int(a)], {x.split(":=")[0]: parse(x.split(":=")[1]) for x in b.split(", ")})
        else:
            a, b = map(int, re.match(r"(\d+), detached with (\d+)", why).groups()); M, m_ = L[a], L[b]
            ok = {'I': lambda: M == ('I', m_, f), 'O': lambda: M == ('O', ('N', m_), f), 'D': lambda: M[1] == m_ and M[2][0] == 'D' and M[2][2] == f}[mode]()
        assert ok, (cur, k); L.append(f)
    return out, n
@J("proof/checks/proofs.txt: every line decided by my own reader; axioms are the page's; K, S, N reached in all four systems")
def _():
    out, n = readproofs()
    for (nm, (axs, got)), sy in zip(out.items(), (sG, sL, sN, sW)):
        assert set(axs.values()) == set(sy.axs.values()) and got == KSN(sy), nm
        if sy is not sG:
            for k in 'KSN': t = T(); t.f = got[k]; setattr(sy, k, t)
    return f"{n} lines"

# ---- section 4 by another construction: sequents h1->(h2->...->f), no deduction-theorem algorithm
def imps(s, g, f):
    for h in reversed(g): f = s.i(h, f)
    return f
def lift(s, g, x, y):                       # (g=>(x->y)) -> ((g=>x)->(g=>y))
    if not g: return s.I(s.i(x, y))
    h, m = g[0], lift(s, g[1:], x, y); X, YZ = s.sp(m.f); Y, Z = s.sp(YZ)
    a = s.mp(s.sub(s.S, A=h, B=X, C=YZ), s.mp(s.sub(s.K, A=m.f, B=h), m)); return ch(s, a, s.sub(s.S, A=h, B=Y, C=Z))
class Ctx:
    def __init__(c, s, g): c.s, c.g = s, g; c.m = {}
    def th(c, t):
        for h in reversed(c.g): t = c.s.mp(c.s.sub(c.s.K, A=t.f, B=h), t)
        return t
    def hyp(c, h):
        s, k = c.s, c.g.index(h); t = s.I(h)
        for g in reversed(c.g[k+1:]):        # h->X  to  h->(g->X)
            X = s.sp(t.f)[1]; t = ch(s, t, s.sub(s.K, A=X, B=g))
        for g in reversed(c.g[:k]): t = s.mp(s.sub(s.K, A=t.f, B=g), t)
        return t
    def ap(c, x, y, p, q):                   # g=>(x->y), g=>x
        return c.s.mp(c.s.mp(lift(c.s, c.g, x, y), p), q)
    def use(c, t, *ps):                      # theorem t: x1->(x2->..), arguments in the context
        p = c.th(t); f = t.f
        for q in ps: x, y = c.s.sp(f); p = c.ap(x, y, p, q); f = y
        return p
def lemmas(s):
    i, n, A, B, C = s.i, s.n, 'A', 'B', 'C'
    skk = s.mp(s.mp(s.sub(s.S, B=i(A, A), C=A), s.sub(s.K, B=i(A, A))), s.sub(s.K, B=A)); s.I = lambda a: s.sub(skk, A=a)
    N = lambda a, b: s.sub(s.N, A=a, B=b); K = lambda a, b: s.sub(s.K, A=a, B=b)
    c = Ctx(s, [n(A)]); efq = eq(c.use(N(A, B), c.use(K(n(A), n(B)), c.hyp(n(A)))), i(n(A), i(A, B)))
    g = n(n(A)); c = Ctx(s, [g]); dne = eq(c.ap(g, A, c.use(N(g, A), c.use(s.sub(efq, A=n(A), B=n(g)), c.hyp(g))), c.hyp(g)), i(g, A))
    s.dni = eq(s.mp(N(A, g), s.sub(dne, A=n(A))), i(A, g))
    h = i(A, B); c = Ctx(s, [h, g]); x = c.use(s.sub(s.dni, A=B), c.ap(A, B, c.hyp(h), c.use(dne, c.hyp(g))))
    c = Ctx(s, [h]); cp = eq(c.use(N(n(B), n(A)), x), i(h, i(n(B), n(A))))
    c = Ctx(s, [A, h]); x = c.ap(A, B, c.hyp(h), c.hyp(A)); nimp = eq(Ctx(s, [A]).use(s.sub(cp, A=h), x), i(A, i(n(B), n(h))))
    p, q, r, t = i(A, C), i(n(A), C), n(C), i(A, A); c = Ctx(s, [p, q, r])
    f = c.ap(n(A), C, c.hyp(q), c.use(s.sub(cp, B=C), c.hyp(p), c.hyp(r))); x = c.use(s.sub(efq, A=C, B=n(t)), c.hyp(r), f)
    c = Ctx(s, [p, q]); s.cases = eq(c.ap(t, C, c.use(N(t, C), x), c.th(s.I(A))), i(p, i(q, C)))
    s.tab = {}
    def tab(o, a, b, t):
        F = (o, A, B); eq(t, i(A if a else n(A), i(B if b else n(B), F if val(F, {'A': a, 'B': b}) else n(F)))); s.tab[o, a, b] = t
    if s.mode == 'I':
        tab('I', 0, 0, ctxt(s, n(A), n(B), lambda c: c.use(efq, c.hyp(n(A))))); tab('I', 0, 1, ctxt(s, n(A), B, lambda c: c.use(efq, c.hyp(n(A)))))
        tab('I', 1, 1, ctxt(s, A, B, lambda c: c.use(K(B, A), c.hyp(B)))); tab('I', 1, 0, nimp)
    if s.mode == 'D':
        for b, Y in ((0, n(B)), (1, B)): tab('D', 0, b, ctxt(s, n(A), Y, lambda c: c.use(s.nl, c.hyp(n(A)))))
        tab('D', 1, 0, ctxt(s, A, n(B), lambda c: c.use(s.nr, c.hyp(n(B))))); F = D(A, B)
        c = Ctx(s, [A, F]); x = c.use(s.st, c.hyp(F), c.hyp(A)); c = Ctx(s, [A, B]); x = weak(s, [A], B, i(F, n(B)), x)
        tab('D', 1, 1, c.use(s.sub(cp, A=F, B=n(B)), x, c.use(s.sub(s.dni, A=B), c.hyp(B))))
    if s.mode == 'O':
        O = lambda a, b: ('O', a, b); orr = s.ax('A', A=B, B=A); orl = ch(s, s.ax('A'), s.ax('P', A=B, B=A)); eq(orl, i(A, O(A, B)))
        for b, Y in ((0, n(B)), (1, B)): tab('O', 1, b, ctxt(s, A, Y, lambda c: c.use(orl, c.hyp(A))))
        tab('O', 0, 1, ctxt(s, n(A), B, lambda c: c.use(orr, c.hyp(B)))); F = O(A, B)
        ore = eq(ch(s, ch(s, s.ax('P'), s.mp(s.ax('S', A=A, B=g, C=B), s.dni)), s.ax('P', A=B, B=g)), i(F, i(n(A), B)))
        c = Ctx(s, [n(A), F]); x = c.use(ore, c.hyp(F), c.hyp(n(A))); tab('O', 0, 0, Ctx(s, [n(A)]).use(s.sub(cp, A=F), x))
def ctxt(s, x, y, fn): return fn(Ctx(s, [x, y]))
def weak(s, g, h, f, t):                     # g=>f  to  g=>(h->f)
    return Ctx(s, g).use(s.sub(s.K, A=f, B=h), t)
def prove(s, f):
    L = sorted(lets(f)); n = s.n
    def leaf(v):
        c = Ctx(s, [p if v[p] else n(p) for p in L]); memo = {}
        def go(x):
            if x in memo: return memo[x]
            if isinstance(x, str): r = c.hyp(x if v[x] else n(x))
            elif x[0] == 'N': r = c.use(s.sub(s.dni, A=x[1]), go(x[1])) if val(x[1], v) else go(x[1])
            else: r = c.use(s.sub(s.tab[x[0], int(val(x[1], v)), int(val(x[2], v))], A=x[1], B=x[2]), go(x[1]), go(x[2]))
            memo[x] = r; return r
        return go(f)
    R = {tuple(r): leaf(dict(zip(L, r))) for r in itertools.product((1, 0), repeat=len(L))}
    for k in range(len(L)):
        N_ = {}
        for r in itertools.product((1, 0), repeat=len(L) - k - 1):
            a, b = R[(1,) + r], R[(0,) + r]; X = s.sp(a.f)[1]; N_[r] = s.mp(s.mp(s.sub(s.cases, A=L[k], C=X), a), b)
        R = N_
    return eq(R[()], f)
@J("section 4(b), (d): double negation, proof by cases, the four cases of ->, stroke, v, derived again by my own sequent construction")
def _():
    for sy in (sG, sN, sL, sW): lemmas(sy); assert len(sy.tab) == 4
def small(o, un, L, k):
    by = [list(L)]
    for m in range(1, k + 1): by.append([('N', x) for x in by[-1] if un] + [(o, x, y) for j in range(m) for x in by[j] for y in by[m-1-j]])
    return [f for b in by for f in b]
for nm, sy, o, un, k in (("long formula", sG, 'I', 1, 3), ("Nicod", sN, 'D', 0, 4), ("Lukasiewicz", sL, 'I', 1, 3), ("Whitehead-Russell", sW, 'O', 1, 3)):
    @J(f"{nm}: a proof from the axiom(s) alone for every identical formula in A, B, C with at most {k} connectives; 60 that are not identical are refused")
    def _():
        fs = small(o, un, "ABC", k); ts = [f for f in fs if taut(f)]
        for f in ts: prove(sy, f)
        no = 0
        for f in [f for f in fs if not taut(f)][:60]:
            try: prove(sy, f)
            except AssertionError: no += 1
        assert no == 60; return f"{len(ts)} of {len(fs)}"
@J("four letters: Peirce-like and exchange formulas, and the long formula's F, proved in the long system; Nicod's axiom shape in the stroke")
def _():
    for t in ("((A->(B->(C->E)))->(C->(B->(A->E))))", "(((A->B)->A)->((C->E)->A))", "((~C->(Q->~P))->((C->(Q->R))->((P->Q)->(P->R))))"): prove(sG, parse(t))
    prove(sN, NIC)
@J("section 4(a): with substitution allowed on hypotheses the claim fails (A gives B by substitution, A->B is not identical)")
def _(): return sb('A', {'A': 'B'}) == 'B' and not taut(('I', 'A', 'B'))
print(f"{cnt[1]} of {cnt[0]} pass")
