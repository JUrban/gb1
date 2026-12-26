"""Referee's own checks.  Nothing of proof/checks is imported; J06 reads its proofs.txt as data."""
import os, re, sys, itertools
import numpy as np
sys.setrecursionlimit(100000)
HERE = os.path.dirname(os.path.abspath(__file__))
cnt = [0]
def J(fn, msg):
    cnt[0] += 1
    try: r = fn(); ok = bool(r); x = "" if r is True else f" [{r}]"
    except Exception as e: ok = False; x = f" ({type(e).__name__}: {str(e)[:150]})"
    print(f"J{cnt[0]:02d} {'PASS' if ok else 'FAIL'} {msg}{x}")

# ---- formulas: letters, ('-',x), ('>',x,y), ('v',x,y), ('/',x,y)
def parse(t):
    tk = re.findall(r"->|[A-Z][0-9]*|[()~/]|v", t); i = [0]
    def one():
        c = tk[i[0]]; i[0] += 1
        if c == "~": return ("-", one())
        if c != "(": assert c[0].isupper(), c; return c
        a = one(); o = tk[i[0]]; i[0] += 1; b = one(); assert tk[i[0]] == ")", t; i[0] += 1
        return ({"->": ">", "v": "v", "/": "/"}[o], a, b)
    r = one(); assert i[0] == len(tk), t; return r
def put(f, m): return m.get(f, f) if isinstance(f, str) else (f[0],) + tuple(put(x, m) for x in f[1:])
def lets(f): return {f} if isinstance(f, str) else set().union(*map(lets, f[1:]))
def ev(f, v):
    if isinstance(f, str): return v[f]
    if f[0] == "-": return not ev(f[1], v)
    a, b = ev(f[1], v), ev(f[2], v)
    return (not a or b) if f[0] == ">" else (a or b) if f[0] == "v" else not (a and b)
def taut(f):
    L = sorted(lets(f)); return all(ev(f, dict(zip(L, r))) for r in itertools.product((0, 1), repeat=len(L)))

F_ = "((~C->(Q->~P))->((C->(Q->R))->((P->Q)->(P->R))))"
LONG = parse(f"(((A->(B->A))->({F_}->T))->(U->T))")
NIC = parse("((A/(B/C))/((D/(D/D))/((E/B)/((A/E)/(A/E)))))")
LUK = [parse(x) for x in ("((A->B)->((B->C)->(A->C)))", "((~A->A)->A)", "(A->(~A->B))")]
WR = [parse(x) for x in ("(~(A v A) v A)", "(~A v (B v A))", "(~(A v B) v (B v A))", "(~(~A v B) v (~(C v A) v (C v B)))")]

# ---- a kernel: Th only through ax, substitution, the rule
class Th:
    def __init__(s, f): s.f = f
    def __call__(s, **m): return Th(put(s.f, m))
nn = lambda x: ("/", x, x)
class Sy:
    def __init__(s, kind): s.k = kind
    def no(s, x): return nn(x) if s.k == "/" else ("-", x)
    def im(s, x, y): return ("/", x, nn(y)) if s.k == "/" else (">", x, y)
    def mp(s, M, m):
        if s.k == "/": assert M.f[0] == "/" and M.f[1] == m.f and M.f[2][0] == "/", "rule"; return Th(M.f[2][2])
        assert M.f[0] == ">" and M.f[1] == m.f, "rule"; return Th(M.f[2])
    def concl(s, f):
        if s.k == "/": assert f[2][1] == f[2][2]; return f[1], f[2][1]
        assert f[0] == ">"; return f[1], f[2]
    def KSN(s):
        i, n = s.im, s.no
        return (i("A", i("B", "A")), i(i("A", i("B", "C")), i(i("A", "B"), i("A", "C"))), i(i(n("B"), n("A")), i("A", "B")))

g = Sy(">"); G = Th(LONG); n = Sy("/"); X = Th(NIC); LG = {}; LN = {}
J(lambda: all(map(taut, [LONG, NIC] + LUK + WR)), "the long formula, Nicod's, Lukasiewicz's three and the four of Wh.-R., typed by me from the photograph of page 16, are identical")

def sec1():
    K, S, N = g.KSN(); F = parse(F_); I = g.im; mp = g.mp
    s1 = G(T=K); K1 = I(K, I(F, K)); assert s1.f == I(K1, I("U", K))
    s2 = G(A=K, B=F, T=K); assert s2.f == I(I(K1, I(F, K)), I("U", K))
    u = mp(s2, s1(U=F)); k = mp(u(U=u.f), u); assert k.f == K
    a = k(A=F, B="W"); b = mp(k(A=a.f, B=K), a); w = mp(G(T=I("W", F)), b); assert w.f == I("U", I("W", F))
    f = mp(mp(w(U=k.f, W=k.f), k)(), k); assert f.f == F
    s = mp(f(C="P"), k(A=("-", "P"), B="Q"))(P="A", Q="B", R="C"); assert s.f == S
    t = K; H = I(("-", "B"), ("-", "A"))
    def under(h, q): return mp(k(A=q.f, B=h), q)
    def ap(p, q): h, r = g.concl(p.f); y, z = g.concl(r); return mp(mp(s(A=h, B=y, C=z), p), q)    # h->(y->z), h->y / h->z
    m1 = mp(s(A=("-", "B"), B=("-", "A"), C=I(t, ("-", "A"))), under(("-", "B"), k(A=("-", "A"), B=t)))
    x = f(C="B", R="B", P="A", Q=t); y = ap(under(H, x), m1)
    y = ap(y, under(H, k(A="B", B=t))); at = mp(k(A=t, B="A"), k); assert at.f == I("A", t)
    y = ap(y, under(H, at)); assert y.f == N
    LG.update(K=k, S=s, N=y); return True
J(sec1, "section 1, steps 1.1-1.6 redone in their order with my kernel: K, F, S, N from the long formula alone")

def SG(a, b, e): return ("/", ("/", e, b), nn(("/", a, e)))
pi = lambda d: ("/", d, nn(d))
def r1(p, W): _, x, (_, y, z) = p.f; q = n.mp(X(A=x, B=y, C=z, E=W), p); assert q.f == ("/", ("/", W, y), nn(("/", x, W))); return q
def r2(p, d):
    _, V, (_, P, W) = p.f; q = r1(X(A=P[1], B=P[2][1], C=P[2][2], D=d), W)
    q = n.mp(r1(q, V), p); assert q.f == ("/", ("/", W, pi(d)), V); return q
def sec2a():
    PP = parse("(A/(B/C))"); q = lambda s: s
    three = r2(X(D="Q"), "D"); assert three.f == ("/", ("/", SG("A", "B", "E"), pi("D")), PP)
    S1, p1 = "G", pi("D1"); newP = ("/", PP, ("/", S1, p1)); t = three(A=PP, B=S1, C=p1)
    SS = SG(PP, S1, "E"); assert t.f == ("/", ("/", SS, pi("D")), newP)
    four = r2(t, "D"); assert four.f == ("/", ("/", ("/", S1, p1), pi("D")), ("/", SS, pi("D")))
    minor = three(A="D", B="D", C="D", D="D1"); big = four(G=SG("D", "D", "E")); idt = n.mp(big, minor)
    assert idt.f == pi("D"); LN["id"] = idt; return True
J(sec2a, "steps 2.1-2.5 redone: rules (i), (ii), then pi(D) from Nicod's formula alone")
def sigma():
    lit = ("/", ("/", ("/", "G", pi("H")), pi("D")), ("/", SG("A", "B", "E"), pi("D")))
    inst = ("/", ("/", ("/", "G", pi("H")), pi("D")), ("/", SG(parse("(A/(B/C))"), "G", "E"), pi("D")))
    return not taut(lit) and taut(inst)
J(sigma, "step 2.4: with the Sigma of the new P the formula is identical; with Sigma read literally (letters A, B, E of the abbreviation) it is not")
def sec2b():
    idd = lambda a: LN["id"](D=a); I, no, mp = n.im, n.no, n.mp; A, B, C, E = "ABCE"; sl = lambda a, b: ("/", a, b)
    sw = r1(LN["id"](D="A"), "B"); assert sw.f == I(sl(B, A), sl(A, B))
    swp = lambda a, b: sw(B=a, A=b)                       # a/b -> b/a
    flip = lambda p: mp(swp(p.f[1], p.f[2]), p)
    def chain(p, q): _, z = n.concl(q.f); r = mp(r1(p, no(z)), flip(q)); assert r.f == I(p.f[1], z); return r
    def XY(p): _, x, (_, y, z) = p.f; r = mp(r1(p, no(y)), flip(idd(y))); assert r.f == I(x, y); return r
    def XZ(p): _, x, (_, y, z) = p.f; q = flip(mp(r1(swp(z, y), x), p)); assert q.f == sl(x, sl(z, y)); return XY(q)
    XZ(X); s7 = XZ(X()); assert s7.f == I(sl(A, sl(B, C)), I(sl(E, B), sl(A, E)))
    y = s7(C=B, E=no(C)); assert y.f == I(I(A, B), I(sl(no(C), B), I(A, C)))
    # the "exchange" of 2.7: B->C is B/~C; swap it under the main implication
    e = swp(B, no(C)); Z = I(A, C); suf = chain(swp(sl(no(C), B), no(Z)), r1(e, no(Z)))
    l1 = chain(y, suf); assert l1.f == I(I(A, B), I(I(B, C), I(A, C)))
    ab = sl(A, B); w = flip(idd(ab)); assert w.f == sl(no(ab), ab)
    nl = flip(XY(w)); nr = flip(XZ(w)); assert nl.f == I(no(A), ab) and nr.f == I(no(B), ab)
    u = flip(idd(no(no(A)))); v = mp(r1(u, A), idd(A)); dn = flip(v); assert dn.f == I(A, no(no(A)))
    l2 = chain(dn, nl(A=no(A), B=no(B))); assert l2.f == I(A, I(no(A), B))
    l3 = flip(idd(no(A))); assert l3.f == I(I(no(A), A), A)
    st = chain(r1(flip(idd(no(B))), A), swp(no(no(B)), A)); assert st.f == I(ab, I(A, no(B)))
    LN.update(l1=l1, l2=l2, l3=l3, nl=nl, nr=nr, st=st); return True
J(sec2b, "steps 2.6-2.8 redone: swap, chain rule, X->Y and X->Z, Lukasiewicz's three, and three facts on the stroke")

# ---- proofs.txt replayed with my own reader
def replay():
    tx = open(os.path.join(HERE, "..", "proof", "checks", "proofs.txt"), encoding="utf8").read().split("\n")
    mine = {"long": [LONG], "Lukasiewicz": LUK, "Nicod": [NIC], "Whitehead-Russell": WR}; got = {}; nl = 0
    for l in tx:
        if l.startswith("== "):
            name, r = l[3:].split(": axioms "); L = {}; ax = {}
            for p in r.split("; "): k, f = p.split(": ", 1); ax[k] = parse(f)
            assert set(map(str, ax.values())) == set(map(str, mine[name])), name
        elif " is line " in l: k, i = l.strip().split(" is line "); got[name, k] = L[int(i)]
        elif l.strip():
            m = re.match(r"(\d+)\. (.*?)   \[(.*)\]$", l); i, f, w = int(m[1]), parse(m[2]), m[3]; assert i == len(L) + 1
            if w.startswith("axiom "): ok = f == ax[w[6:]]
            elif ", put " in w:
                a, b = w.split(", put ", 1); d = dict(x.split(":=") for x in re.split(r", (?=[A-Z][0-9]*:=)", b)); ok = f == put(L[int(a)], {k: parse(v) for k, v in d.items()})
            else:
                a, b = map(int, w.split(", detached with ")); M, q = L[a], L[b]
                ok = (M[0] == "/" and M[1] == q and M[2][0] == "/" and M[2][2] == f) if name == "Nicod" else M == (("v", ("-", q), f) if name[0] == "W" else (">", q, f))
            assert ok, (name, i); L[i] = f; nl += 1
    for name in mine:
        s = Sy("/" if name == "Nicod" else ">"); w = lambda f: f if isinstance(f, str) else ("-", w(f[1])) if f[0] == "-" else ("v", ("-", w(f[1])), w(f[2])) if f[0] == ">" else f
        for k, f in zip("KSN", s.KSN()): assert got[name, k] == (w(f) if name[0] == "W" else f), (name, k)
    LN.update(zip("KSN", (Th(got["Nicod", k]) for k in "KSN"))); return f"{nl} lines"
J(replay, "proof/checks/proofs.txt read and decided line by line by my own reader: K, S, N in all four systems, from my own typing of the axioms")

# ---- section 4 with my own deduction theorem.  term: Th | ('h',f) | ('m',M,m,f)
def fo(t): return t.f if isinstance(t, Th) else t[1] if t[0] == "h" else t[3]
class Cal:
    def __init__(c, s, K, S, N):
        c.s, c.K, c.S, c.N = s, K, S, N; A, B, C = "ABC"; I, no = s.im, s.no; c.I = s.mp(s.mp(S(B=I(A, A), C=A), K(B=I(A, A))), K(B=A))
        h = lambda f: ("h", f); a = c.ap; T = I(A, A)
        c.efq = c.lam([no(A)], a(N(), a(K(A=no(A), B=no(B)), h(no(A)))))
        x = no(no(A)); c.dne = c.lam([x], a(a(N(A=x, B=A), a(c.efq(A=no(A), B=no(x)), h(x))), h(x)))
        c.dni = a(N(B=x), c.dne(A=no(A)))
        c.cp = c.lam([I(A, B)], a(N(A=no(B), B=no(A)), c.lam([x], a(c.dni(A=B), a(h(I(A, B)), a(c.dne, h(x)))))))
        f, q = I(A, C), I(no(A), C); r = h(no(C)); z = a(c.efq(A=C, B=no(T)), r, a(h(q), a(c.cp(B=C), h(f), r)))
        c.cas = c.lam([f, q], a(N(A=T, B=C), c.lam([no(C)], z), c.I)); assert c.cas.f == I(f, I(q, C))
        c.tab = {}
        def tb(o, u, v, w, body):
            U, V = (A if u else no(A)), (B if v else no(B)); r = c.lam([U, V], body); F = (o, A, B); assert r.f == I(U, I(V, F if w else no(F))); c.tab[o, u, v] = r
        na, nb = h(no(A)), h(no(B))
        if s.k == ">":
            for v in (0, 1): tb(">", 0, v, 1, a(c.efq, na))
            tb(">", 1, 1, 1, a(K(A=B, B=A), h(B))); tb(">", 1, 0, 0, a(c.cp(A=I(A, B)), c.lam([I(A, B)], a(h(I(A, B)), h(A))), nb))
        else:
            for v in (0, 1): tb("/", 0, v, 1, a(LN["nl"], na))
            tb("/", 1, 0, 1, a(LN["nr"], nb)); F = ("/", A, B); tb("/", 1, 1, 0, a(c.cp(A=F, B=no(B)), c.lam([F], a(LN["st"], h(F), h(A))), a(c.dni(A=B), h(B))))
    def ap(c, M, *ms):
        for m in ms:
            a, b = c.s.concl(fo(M)); assert a == fo(m), "premise"; M = c.s.mp(M, m) if isinstance(M, Th) and isinstance(m, Th) else ("m", M, m, b)
        return M
    def lam(c, hs, t):
        for H in reversed(hs):
            memo = {}
            def go(t):                                         # None if H is not used
                if id(t) in memo: return memo[id(t)]
                if isinstance(t, Th): r = None
                elif t[0] == "h": r = c.I(A=H) if t[1] == H else None
                else:
                    x, y = go(t[1]), go(t[2])
                    if x is None and y is None: r = None
                    else: p, q = c.s.concl(fo(t[1])); r = c.ap(c.S(A=H, B=p, C=q), x or c.K_(H, t[1]), y or c.K_(H, t[2]))
                memo[id(t)] = r; return r
            t = go(t) or c.K_(H, t)
        return t
    def K_(c, H, t): return c.ap(c.K(A=fo(t), B=H), t)
    def prove(c, f):
        L = sorted(lets(f)); no = c.s.no
        def row(x, v):
            if isinstance(x, str): return ("h", x if v[x] else no(x))
            if x[0] == "-": r = row(x[1], v); return c.ap(c.dni(A=x[1]), r) if ev(x[1], v) else r
            return c.ap(c.tab[x[0], int(bool(ev(x[1], v))), int(bool(ev(x[2], v)))](A=x[1], B=x[2]), row(x[1], v), row(x[2], v))
        def el(i, v):
            if i == len(L): return row(f, v)
            p = L[i]; return c.ap(c.cas(A=p, C=f), c.lam([p], el(i + 1, {**v, p: 1})), c.lam([no(p)], el(i + 1, {**v, p: 0})))
        r = el(0, {}); return isinstance(r, Th) and r.f == f
def forms(o, un, L, m):
    by = [list(L)]
    for k in range(1, m + 1): by.append([("-", x) for x in by[-1] if un] + [(o, x, y) for i in range(k) for x in by[i] for y in by[k - 1 - i]])
    return [f for b in by for f in b]
def comp(s, D, o, un, L, m, extra=()):
    c = Cal(s, D["K"], D["S"], D["N"]); fs = [f for f in forms(o, un, L, m) if taut(f)]
    assert all(c.prove(f) for f in fs) and all(c.prove(f) for f in extra); return f"{len(fs)} formulas" + (f" and {len(extra)} longer ones" if extra else "")
J(lambda: comp(g, LG, ">", 1, "ABC", 3, LUK + [parse("(((A->B)->A)->A)")]), "long formula: section 4 with my own code proves every identical formula in A, B, C with at most 3 connectives, Lukasiewicz's three, Peirce's")
J(lambda: comp(n, LN, "/", 0, "ABC", 4, [NIC, LN["l1"].f]), "Nicod: the same, every identical stroke formula in A, B, C with at most 4 strokes, and his axiom itself")
def refuse():
    c = Cal(g, LG["K"], LG["S"], LG["N"]); bad = [f for f in forms(">", 1, "AB", 2) if not taut(f)]; no = 0
    for f in bad:
        try: no += not c.prove(f)
        except AssertionError: no += 1
    return no == len(bad) and f"{no} refused"
J(refuse, "control: my procedure proves none of the non-identical formulas in A, B with at most 2 connectives")

# ---- attempt to refute: tables that keep the rule and the axiom but fail a tautology
def tables(k, stroke):
    N_ = k ** (k * k + (0 if stroke else k)); hit = kept = 0
    dig = lambda j, c: (c // k ** j) % k
    for d in range(1, k):
        c = np.arange(N_); T = np.stack([dig(j, c) for j in range(k * k)], 1).astype(np.int8)
        U = None if stroke else np.stack([dig(k * k + j, c) for j in range(k)], 1).astype(np.int8)
        def val(f, v, T, U, r):
            if isinstance(f, str): return np.full(len(r), v[f])
            if f[0] == "-": return U[r, val(f[1], v, T, U, r)]
            return T[r, k * val(f[1], v, T, U, r).astype(int) + val(f[2], v, T, U, r)]
        def filt(f, T, U):
            L = sorted(lets(f)); vs = list(itertools.product(range(k), repeat=len(L))); np.random.default_rng(1).shuffle(vs)
            for r in vs:
                if not len(T): break
                m = val(f, dict(zip(L, r)), T, U, np.arange(len(T))) < d; T = T[m]; U = None if U is None else U[m]
            return T, U
        ok = np.ones(N_, bool)
        for x, y, z in itertools.product(range(k), repeat=3):
            if x < d and z >= d: ok &= ~((T[np.arange(N_), k * x + T[:, k * y + z]] < d) if stroke else (T[:, k * x + z] < d))
        T = T[ok]; U = None if U is None else U[ok]; T, U = filt(NIC if stroke else LONG, T, U); kept += len(T)
        s = n if stroke else g; I, no = s.im, s.no
        tests = list(s.KSN()) + [I(no(no("A")), "A"), I("A", no(no("A"))), I(I(I("A", "B"), "A"), "A"), I(I(no("A"), "A"), "A")] + ([pi("A"), parse("((A/B)/((B/A)/(B/A)))")] if stroke else [])
        for f in tests: hit += len(filt(f, T, U)[0]) != len(T)
    return kept, hit
def tj(stroke):
    a, b = tables(2, stroke), tables(3, stroke); return a[1] + b[1] == 0 and a[0] > 0 and f"{a[0]} two-valued and {b[0]} three-valued tables keep rule and axiom, none refutes a test formula"
J(lambda: tj(True), "attempt to refute, Nicod: all 2- and 3-valued stroke tables with their designated values")
J(lambda: tj(False), "attempt to refute, long formula: all 2- and 3-valued tables for -> and the bar")
