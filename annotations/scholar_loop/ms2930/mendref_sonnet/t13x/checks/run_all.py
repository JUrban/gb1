"""Referee's own checks. No code of the first reader is imported; proof/checks/proofs.txt is read as data."""
import os, re, itertools
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
n_ = 0
def rep(ok, msg):
    global n_; n_ += 1; print(f"J{n_:02d} {'PASS' if ok else 'FAIL'} {msg}")

# formulas: letter | ('~',x) | ('>',x,y) | ('v',x,y) | ('/',x,y)
def parse(s):
    toks = re.findall(r"->|[()~/v]|[A-Z][0-9]*", s); i = 0
    def unit():
        nonlocal i
        t = toks[i]; i += 1
        if t == '~': return ('~', unit())
        if t == '(':
            a = unit()
            if toks[i] == ')': i += 1; return a
            o = {'->': '>', 'v': 'v', '/': '/'}[toks[i]]; i += 1; b = unit(); assert toks[i] == ')'; i += 1
            return (o, a, b)
        assert t[0].isupper(); return t
    f = unit(); assert i == len(toks), s; return f
def val(f, v):
    if isinstance(f, str): return v[f]
    if f[0] == '~': return not val(f[1], v)
    a, b = val(f[1], v), val(f[2], v)
    return (not a or b) if f[0] == '>' else (a or b) if f[0] == 'v' else not (a and b)
def lets(f): return {f} if isinstance(f, str) else set().union(*map(lets, f[1:]))
def taut(f):
    L = sorted(lets(f)); return all(val(f, dict(zip(L, r))) for r in itertools.product((0, 1), repeat=len(L)))
def sub(f, m): return m.get(f, f) if isinstance(f, str) else (f[0],) + tuple(sub(x, m) for x in f[1:])

# ---- the page's formulas, typed here from the photograph
F = "((~C->(Q->~P))->((C->(Q->R))->((P->Q)->(P->R))))"
AX = {'long': {'G': "(((A->(B->A))->(%s->T))->(U->T))" % F},
      'Lukasiewicz': {'L1': "((A->B)->((B->C)->(A->C)))", 'L2': "((~A->A)->A)", 'L3': "(A->(~A->B))"},
      'Nicod': {'Nic': "((A/(B/C))/((D/(D/D))/((E/B)/((A/E)/(A/E)))))"},
      'Whitehead-Russell': {'T': "(~(AvA)vA)", 'Add': "(~Av(BvA))", 'Pe': "(~(AvB)v(BvA))", 'Su': "(~(~AvB)v(~(CvA)v(CvB)))"}}
AX = {s: {k: parse(f) for k, f in d.items()} for s, d in AX.items()}

# ---- calculus
def neg(s, a): return ('/', a, a) if s == 'Nicod' else ('~', a)
def imp(s, a, b):
    return ('/', a, ('/', b, b)) if s == 'Nicod' else ('v', ('~', a), b) if s == 'Whitehead-Russell' else ('>', a, b)
def detach(s, M, m):
    if s == 'Nicod':
        assert M[0] == '/' and M[1] == m and M[2][0] == '/', "not Nicod's rule"; return M[2][2]
    if s == 'Whitehead-Russell': assert M[0] == 'v' and M[1] == ('~', m); return M[2]
    assert M[0] == '>' and M[1] == m, ("detach", M, m); return M[2]

rep(all(taut(f) for d in AX.values() for f in d.values()), "the page's axioms of the four systems (r13 bracketed as in the ink) are identical")

# ---- replay of the first reader's listed proofs with this checker
got = {}
def replay_file():
    s = None; lines = {}; count = 0
    for row in open(os.path.join(ROOT, "proof", "checks", "proofs.txt"), encoding="utf8").read().splitlines():
        h = re.match(r"== ([\w-]+):", row)
        if h: s = h.group(1); lines = {}; got[s] = {}; continue
        h = re.match(r"\s+(\w) is line (\d+)", row)
        if h: got[s][h.group(1)] = lines[int(h.group(2))]; continue
        h = re.match(r"(\d+)\. (.*?)\s+\[(.*)\]$", row)
        no, f, why = int(h.group(1)), parse(h.group(2)), h.group(3)
        if why.startswith("axiom "): assert f == AX[s][why[6:]], (s, no)
        elif "detached with" in why:
            a, b = map(int, re.match(r"(\d+), detached with (\d+)", why).groups()); assert detach(s, lines[a], lines[b]) == f, (s, no)
        else:
            a, rest = re.match(r"(\d+), put (.*)$", why).groups()
            m = {p.split(":=")[0].strip(): parse(p.split(":=")[1]) for p in rest.split(", ")}
            assert sub(lines[int(a)], m) == f, (s, no)
        assert no == len(lines) + 1; lines[no] = f; count += 1
    for s in AX:
        A, B, C = "ABC"; I = lambda a, b: imp(s, a, b)
        assert got[s]['K'] == I(A, I(B, A)) and got[s]['S'] == I(I(A, I(B, C)), I(I(A, B), I(A, C))) and got[s]['N'] == I(I(neg(s, B), neg(s, A)), I(A, B))
    return count
try: c = replay_file(); rep(True, f"proofs.txt replayed by separate code from the page's axioms: {c} lines, K, S, N reached in all four systems")
except Exception as e: rep(False, f"replay of proofs.txt: {str(e)[:150]}")

# ---- proof objects
class P:
    def __init__(p, f): p.f = f
class Sys:
    def __init__(y, name, axioms): y.s, y.ax = name, axioms
    def A(y, k, **m): return P(sub(y.ax[k], m))           # substitution in an axiom or theorem
    def sub(y, p, **m): return P(sub(p.f, m))             # only used on theorems, never on hypotheses
    def mp(y, M, m): return P(detach(y.s, M.f, m.f))

# ---- answer section 1, steps 1-6, as written
def sec1():
    y = Sys('long', AX['long']); I = lambda a, b: ('>', a, b); n = lambda a: ('~', a)
    K = I('A', I('B', 'A')); Fm = parse(F)
    s1 = y.A('G', T=K); K1 = I(K, I(Fm, K)); assert s1.f == I(K1, I('U', K))
    s2 = y.A('G', A=K, B=Fm, T=K); s3a = y.sub(s1, U=Fm); uk = y.mp(s2, s3a); assert uk.f == I('U', K)
    k = y.mp(y.sub(uk, U=uk.f), uk); assert k.f == K
    Kc = lambda a, b: y.sub(k, A=a, B=b)
    fwf = Kc(Fm, 'W'); kfwf = y.mp(Kc(fwf.f, K), fwf)
    u = y.mp(y.A('G', T=I('W', Fm)), kfwf); assert u.f == I('U', I('W', Fm))
    f = y.mp(y.mp(y.sub(u, U=K, W=K), k), k); assert f.f == Fm
    S = y.mp(y.sub(f, C='P'), Kc(n('P'), 'Q'))
    s = lambda a, b, c: y.sub(S, P=a, Q=b, R=c)
    assert S.f == I(I('P', I('Q', 'R')), I(I('P', 'Q'), I('P', 'R')))
    t = K; nA, nB = n('A'), n('B'); H = I(nB, nA); AB = I('A', 'B')
    F6 = y.sub(f, C='B', R='B', P='A', Q=t); M1 = I(nB, I(t, nA)); M2 = I('B', I(t, 'B')); M3 = I('A', t)
    assert F6.f == I(M1, I(M2, I(M3, AB)))
    a = Kc(nA, t); b = y.mp(Kc(a.f, nB), a); hm1 = y.mp(s(nB, nA, I(t, nA)), b); assert hm1.f == I(H, M1)
    m2 = Kc('B', t); m3 = y.mp(Kc(t, 'A'), k); assert m2.f == M2 and m3.f == M3
    lift = lambda p: y.mp(Kc(p.f, H), p)
    cur = lift(F6)
    for X in (hm1, lift(m2), lift(m3)):
        x, rest = cur.f[2][1], cur.f[2][2]; assert X.f == I(H, x)
        cur = y.mp(y.mp(s(H, x, rest), cur), X)
    assert cur.f == I(H, AB); return True
try: rep(sec1(), "section 1, steps 1-6 rebuilt in my own code exactly as written: K, F, S, N from G")
except Exception as e: rep(False, f"section 1: {str(e)[:150]}")

# ---- answer section 2, steps 1-8
J = lambda a, b: ('/', a, b); pi = lambda d: J(d, J(d, d))
Sg = lambda a, b, e: J(J(e, b), J(J(a, e), J(a, e)))
y = Sys('Nicod', AX['Nicod']); I = lambda a, b: imp('Nicod', a, b); ng = lambda a: J(a, a)
ax = lambda a, b, c, d, e: y.A('Nic', A=a, B=b, C=c, D=d, E=e)
def one(p, w):                      # (i): X/(Y/Z) gives (W/Y)/((X/W)/(X/W))
    X, (_, Y, Z) = p.f[1], p.f[2]; r = y.mp(ax(X, Y, Z, 'D', w), p); assert r.f == J(J(w, Y), J(J(X, w), J(X, w))); return r
def two(p, dd='D'):                      # (ii): V/(P/W) gives (W/pi)/V
    V, Pp, W = p.f[1], p.f[2][1], p.f[2][2]; a, b, c = Pp[1], Pp[2][1], Pp[2][2]
    r = y.mp(one(one(ax(a, b, c, dd, 'E'), W), V), p); assert r.f == J(J(W, pi(dd)), V); return r
def three(a, b, c, e):              # (Sigma/pi(D))/(a/(b/c)); the letter D of pi is then free
    r = two(ax(a, b, c, 'D', e)); assert r.f == J(J(Sg(a, b, e), pi('D')), J(a, J(b, c))); return r
def four(S1, d1):                   # step 4: P := (A/(B/C))/(S1/pi(d1)) in 3, then (ii)
    A0 = J('A', J('B', 'C'))
    return two(two(ax(A0, S1, pi(d1), 'D', 'E'))), Sg(A0, S1, 'E')
S1 = Sg('D', 'D', 'E'); major, Sp = four(S1, 'H')
D = 'D'
def sec2_5():
    D = 'D'
    minor = two(ax(D, D, D, 'G', 'E'), 'H')          # 3 with A,B,C := D, and H for the D of its pi
    assert minor.f == J(J(S1, pi('H')), pi(D))
    return y.mp(major, minor)
try:
    idD = sec2_5(); rep(idD.f == pi(D), "section 2, steps 1-5 rebuilt in my own code: D/(D/D) from Nicod's formula by his rule")
except Exception as e: rep(False, f"section 2 steps 1-5: {type(e).__name__} {str(e)[:150]}")

# step 4 read literally: Sigma as defined at the head of the section
lit = J(J(J('X', pi('H')), pi('D')), J(Sg('A', 'B', 'E'), pi('D')))
rep((not taut(lit)) and major.f == J(J(J(S1, pi('H')), pi('D')), J(Sp, pi('D'))) and Sp != Sg('A', 'B', 'E'),
    "step 4: with Sigma=(E/B)/((A/E)/(A/E)) as defined the formula is NOT identical; it holds with the Sigma of the new P, (E/S1)/((P/E)/(P/E))")

lem = {}
def sec2_68():
    idt = lambda a: y.sub(idD, D=a)
    sw = one(idt('A'), 'B'); assert sw.f == I(J('B', 'A'), J('A', 'B'))
    flip = lambda p: y.mp(y.sub(sw, B=p.f[1], A=p.f[2]), p)
    swT = lambda a, b: y.sub(sw, B=a, A=b)                       # (a/b) -> (b/a)
    def ch(p, q):                                               # X->Y, Y->Z gives X->Z
        Z = q.f[2][1]; return y.mp(one(p, ng(Z)), flip(q))
    def toY(p):                                                 # X/(Y/Z) gives X->Y
        Y = p.f[2][1]; return y.mp(one(p, ng(Y)), flip(idt(Y)))
    def toZ(p):                                                 # X/(Y/Z) gives X->Z
        X, Y, Z = p.f[1], p.f[2][1], p.f[2][2]
        q = y.mp(one(swT(Z, Y), X), p)                           # (Z/Y)/X
        return toY(flip(q))                                      # X/(Z/Y) gives X->Z
    def pre(p, W):                                              # U->V gives (V->W)->(U->W)
        V = p.f[2][1]; return ch(swT(V, ng(W)), one(p, ng(W)))
    # 7
    a2 = toZ(ax('A', 'B', 'C', 'D', 'E')); assert a2.f == I(J('A', J('B', 'C')), Sg('A', 'B', 'E'))
    x = y.sub(a2, C='B', E=ng('C')); l1 = ch(x, pre(swT('B', ng('C')), I('A', 'C')))
    assert l1.f == I(I('A', 'B'), I(I('B', 'C'), I('A', 'C'))); lem['L1'] = l1
    # 8
    bbc = flip(idt(J('B', 'C')))                                 # ~(B/C) / (B/C)
    w = y.mp(one(swT('C', 'B'), ng(J('B', 'C'))), bbc)           # (C/B)/~(B/C)
    nl_b = flip(toZ(flip(w)))                                    # ~B -> (B/C)
    assert nl_b.f == I(ng('B'), J('B', 'C'))
    na_ab = y.sub(nl_b, B='A', C='B')                            # ~A -> (A/B)
    nb_ab = ch(y.sub(nl_b, C='A'), swT('B', 'A')); assert nb_ab.f == I(ng('B'), J('A', 'B'))
    nnn = flip(idt(ng(ng('A'))))                                 # ~~~A -> ~A  in stroke form
    w = y.mp(one(nnn, 'A'), idt('A')); dn = flip(w); assert dn.f == I('A', ng(ng('A')))
    l3 = ch(dn, y.sub(na_ab, A=ng('A'), B=ng('B'))); assert l3.f == I('A', I(ng('A'), 'B')); lem['L3'] = l3
    l2 = flip(idt(ng('A'))); assert l2.f == I(I(ng('A'), 'A'), 'A'); lem['L2'] = l2
    st = ch(one(flip(idt(ng('B'))), 'A'), swT(ng(ng('B')), 'A')); assert st.f == I(J('A', 'B'), I('A', ng('B')))
    lem.update(nl_a=na_ab, nl_b=nb_ab, st=st)
    return True
try: rep(sec2_68(), "steps 6-8 closed with my own derivations (chain, X->Y, X->Z, luk1, ~A->(A/B), ~B->(A/B), A->~~A, luk2, luk3): answer.md gives no reasons in step 8")
except Exception as e:
    import traceback; rep(False, f"section 2 steps 6-8: {type(e).__name__} line {traceback.extract_tb(e.__traceback__)[-1].lineno}")

# ---- section 4: own deduction theorem and Kalmar procedure, on the K,S,N reached above
def complete(s, size, binop, extra=None):
    y = Sys(s, {k: got[s][k] for k in "KSN"}); I = lambda a, b: imp(s, a, b); n = lambda a: neg(s, a)
    K = lambda a, b: y.A('K', A=a, B=b); S = lambda a, b, c: y.A('S', A=a, B=b, C=c); N = lambda a, b: y.A('N', A=a, B=b)
    # derivations: ('h',f) | ('t',P) | ('m',major,minor,f)
    fm = lambda d: d[1] if d[0] == 'h' else d[1].f if d[0] == 't' else d[3]
    def app(M, *ms):
        for m in ms:
            r = detach(s, fm(M), fm(m)); M = ('t', P(r)) if M[0] == m[0] == 't' else ('m', M, m, r)
        return M
    T = lambda p: ('t', p); H = lambda f: ('h', f)
    a_a = lambda a: y.mp(y.mp(S(a, I(a, a), a), K(a, I(a, a))), K(a, a))
    def lam(h, d, memo=None):
        memo = {} if memo is None else memo
        if id(d) in memo: return memo[id(d)]
        f = fm(d)
        if d[0] == 'h' and f == h: r = T(a_a(h))
        elif d[0] != 'm': r = app(T(K(f, h)), d)
        else: r = app(T(S(h, fm(d[2]), f)), lam(h, d[1], memo), lam(h, d[2], memo))
        memo[id(d)] = r; return r
    def thm(d, goal): assert d[0] == 't' and d[1].f == goal, "not a theorem of the wanted form"; return d[1]
    efq = lambda a, b, na: app(T(N(a, b)), app(T(K(n(a), n(b))), na))          # from ~a: a->b
    def DNE(a):
        h = n(n(a)); x = app(T(y.sub(P(thm(lam(n(n('X')), efq(n('X'), n(n(n('X'))), H(n(n('X'))))), I(n(n('X')), I(n('X'), n(n(n('X')))))).f), X=a)), H(h))
        d = app(app(T(N(h, a)), x), H(h)); return thm(lam(h, d), I(h, a))
    dne = DNE('A'); dneA = lambda a: y.sub(dne, A=a)
    dni = y.mp(N('A', n(n('A'))), dneA(n('A'))); assert dni.f == I('A', n(n('A'))); dniA = lambda a: y.sub(dni, A=a)
    def contrapose(a, b, ab):                                                   # from a->b : ~b->~a
        d = lam(n(n(a)), app(T(dniA(b)), app(ab, app(T(dneA(a)), H(n(n(a)))))))
        return app(T(N(n(b), n(a))), d)
    tab = {}
    A, B, C = 'ABC'
    # cases
    f1, f2 = I(A, C), I(n(A), C); nc = n(C); t = I(A, A)
    na = app(contrapose(A, C, H(f1)), H(nc)); nna = app(contrapose(n(A), C, H(f2)), H(nc))
    bad = app(efq(n(A), n(t), nna), na)
    x = app(app(T(N(t, C)), lam(nc, bad)), T(a_a(A)))
    cases = thm(lam(f1, lam(f2, x)), I(f1, I(f2, C)))
    def put(x, yv, body, F, v):
        X, Y = (A if x else n(A)), (B if yv else n(B)); g = F if v else n(F)
        tab[x, yv] = thm(lam(X, lam(Y, body)), I(X, I(Y, g)))
        assert bool(val(F, {'A': x, 'B': yv})) == bool(v)
    a, b, na, nb = H(A), H(B), H(n(A)), H(n(B))
    if binop == '>':
        F = I(A, B)
        put(0, 1, efq(A, B, na), F, 1); put(0, 0, efq(A, B, na), F, 1); put(1, 1, app(T(K(B, A)), b), F, 1)
        ab = lam(F, app(H(F), a)); put(1, 0, app(contrapose(F, B, ab), nb), F, 0)
    elif binop == '/':
        F = J(A, B); nlA = T(lem['nl_a']); nlB = T(lem['nl_b'])
        put(0, 1, app(nlA, na), F, 1); put(0, 0, app(nlA, na), F, 1); put(1, 0, app(nlB, nb), F, 1)
        k = lam(F, app(T(lem['st']), H(F), a)); put(1, 1, app(contrapose(F, n(B), k), app(T(dniA(B)), b)), F, 0)
    def proveall():
        L = "AB"; by = {0: list(L)}
        for k in range(1, size + 1):
            by[k] = ([('~', g) for g in by[k-1]] if binop == '>' else []) + [(binop, p, q) for i in range(k) for p in by[i] for q in by[k-1-i]]
        allf = [g for k in by for g in by[k]]; ids = [g for g in allf if taut(g)]
        def tr(g):                                  # -> read as the system writes it
            if isinstance(g, str) or g[0] == '/': return g
            return ('~', tr(g[1])) if g[0] == '~' else I(tr(g[1]), tr(g[2]))
        for goal in ids:
            real = tr(goal)
            ls = sorted(lets(goal))
            def row(v):
                def go(g):
                    if isinstance(g, str): return H(g if v[g] else n(g))
                    if g[0] == '~':
                        d = go(g[1]); return app(T(dniA(tr(g[1]))), d) if val(g[1], v) else d
                    p, q = int(bool(val(g[1], v))), int(bool(val(g[2], v)))
                    return app(T(y.sub(tab[p, q], A=tr(g[1]), B=tr(g[2]))), go(g[1]), go(g[2]))
                return go(goal)
            def elim(i, v):
                if i == len(ls): return row(v)
                p = ls[i]; d1 = lam(p, elim(i+1, {**v, p: 1})); d0 = lam(n(p), elim(i+1, {**v, p: 0}))
                return app(T(y.sub(cases, A=p, C=real)), d1, d0)
            assert thm(elim(0, {}), real)
        return len(ids), len(allf)
    return proveall()
for s in ('long', 'Lukasiewicz'):
    try:
        i, m = complete(s, 3, '>'); rep(True, f"{s}: my own deduction theorem + Kalmar on the replayed K,S,N proves all {i} identical ->,~ formulas in A,B with <=3 connectives (of {m})")
    except Exception as e: rep(False, f"{s}: {type(e).__name__} {str(e)[:150]}")
try: i, m = complete('Nicod', 4, '/'); rep(True, f"Nicod: the same in the stroke, all {i} identical formulas in A,B with <=4 strokes (of {m})")
except Exception as e: rep(False, f"Nicod: {type(e).__name__} {str(e)[:150]}")

# ---- Whitehead-Russell in its own signs: the three lemmas on v from the four formulas and K,S,N
def wr():
    y = Sys('Whitehead-Russell', {**AX['Whitehead-Russell'], **{k: got['Whitehead-Russell'][k] for k in "KSN"}})
    O = lambda a, b: ('v', a, b); n = lambda a: ('~', a); I = lambda a, b: O(n(a), b)
    pre = lambda D, p: y.mp(y.A('Su', A=p.f[1][1], B=p.f[2], C=D), p)
    ch = lambda p, q: y.mp(pre(n(p.f[1][1]), q), p)
    pe = lambda a, b: y.A('Pe', A=a, B=b)
    orr = y.A('Add', A='B', B='A'); assert orr.f == I('B', O('A', 'B'))
    orl = ch(y.A('Add', A='A', B='B'), pe('B', 'A')); assert orl.f == I('A', O('A', 'B'))
    idn = ch(y.A('Add', A='A', B='A'), y.A('T', A='A'))
    nA = y.sub(idn, A=n('A'))
    dni = y.mp(pe(n(n('A')), n('A')), nA); assert dni.f == I('A', n(n('A')))
    w = y.mp(y.A('Su', A='A', B=n(n('A')), C='B'), dni)          # (BvA)->(Bv~~A)
    ore = ch(ch(pe('A', 'B'), w), pe('B', n(n('A')))); assert ore.f == I(O('A', 'B'), I(n('A'), 'B'))
    return True
try: rep(wr(), "Whitehead-Russell: A->(AvB), B->(AvB), (AvB)->(~A->B) from the four formulas, so completeness in v and bar follows from the ->,~ case")
except Exception as e: rep(False, f"WR: {type(e).__name__} {str(e)[:150]}")
try: i, m = complete('Whitehead-Russell', 3, '>'); rep(True, f"Whitehead-Russell (X->Y = ~XvY): all {i} identical formulas in A,B with <=3 connectives (of {m})")
except Exception as e: rep(False, f"WR kalmar: {type(e).__name__} {str(e)[:150]}")
