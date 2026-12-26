"""Referee's own checks; uses no code of the first reader.  Formulas: letter | ('-',x) | ('>',x,y) | ('v',x,y) | ('/',x,y)."""
import os, re, sys, itertools
sys.setrecursionlimit(100000)
HERE = os.path.dirname(os.path.abspath(__file__)); n_ = 0
def J(msg, fn):
    global n_; n_ += 1
    try: r = fn(); ok = bool(r); x = "" if r is True else f" [{r}]"
    except Exception as e: ok = False; x = f" ({type(e).__name__} {str(e)[:100]})"
    print(f"J{n_:02d} {'PASS' if ok else 'FAIL'} {msg}{x}")
def parse(t):
    t = t.replace("->", ">").replace(" ", ""); i = 0
    def unit():
        nonlocal i
        c = t[i]; i += 1
        if c == "~": return ("-", unit())
        if c == "(":
            a = unit(); o = t[i]; i += 1; b = unit(); assert t[i] == ")" and o in ">v/"; i += 1; return (o, a, b)
        m = re.match(r"[A-Z]\d*", t[i-1:]); i += len(m[0]) - 1; return m[0]
    r = unit(); assert i == len(t), t; return r
def sb(f, m): return m.get(f, f) if isinstance(f, str) else (f[0],) + tuple(sb(x, m) for x in f[1:])
def let(f): return {f} if isinstance(f, str) else set().union(*map(let, f[1:]))
def val(f, v):
    if isinstance(f, str): return v[f]
    if f[0] == "-": return not val(f[1], v)
    a, b = val(f[1], v), val(f[2], v); return {">": b or not a, "v": a or b, "/": not (a and b)}[f[0]]
def taut(f):
    l = sorted(let(f)); return all(val(f, dict(zip(l, r))) for r in itertools.product((False, True), repeat=len(l)))
# my own copy of the formulas, from the photograph of page 16
Kt = "(A>(B>A))"; Ft = "((~C>(Q>~P))>((C>(Q>R))>((P>Q)>(P>R))))"
G = parse(f"(({Kt}>({Ft}>T))>(U>T))"); Fo = parse(Ft)
NIC = parse("((A/(B/C))/((D/(D/D))/((E/B)/((A/E)/(A/E)))))")
AX = {"long": [G], "Nicod": [NIC], "Lukasiewicz": [parse(x) for x in ("((A>B)>((B>C)>(A>C)))", "(A>(~A>B))", "((~A>A)>A)")],
      "Whitehead-Russell": [parse(x) for x in ("(~(AvA)vA)", "(~Av(BvA))", "(~(AvB)v(BvA))", "(~(~AvB)v(~(CvA)v(CvB)))")]}
MODE = {"long": ">", "Lukasiewicz": ">", "Whitehead-Russell": "v", "Nicod": "/"}
def ops(mode):
    n = (lambda a: ("/", a, a)) if mode == "/" else (lambda a: ("-", a))
    i = {">": lambda a, b: (">", a, b), "v": lambda a, b: ("v", ("-", a), b), "/": lambda a, b: ("/", a, ("/", b, b))}[mode]
    return n, i
def KSN(mode):
    n, i = ops(mode)
    return {"K": i("A", i("B", "A")), "S": i(i("A", i("B", "C")), i(i("A", "B"), i("A", "C"))), "N": i(i(n("B"), n("A")), i("A", "B"))}
def det(mode, M, m):
    if mode == ">": assert M[0] == ">" and M[1] == m; return M[2]
    if mode == "v": assert M[0] == "v" and M[1] == ("-", m); return M[2]
    assert M[0] == "/" and M[1] == m and M[2][0] == "/"; return M[2][2]
J("long formula, Nicod's and the other seven, copied by me from the photograph, are identical", lambda: all(taut(f) for l in AX.values() for f in l))
def listing():
    out = []; cur = None; lines = []
    txt = open(os.path.join(HERE, "../proof/checks/proofs.txt"), encoding="utf8").read().splitlines()
    for ln in txt:
        if ln.startswith("== "): cur = ln[3:].split(":")[0]; mode = MODE[cur]; F = {}; tot = 0; seen = set(); continue
        m = re.match(r"\s+([KSN]) is line (\d+)$", ln)
        if m:
            assert F[int(m[2])] == KSN(mode)[m[1]]; seen.add(m[1])
            if len(seen) == 3: out.append(f"{cur} {len(F)}")
            continue
        m = re.match(r"(\d+)\. (.*?)   \[(.*)\]$", ln); k = int(m[1]); f = parse(m[2]); w = m[3]; assert k == len(F) + 1
        if w.startswith("axiom"): assert f in AX[cur]
        elif "detached with" in w:
            a, b = map(int, re.match(r"(\d+), detached with (\d+)$", w).groups()); assert f == det(mode, F[a], F[b])
        else:
            a, s = re.match(r"(\d+), put (.*)$", w).groups()
            assert f == sb(F[int(a)], {p.split(":=")[0]: parse(p.split(":=")[1]) for p in s.split(", ")})
        F[k] = f
    assert len(out) == 4; return "; ".join(out)
J("proofs.txt read by my own parser: every line is an axiom, a substitution or a detachment, and K, S, N are reached in all four systems", listing)
# --- my kernel: (formula, how); hyps only as explicit leaves; substitution refused below a hypothesis
class T:
    def __init__(s, f, how, open_): s.f, s.how, s.open = f, how, open_
class Sy:
    def __init__(s, mode, ax): s.m = mode; s.n, s.i = ops(mode); s.axs = ax
    def ax(s, k=0, **m): return s.sub(T(s.axs[k], ("ax",), False), **m)
    def sub(s, t, **m): assert not t.open; return T(sb(t.f, m), ("sub",), False)
    def mp(s, M, *ms):
        for m in ms: M = T(det(s.m, M.f, m.f), ("mp", M, m), M.open or m.open)
        return M
    def hyp(s, f): return T(f, ("hyp",), True)
    def ded(s, h, t):
        if t.how == ("hyp",) and t.f == h: return s.sub(s.I, A=h)
        def has(x): return x.open and ((x.how == ("hyp",) and x.f == h) or (x.how[0] == "mp" and (has(x.how[1]) or has(x.how[2]))))
        if not has(t): return s.mp(s.sub(s.K, A=t.f, B=h), t)
        M, m = t.how[1:]; assert M.f == s.i(m.f, t.f), "Nicod's rule with Y other than Z"
        return s.mp(s.sub(s.S, A=h, B=m.f, C=t.f), s.ded(h, M), s.ded(h, m))
L = Sy(">", [G]); Q = Sy("/", [NIC])
def sec1():
    s = L; K0 = KSN(">")["K"]; i = s.i; n = s.n
    K1 = i(K0, i(Fo, K0)); a = s.ax(T=K0); assert a.f == i(K1, i("U", K0)) and K1 == sb(K0, dict(A=K0, B=Fo))
    b = s.ax(A=K0, B=Fo, T=K0); assert b.f == i(i(K1, i(Fo, K0)), i("U", K0))
    c = s.mp(b, s.sub(a, U=Fo)); s.K = s.mp(s.sub(c, U=c.f), c); assert s.K.f == K0
    d = s.sub(s.K, A=Fo, B="W"); e = s.mp(s.sub(s.K, A=d.f, B=K0), d); g = s.mp(s.ax(T=i("W", Fo)), e)
    s.F = s.mp(s.sub(g, U=K0, W=K0), s.K, s.K); assert s.F.f == Fo
    s.S = s.mp(s.sub(s.F, C="P"), s.sub(s.K, A=n("P"), B="Q")); s.S = s.sub(s.S, P="A", Q="B", R="C"); assert s.S.f == KSN(">")["S"]
    s.I = s.mp(s.sub(s.S, B=i("A", "A"), C="A"), s.sub(s.K, B=i("A", "A")), s.sub(s.K, B="A"))
    t = s.I; h = s.hyp(i(n("B"), n("A")))
    first = s.ded(n("B"), s.mp(s.sub(s.K, A=n("A"), B=t.f), s.mp(h, s.hyp(n("B")))))
    x = s.mp(s.sub(s.F, C="B", R="B", P="A", Q=t.f), first, s.sub(s.K, A="B", B=t.f), s.mp(s.sub(s.K, A=t.f, B="A"), t))
    s.N = s.ded(h.f, x); assert s.N.f == KSN(">")["N"]; return True
J("section 1, steps 1-6 rebuilt from the text: long formula gives K, F, S, N", sec1)
def sec2():
    s = Q; n, i = s.n, s.i; st = lambda a, b: ("/", a, b); pi = lambda d: st(d, st(d, d)); Sg = lambda a, b, e: st(st(e, b), n(st(a, e)))
    def r1(t, W): X, Y, Z = t.f[1], t.f[2][1], t.f[2][2]; r = s.mp(s.ax(A=X, B=Y, C=Z, E=W), t); assert r.f == st(st(W, Y), n(st(X, W))); return r
    def r2(t, D):   # V/(P/W) gives (W/pi)/V
        V, P, W = t.f[1], t.f[2][1], t.f[2][2]
        r = s.mp(r1(r1(s.ax(A=P[1], B=P[2][1], C=P[2][2], D=D), W), V), t); assert r.f == st(st(W, pi(D)), V); return r
    three = lambda a, b, c, e, D: r2(s.ax(A=a, B=b, C=c, E=e, D="G"), D)
    p = st("A", st("B", "C")); assert three("A", "B", "C", "E", "D").f == st(st(Sg("A", "B", "E"), pi("D")), p)
    for S1 in ("H", Sg("D", "D", "E1")):
        y = three(p, S1, pi("D1"), "E", "D"); four = r2(y, "D")
        assert four.f == st(st(st(S1, pi("D1")), pi("D")), st(Sg(p, S1, "E"), pi("D")))
    s.id = s.mp(four, three("D", "D", "D", "E1", "D1")); assert s.id.f == pi("D")
    id_ = lambda a: s.sub(s.id, D=a); sw = r1(id_("A"), "B"); assert sw.f == i(st("B", "A"), st("A", "B"))
    fl = lambda t: s.mp(s.sub(sw, B=t.f[1], A=t.f[2]), t)
    swp = lambda a, b: s.sub(sw, B=a, A=b)          # a/b -> b/a
    def ch(p, q): return s.mp(r1(p, n(q.f[2][1])), fl(q))
    def toY(t): return s.mp(r1(t, n(t.f[2][1])), fl(id_(t.f[2][1])))
    def toZ(t):
        X, (_, Y, Z) = t.f[1], t.f[2]
        w = s.mp(r1(swp(Z, Y), X), t); return toY(fl(w))
    a7 = toZ(s.ax()); assert a7.f == i(p, i(st("E", "B"), st("A", "E")))
    c = s.sub(a7, C="B", E=n("C")); q = swp("B", n("C")); X = i("A", "C"); mid = i(st(n("C"), "B"), X)
    inner = r1(q, n(X))   # (~X/(~C/B)) -> ((B/~C)/~X)
    s.l1 = ch(c, ch(swp(st(n("C"), "B"), n(X)), inner)); assert s.l1.f == i(i("A", "B"), i(i("B", "C"), X))
    # ~(A/B)->A and ->B, turned round: ~A->(A/B), ~B->(A/B)
    base = fl(id_(st("A", "B")))
    y1, z1 = toY(base), toZ(base); assert y1.f == i(n(st("A", "B")), "A") and z1.f == i(n(st("A", "B")), "B")
    s.nl, s.nr = fl(y1), fl(z1)
    assert s.nl.f == st(n("A"), n(st("A", "B"))) == i(n("A"), st("A", "B")) and s.nr.f == i(n("B"), st("A", "B"))
    dn = fl(s.mp(r1(fl(id_(n(n("A")))), "A"), id_("A"))); assert dn.f == i("A", n(n("A")))
    s.l2 = ch(dn, s.sub(s.nl, A=n("A"), B=n("B"))); assert s.l2.f == i("A", i(n("A"), "B"))
    s.l3 = fl(id_(n("A"))); assert s.l3.f == i(i(n("A"), "A"), "A")
    s.st = ch(r1(fl(id_(n("B"))), "A"), swp(n(n("B")), "A")); assert s.st.f == i(st("A", "B"), i("A", n("B"))); return True
J("section 2, steps 1-8 rebuilt from the text: Nicod's formula and rule give D/(D/D), exchange, chain, Lukasiewicz's three, three stroke lemmas", sec2)
def lemmas(s):
    n, i = s.n, s.i; S = s.sub; h = s.hyp; A, B, C = "ABC"
    if s is Q:   # K, S, N as theorems: accepted from the listing checked in J02
        for k, f in KSN("/").items(): setattr(s, k, T(f, ("J02",), False))
        s.I = s.sub(s.id, D="A")
    na, nna = n(A), n(n(A))
    s.efq = s.ded(na, s.mp(s.N, s.mp(S(s.K, A=na, B=n(B)), h(na)))); assert s.efq.f == i(na, i(A, B))
    x = s.mp(S(s.N, A=nna, B=A), s.mp(S(s.efq, A=na, B=n(nna)), h(nna))); s.dne = s.ded(nna, s.mp(x, h(nna)))
    s.dni = s.mp(S(s.N, B=nna), S(s.dne, A=na)); assert s.dni.f == i(A, nna)
    ab = h(i(A, B)); s.cp = s.ded(ab.f, s.mp(S(s.N, A=n(B), B=na), s.ded(nna, s.mp(S(s.dni, A=B), s.mp(ab, s.mp(s.dne, h(nna)))))))
    t = s.I.f; x, y = h(i(A, C)), h(i(na, C)); c = s.mp(y, s.mp(s.mp(S(s.cp, B=C), x), h(n(C))))
    b = s.ded(n(C), s.mp(S(s.efq, A=C, B=n(t)), h(n(C)), c)); s.cas = s.ded(x.f, s.ded(y.f, s.mp(S(s.N, A=t, B=C), b, s.I)))
    assert s.cas.f == i(i(A, C), i(i(na, C), C)); s.tab = {}
    def tab(x, y, body, f): X, Y = (A if x else na), (B if y else n(B)); r = s.ded(X, s.ded(Y, body)); assert not r.open and r.f == i(X, i(Y, f)); s.tab[x, y] = r
    if s is L:
        g = i(A, B)
        for y in (0, 1): tab(0, y, s.mp(s.efq, h(na)), g)
        tab(1, 1, s.mp(S(s.K, A=B, B=A), h(B)), g)
        tab(1, 0, s.mp(s.mp(S(s.cp, A=g), s.ded(g, s.mp(h(g), h(A)))), h(n(B))), n(g))
    else:
        g = ("/", A, B)
        for y in (0, 1): tab(0, y, s.mp(s.nl, h(na)), g)
        tab(1, 0, s.mp(s.nr, h(n(B))), g)
        tab(1, 1, s.mp(s.mp(S(s.cp, A=g, B=n(B)), s.ded(g, s.mp(s.st, h(g), h(A)))), s.mp(S(s.dni, A=B), h(B))), n(g))
    return True
J("section 4 (b), long formula: four cases of the arrow, double negation, proof by cases, derived by me", lambda: lemmas(L))
J("section 4 (b), Nicod: four cases of the stroke, double negation, proof by cases, derived by me", lambda: lemmas(Q))
def prove(s, f):
    ls = sorted(let(f))
    def go(g, v):
        if isinstance(g, str): return s.hyp(g if v[g] else s.n(g))
        if g[0] == "-": r = go(g[1], v); return s.mp(s.sub(s.dni, A=g[1]), r) if val(g[1], v) else r
        return s.mp(s.sub(s.tab[int(val(g[1], v)), int(val(g[2], v))], A=g[1], B=g[2]), go(g[1], v), go(g[2], v))
    def el(k, v):
        if k == len(ls): return go(f, v)
        p = ls[k]; return s.mp(s.sub(s.cas, A=p, C=f), s.ded(p, el(k+1, {**v, p: True})), s.ded(s.n(p), el(k+1, {**v, p: False})))
    r = el(0, {}); assert r.f == f and not r.open; return r
def small(s, ls, size):
    by = [list(ls)]
    for k in range(1, size + 1):
        by.append(([("-", x) for x in by[k-1]] if s is L else []) + [(s.m, x, y) for a in range(k) for x in by[a] for y in by[k-1-a]])
    fs = [f for b in by for f in b]; ts = [f for f in fs if taut(f)]
    for f in ts: prove(s, f)
    return f"{len(ts)} of {len(fs)}"
J("statement itself, long formula: my procedure proves every identical formula in A, B, C with at most 3 connectives", lambda: small(L, "ABC", 3))
J("statement itself, Nicod: my procedure proves every identical formula in A, B, C with at most 4 strokes", lambda: small(Q, "ABC", 4))
def subst():
    f = (">", "A", "B")            # from the hypothesis A the rule of substitution gives B; were A->B derivable it would be identical
    return sb("A", {"A": "B"}) == "B" and not taut(f)
J("4(a) as worded fails with the rule of substitution: A yields B by substitution, A->B is not identical, hence not derivable", subst)
def oddvalue():
    """Values v with v(X/X) = not v(X), v(X/(Z/Z)) = v(X) -> v(Z); every other stroke (a 'loose' one) gets a value at will.
    All instances of K, S, N are true under every such v.  So a loose X/(Y/Z) is never a consequence of K, S, N (put it false),
    Nicod's rule with Y other than Z never comes into play, and what some v makes false is not derivable from K, S, N."""
    J_ = lambda a, b: ("/", a, b); sq = lambda f: not isinstance(f, str) and f[1] == f[2]
    def v(f, w):
        if isinstance(f, str): return w(f)
        if sq(f): return not v(f[1], w)
        if sq(f[2]): return (not v(f[1], w)) or v(f[2][1], w)
        return w(f)
    pool = ["A", "B"]; pool += [J_(x, y) for x in pool for y in pool]; pool += [J_(x, y) for x in pool[:6] for y in pool[2:6]]
    import random
    rnd = random.Random(5); c = 0
    for _ in range(4):
        mem = {}
        w = lambda f: mem.setdefault(f, rnd.random() < .5)
        for x, y, z in itertools.product(pool, repeat=3):
            for f in KSN("/").values():
                assert v(sb(f, {"A": x, "B": y, "C": z}), w); c += 1
    loose = J_("A", J_("B", "C")); bad = J_(loose, J_(J_("A", J_("C", "C")), J_("A", J_("C", "C"))))
    assert taut(bad) and not v(bad, lambda f: f in ("A", loose)) and not v(loose, lambda f: f == "A")
    return f"{c} instances true, the implication false"
J("4(a) in Nicod's system: K, S, N alone do not give (A/(B/C))->(A->C), which his rule needs under a hypothesis", oddvalue)
def closing():
    f = ("/", ("/", "A", ("/", "B", "C")), ("/", ("/", "A", ("/", "C", "C")),) * 1 + (("/", "A", ("/", "C", "C")),))
    prove(Q, f); return True
J("that missing implication (A/(B/C))->(A->C) is itself derivable in Nicod's system", closing)
