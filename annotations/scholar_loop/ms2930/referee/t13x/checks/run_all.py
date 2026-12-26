"""The referee's own checks.  Nothing is imported from the first reader; only his printed list proofs.txt is read, as data."""
import os, re, sys, itertools, random
sys.setrecursionlimit(20000)
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cnt = 0
def J(fn, msg):
    global cnt; cnt += 1
    try: r = fn(); ok = r is not False
    except Exception as e: r, ok = f"{type(e).__name__} {str(e)[:100]}", False
    print(f"J{cnt:02d} {'PASS' if ok else 'FAIL'} {msg} [{r}]")
# formulas: letters, ('~',x), ('->',x,y), ('v',x,y), ('/',x,y); one parser for fully bracketed text
def parse(s):
    tk = re.findall(r"[A-Z]\d?|->|[~()/v]", s); p = 0
    assert "".join(tk) == s.replace(" ", "")
    def g():
        nonlocal p
        t = tk[p]; p += 1
        if t == "~": return ("~", g())
        if t != "(": assert t[0].isupper(); return t
        a = g(); o = tk[p]; p += 1; b = g(); assert o in ("->", "v", "/") and tk[p] == ")"; p += 1
        return (o, a, b)
    r = g(); assert p == len(tk); return r
def subst(f, m): return m.get(f, f) if isinstance(f, str) else (f[0],) + tuple(subst(x, m) for x in f[1:])
def lets(f): return {f} if isinstance(f, str) else set().union(*map(lets, f[1:]))
def val(f, v):
    if isinstance(f, str): return v[f]
    if f[0] == "~": return 1 - val(f[1], v)
    a, b = val(f[1], v), val(f[2], v)
    return {"->": max(1 - a, b), "v": max(a, b), "/": 1 - a * b}[f[0]]
def taut(f):
    L = sorted(lets(f)); return all(val(f, dict(zip(L, r))) for r in itertools.product((0, 1), repeat=len(L)))
# kernel: a Th comes only from an axiom, a substitution, or the system's own detachment
_key = object()
class Th:
    def __init__(s, sysm, f, key): assert key is _key; s.S, s.f = sysm, f
class Sys:
    def __init__(s, kind, axs): s.kind = kind; s.axs = [parse(a) for a in axs]; s.n = 0
    def ax(s, i, **m): return s.sub(Th(s, s.axs[i], _key), m)
    def sub(s, t, m): assert t.S is s; s.n += 1; return Th(s, subst(t.f, m), _key)
    def det(s, M, m):
        assert M.S is s and m.S is s; s.n += 1; f = M.f
        if s.kind == "->": ok = f[0] == "->" and f[1] == m.f; c = f[2]
        elif s.kind == "v": ok = f[0] == "v" and f[1] == ("~", m.f); c = f[2]
        else: ok = f[0] == "/" and f[1] == m.f and f[2][0] == "/"; c = f[2][2]
        assert ok, "detachment refused"; return Th(s, c, _key)
    def neg(s, a): return ("/", a, a) if s.kind == "/" else ("~", a)
    def imp(s, a, b): return ("->", a, b) if s.kind == "->" else ("v", ("~", a), b) if s.kind == "v" else ("/", a, ("/", b, b))
    def parts(s, f):
        x, y = (f[1], f[2]) if s.kind == "->" else (f[1][1], f[2]) if s.kind == "v" else (f[1], f[2][1])
        assert f == s.imp(x, y); return x, y
    def KSN(s):
        I, n = s.imp, s.neg; A, B, C = "ABC"
        return {"K": I(A, I(B, A)), "S": I(I(A, I(B, C)), I(I(A, B), I(A, C))), "N": I(I(n(B), n(A)), I(A, B))}
# axioms, typed by the referee from the photographs of page 16
LONG = "(((A->(B->A))->(((~C->(Q->~P))->((C->(Q->R))->((P->Q)->(P->R))))->T))->(U->T))"
NIC = "((A/(B/C))/((D/(D/D))/((E/B)/((A/E)/(A/E)))))"
SYS = {"long": Sys("->", [LONG]), "Nicod": Sys("/", [NIC]),
       "Lukasiewicz": Sys("->", ["((A->B)->((B->C)->(A->C)))", "(A->(~A->B))", "((~A->A)->A)"]),
       "Whitehead-Russell": Sys("v", ["(~(A v A) v A)", "(~A v (B v A))", "(~(A v B) v (B v A))", "(~(~A v B) v (~(C v A) v (C v B)))"])}
KSN = {}
def readlist(mut=None):
    txt = open(os.path.join(T, "proof/checks/proofs.txt"), encoding="utf8").read(); n = 0; out = {}; seen = {}
    for blk in re.split(r"^== ", txt, flags=re.M)[1:]:
        s = SYS[blk.split(":")[0]]; th = {}; out[s] = {}
        for ln in blk.split("\n")[1:]:
            if not ln.strip(): continue
            m = re.match(r"\s+([KSN]) is line (\d+)$", ln)
            if m: assert th[int(m[2])].f == s.KSN()[m[1]]; out[s][m[1]] = th[int(m[2])]; continue
            i, f, w = re.match(r"(\d+)\. (.*?)   \[(.*)\]$", ln).groups(); f = parse(f); n += 1
            if mut == n: f = s.neg(f)
            if w.startswith("axiom"): t = Th(s, f, _key); assert f in s.axs
            elif "detached" in w: a, b = map(int, re.match(r"(\d+), detached with (\d+)$", w).groups()); t = s.det(th[a], th[b])
            else:
                a, r = re.match(r"(\d+), put (.*)$", w).groups(); t = s.sub(th[int(a)], {x.split(":=")[0]: parse(x.split(":=")[1]) for x in r.split(", ")})
            assert t.f == f, f"line {i}"; th[int(i)] = t
        assert set(out[s]) == set("KSN"); seen[s] = [t.f for t in th.values()]
    return n, out, seen
def j_list():
    n, out, seen = readlist(); KSN.update(out); assert len(out) == 4
    L = SYS["Lukasiewicz"]; up = lambda x: any(len(lets(x)) == len(lets(g)) and g == x for g in seen[L])
    assert all(up(parse(x)) for x in ("(A->((A->B)->B))", "((A->(B->C))->(B->(A->C)))", "((A->(A->B))->(A->B))"))
    return f"{n} lines in four systems; sec. 3's intermediate formulas occur"
J(j_list, "proofs.txt read as data, every line re-decided by the referee's kernel from the page's axioms; it ends in K, S, N each time")
def j_mut():
    bad = 0
    for k in (2, 6, 40, 90, 300):
        try: readlist(k)
        except AssertionError: bad += 1
    return bad == 5 and "5 of 5 refused"
J(j_mut, "control: the same list with one line falsified is refused")
# ---- section 1, step by step
def j_long():
    s = SYS["long"]; I, n = s.imp, s.neg; K, F = s.axs[0][1][1], s.axs[0][1][2][1]
    s1 = s.ax(0, T=K); K1 = I(K, I(F, K)); assert s1.f == I(K1, I("U", K)) and K1 == subst(K, {"A": K, "B": F})
    s2 = s.ax(0, A=K, B=F, T=K); assert s2.f == I(I(K1, I(F, K)), I("U", K))
    uk = s.det(s2, s.sub(s1, {"U": F})); k = s.det(s.sub(uk, {"U": uk.f}), uk); assert k.f == K
    KK = lambda a, b: s.sub(k, {"A": a, "B": b}); a = KK(F, "W"); a = s.det(KK(a.f, K), a)
    g = s.det(s.ax(0, T=I("W", F)), a); f = s.det(s.sub(s.det(s.sub(g, {"U": K}), k), {"W": K}), k); assert f.f == F
    S = s.det(s.sub(f, {"C": "P"}), KK(n("P"), "Q")); assert S.f == subst(s.KSN()["S"], {"A": "P", "B": "Q", "C": "R"})
    SS = lambda a, b, c: s.sub(S, {"P": a, "Q": b, "R": c})
    f6 = s.sub(f, {"C": "B", "R": "B", "P": "A", "Q": K}); H = I(n("B"), n("A"))
    x = KK(n("A"), K); y = s.det(SS(n("B"), n("A"), I(K, n("A"))), s.det(KK(x.f, n("B")), x)); assert y.f == I(H, f6.f[1])
    def cut(p, t): _, h, (_, a, b) = p.f; return s.det(s.det(SS(h, a, b), p), s.det(KK(a, h), t))
    p = s.det(s.det(SS(H, f6.f[1], f6.f[2]), s.det(KK(f6.f, H), f6)), y)
    p = cut(cut(p, KK("B", K)), s.det(KK(K, "A"), k)); return p.f == s.KSN()["N"] and "K, F, S, N reached as the text says"
J(j_long, "answer.md section 1, steps 1-6 as written, rebuilt")
# ---- section 2, step by step
st = lambda a, b: ("/", a, b); pi = lambda d: st(d, st(d, d)); NL = {}
def j_nic():
    s = SYS["Nicod"]; I, n, d = s.imp, s.neg, s.det
    ax = lambda P, D, E: s.ax(0, A=P[1], B=P[2][1], C=P[2][2], D=D, E=E)
    r1 = lambda p, W: d(ax(p.f, "D", W), p)
    def r2(p, D): V, P, W = p.f[1], p.f[2][1], p.f[2][2]; t = d(r1(r1(ax(P, D, "E"), W), V), p); assert t.f == st(st(W, pi(D)), V); return t
    def s3(P, D, E): t = r2(ax(P, "G", E), D); assert t.f[2] == P and t.f[1][2] == pi(D); return t
    c = s3(pi("D"), "D1", "E1"); Sig1 = c.f[1][1]
    P0 = st("A", st("B", "C")); b = r2(s3(st(P0, st(Sig1, pi("D1"))), "D", "E"), "D")
    assert b.f[1] == st(st(Sig1, pi("D1")), pi("D")) == c.f and b.f[2][2] == pi("D")
    idt = d(b, c); assert idt.f == pi("D") == I("D", "D"); ID = lambda x: s.sub(idt, {"D": x})
    sw = lambda x, y: s.sub(r1(ID("Y"), "X"), {"X": x, "Y": y}); assert sw("B", "A").f == I(st("B", "A"), st("A", "B"))
    fl = lambda p: d(sw(p.f[1], p.f[2]), p)
    def ch(p, q): z = s.parts(q.f)[1]; t = d(r1(p, n(z)), fl(q)); assert t.f == I(p.f[1], z); return t
    def second(p): X, Q, R = p.f[1], p.f[2][1], p.f[2][2]; w = fl(d(r1(sw(R, Q), X), p)); t = d(r1(w, n(R)), fl(ID(R))); assert t.f == I(X, R); return t
    def first(p): X, Q, R = p.f[1], p.f[2][1], p.f[2][2]; return second(fl(d(r1(sw(R, Q), X), p)))
    assert first(s.ax(0)).f == I(P0, pi("D"))
    a7 = second(s.ax(0)); assert a7.f == I(P0, I(st("E", "B"), st("A", "E")))
    a7 = s.sub(a7, {"C": "B", "E": n("C")}); X = st("A", n("C"))
    L1 = ch(a7, ch(sw(st(n("C"), "B"), n(X)), r1(sw("B", n("C")), n(X)))); assert L1.f == I(I("A", "B"), I(I("B", "C"), I("A", "C")))
    Q = st("A", "B"); w = fl(ID(Q))                                  # ((A/B)(A/B))/(A/B)
    nl = fl(first(w)); nr = fl(second(w)); assert nl.f == I(n("A"), Q) and nr.f == I(n("B"), Q)
    dne = fl(ID(n("A"))); assert dne.f == I(n(n("A")), "A")
    dn = fl(d(r1(s.sub(dne, {"A": n("A")}), "A"), ID("A"))); assert dn.f == I("A", n(n("A")))
    L2 = ch(dn, s.sub(nl, {"A": n("A"), "B": n("B")})); assert L2.f == I("A", I(n("A"), "B"))
    L3 = fl(ID(n("A"))); assert L3.f == I(I(n("A"), "A"), "A")
    back = ch(r1(s.sub(dne, {"A": "B"}), "A"), sw(n(n("B")), "A")); assert back.f == I(Q, I("A", n("B")))
    NL.update(nl=nl, nr=nr, back=back); return "D->D, chain rule, all three of Lukasiewicz, three stroke lemmas"
J(j_nic, "answer.md section 2, steps 1-8 as written, rebuilt with Nicod's rule only")
WL = {}
# ---- the induction of section 4, own version: 'G |- X' is kept as the theorem G1->(G2->...->X)
class Comp:
    def __init__(c, s, L):
        c.s, c.L = s, L; I, n = s.imp, s.neg; A, B, C = "ABC"; h = n(n(A))
        c.i = s.det(s.det(c.S(A, I(A, A), A), c.K(A, I(A, A))), c.K(A, A))
        efq = c.syl(c.K(n(A), n(B)), c.N(A, B)); t = c.syl(s.sub(efq, {A: n(A), B: n(h)}), c.N(h, A))
        c.dne = s.det(s.det(c.S(h, h, A), t), c.I(h)); c.dni = s.det(c.N(A, h), s.sub(c.dne, {A: n(A)}))
        G = [I(A, B), h]; x = c.mp(G, c.wk(G, s.sub(c.dni, {A: B})), c.mp(G, c.pr(G, 0), c.mp(G, c.wk(G, c.dne), c.pr(G, 1))))
        cp = c.syl(x, c.N(n(B), n(A))); c.efq = efq; c.cp = lambda a, b: s.sub(cp, {A: a, B: b}); W = lambda G, t: c.wk(G, t); X = I(A, B)
        G = [A, X]; x = c.mp(G, c.pr(G, 1), c.pr(G, 0)); c.nimp = c.syl(x, c.cp(X, B))
        f, g = I(A, C), I(n(A), C); G = [f, g, n(C)]; na = c.mp(G, c.mp(G, W(G, c.cp(A, C)), c.pr(G, 0)), c.pr(G, 2))
        y = c.mp(G, c.pr(G, 1), na); t0 = c.i.f; y = c.mp(G, c.mp(G, W(G, s.sub(efq, {A: C, B: n(t0)})), c.pr(G, 2)), y)
        G = [f, g]; c.cases = c.mp(G, c.mp(G, W(G, c.N(t0, C)), y), W(G, c.i)); assert c.cases.f == I(f, I(g, C))
        tb = c.tb = {}
        if s.kind == "->":
            tb[0, 0] = c.syl(efq, c.K(X, n(B))); tb[0, 1] = c.syl(efq, c.K(X, B)); tb[1, 1] = s.det(c.K(c.K(B, A).f, A), c.K(B, A)); tb[1, 0] = c.nimp
        else:
            op = s.kind; Q = (op, A, B); lit = lambda v, z: z if v else n(z)
            if op == "/": l, r, bk = L["nl"], L["nr"], L["back"]; lv, last = 0, n(B)
            else: l, r, bk = L["orl"], L["orr"], L["ore"]; lv, last = 1, B
            for y in (0, 1): tb[lv, y] = c.syl(l, c.K(Q, lit(y, B)))
            other = lit(1 - lv, A); tb[1 - lv, lv] = s.det(c.K(r.f, other), r)
            G = [other, lit(1 - lv, B), Q]; z = c.mp(G, c.mp(G, W(G, bk), c.pr(G, 2)), c.pr(G, 0))      # 'last'
            G2 = G[:2]; z = c.mp(G2, W(G2, c.cp(Q, last)), z)
            e = c.mp(G2, W(G2, s.sub(c.dni, {A: B})), c.pr(G2, 1)) if op == "/" else c.pr(G2, 1); tb[1 - lv, 1 - lv] = c.mp(G2, z, e)
        for (x, y), t in tb.items():
            F = (s.kind, A, B); u = val(F, {A: x, B: y}); assert t.f == I(A if x else n(A), I(B if y else n(B), F if u else n(F)))
        assert len(tb) == 4
    def K(c, a, b): return c.s.sub(c.L["K"], {"A": a, "B": b})
    def S(c, a, b, d): return c.s.sub(c.L["S"], {"A": a, "B": b, "C": d})
    def N(c, a, b): return c.s.sub(c.L["N"], {"A": a, "B": b})
    def I(c, a): return c.s.sub(c.i, {"A": a})
    def syl(c, p, q):
        x, y = c.s.parts(p.f); y, z = c.s.parts(q.f); return c.s.det(c.s.det(c.S(x, y, z), c.s.det(c.K(q.f, x), q)), p)
    def wk(c, G, t):
        for h in reversed(G): t = c.s.det(c.K(t.f, h), t)
        return t
    def pr(c, G, i):
        t = c.I(G[i])
        for h in reversed(G[i+1:]): t = c.syl(t, c.K(c.s.parts(t.f)[1], h))
        return c.wk(G[:i], t)
    def lift(c, G, x, y):                      # (G->(x->y)) -> ((G->x)->(G->y))
        I = c.s.imp
        if not G: return c.I(I(x, y))
        m = c.lift(G[1:], x, y); a, bd = c.s.parts(m.f); b, d = c.s.parts(bd); h = G[0]
        return c.syl(c.s.det(c.S(h, a, bd), c.s.det(c.K(m.f, h), m)), c.S(h, b, d))
    def mp(c, G, p, q):
        f = p.f
        for h in G: a, f = c.s.parts(f); assert a == h
        return c.s.det(c.s.det(c.lift(G, *c.s.parts(f)), p), q)
    def prove(c, f):
        L = sorted(lets(f)); s = c.s; n = s.neg
        def rows(i, v):
            G = [z if v[z] else n(z) for z in L[:i]]
            if i < len(L):
                p, q = rows(i + 1, {**v, L[i]: 1}), rows(i + 1, {**v, L[i]: 0}); return c.mp(G, c.mp(G, c.wk(G, s.sub(c.cases, {"A": L[i], "C": f})), p), q)
            def go(g):
                if isinstance(g, str): return c.pr(G, L.index(g))
                if g[0] == "~": r = go(g[1]); return c.mp(G, c.wk(G, s.sub(c.dni, {"A": g[1]})), r) if val(g[1], v) else r
                t = s.sub(c.tb[val(g[1], v), val(g[2], v)], {"A": g[1], "B": g[2]}); return c.mp(G, c.mp(G, c.wk(G, t), go(g[1])), go(g[2]))
            return go(f)
        t = rows(0, {}); assert t.f == f; return t
def j_wr():
    s = SYS["Whitehead-Russell"]; c = Comp.__new__(Comp); c.s, c.L = s, KSN[s]; n = s.neg
    orr = s.sub(s.ax(1), {"A": "B", "B": "A"}); orl = c.syl(s.ax(1), s.ax(2, A="B", B="A"))
    h = n(n("A")); c.i = s.det(s.det(c.S("A", s.imp("A", "A"), "A"), c.K("A", s.imp("A", "A"))), c.K("A", "A"))
    dni = s.det(s.ax(2, A=n(n("A")), B=n("A")), c.I(n("A"))); assert dni.f == s.imp("A", h)
    ore = c.syl(c.syl(s.ax(2), s.det(s.ax(3, A="A", B=h, C="B"), dni)), s.ax(2, A="B", B=h)); assert ore.f == s.imp(("v", "A", "B"), s.imp(n("A"), "B"))
    WL.update(orl=orl, orr=orr, ore=ore); return "three lemmas on v"
J(j_wr, "Whitehead-Russell: the lemmas that tie v to the implication, own derivation from the four formulas")
def rnd(R, kind, L, k):
    if k == 0: return R.choice(L)
    if kind != "/" and R.random() < .3: return ("~", rnd(R, kind, L, k - 1))
    i = R.randrange(k); return (kind, rnd(R, kind, L, i), rnd(R, kind, L, k - 1 - i))
def j_comp(name, extra, N3, kmax):
    def f():
        s = SYS[name]; c = Comp(s, {**KSN[s], **extra}); by = {0: list("AB")}; m = 0
        for k in range(1, 4): by[k] = ([] if s.kind == "/" else [("~", x) for x in by[k-1]]) + [(s.kind, x, y) for i in range(k) for x in by[i] for y in by[k-1-i]]
        for g in sum(by.values(), []):
            if taut(g): c.prove(g); m += 1
        R = random.Random(16); got = set(); tries = 0
        while len(got) < N3 and tries < 60000:
            tries += 1; g = rnd(R, s.kind, "PQR", R.randint(4, kmax))
            if len(lets(g)) == 3 and g not in got and taut(g): c.prove(g); got.add(g)
        try: c.prove((s.kind, "A", "B")); return False
        except AssertionError: pass
        assert len(got) == N3; return f"all {m} with at most 3 signs in A, B; {len(got)} random ones in 3 letters, up to {kmax} signs"
    return f
J(j_comp("long", {}, 40, 9), "long formula: Kalmar's induction, own version, gives a checked proof of identical formulas")
J(j_comp("Nicod", NL, 25, 9), "Nicod: the same for formulas in the stroke itself")
J(j_comp("Lukasiewicz", {}, 25, 9), "Lukasiewicz: the same")
J(j_comp("Whitehead-Russell", WL, 25, 9), "Whitehead-Russell: the same for formulas in v and the bar")
# ---- attempt to refute: small matrices that make the axiom valid, keep detachment, and miss an identical formula
def j_mat():
    res = []
    for q in (2, 3):
        V = range(q); good = bad = 0
        for t in itertools.product(V, repeat=q * q):
            i = [t[q*a:q*a+q] for a in V]
            for D in (set(range(k)) for k in range(1, q)):
                if any(i[x][y] in D and y not in D for x in D for y in V): continue
                Ks = {i[a][i[b][a]] for a in V for b in V}
                Fok = {f for f in V if all(i[i[k][i[f][w]]][i[u][w]] in D for k in Ks for w in V for u in V)}
                if not Fok: continue
                for n in itertools.product(V, repeat=q):
                    if all(i[i[n[c]][i[x][n[p]]]][i[i[c][i[x][r]]][i[i[p][x]][i[p][r]]]] in Fok for c in V for x in V for p in V for r in V):
                        good += 1
                        ok = Ks <= D and all(i[i[n[b]][n[a]]][i[a][b]] in D for a in V for b in V) and all(i[i[a][i[b][c]]][i[i[a][b]][i[a][c]]] in D for a in V for b in V for c in V)
                        bad += not ok
        res.append(f"{q} values: {good} models, {bad} counterexamples"); assert bad == 0 and good
    return "; ".join(res)
J(j_mat, "long formula: every matrix with 2 or 3 values that satisfies it and keeps detachment satisfies K, S, N")
def j_matN():
    res = []
    for q in (2, 3):
        V = range(q); good = bad = 0; five = list(itertools.product(V, repeat=5))
        for t in itertools.product(V, repeat=q * q):
            s = [t[q*a:q*a+q] for a in V]
            for D in (set(range(k)) for k in range(1, q)):
                if any(s[x][s[y][z]] in D and z not in D for x in D for y in V for z in V): continue
                if all(s[s[a][s[b][c]]][s[s[d][s[d][d]]][s[s[e][b]][s[s[a][e]][s[a][e]]]]] in D for a, b, c, d, e in five):
                    good += 1; I = lambda x, y: s[x][s[y][y]]; n = lambda x: s[x][x]
                    bad += not all(I(a, I(b, a)) in D and I(I(n(b), n(a)), I(a, b)) in D and I(I(a, I(b, c)), I(I(a, b), I(a, c))) in D and I(s[a][b], s[b][a]) in D for a in V for b in V for c in V)
        res.append(f"{q} values: {good} models, {bad} counterexamples"); assert bad == 0 and good
    return "; ".join(res)
J(j_matN, "Nicod's formula: the same with the stroke and his rule")
def j_ded():
    return taut(parse("(A->B)")) is False and "A->B is not identical, though B comes from A by substitution"
J(j_ded, "the proviso section 4 (a) leaves unsaid is needed: no substitution into the assumed letters")
