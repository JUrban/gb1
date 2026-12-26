"""Referee's own checks.  Nothing is imported from proof/; proof/checks/proofs.txt is read as data and re-decided here."""
import itertools, os, re, sys, random
sys.setrecursionlimit(200000)
HERE = os.path.dirname(os.path.abspath(__file__))
cnt = 0
def J(msg, fn):
    global cnt; cnt += 1
    try: r = fn(); ok = r is True or isinstance(r, str); extra = "" if r is True else f" [{r}]"
    except Exception as e: ok, extra = False, f" ({type(e).__name__}: {str(e)[:90]})"
    print(f"J{cnt:02d} {'PASS' if ok else 'FAIL'} {msg}{extra}")
# ---- formulas: letters are str; ('~',x) ('>',x,y) ('v',x,y) ('/',x,y)
def parse(s):
    toks = re.findall(r"->|[A-Z]\d*|[~()v/]", s); pos = 0
    assert "".join(toks) == s.replace(" ", ""), s
    def un():
        nonlocal pos
        t = toks[pos]; pos += 1
        if t == "~": return ("~", un())
        if t == "(":
            a = un(); o = toks[pos]; pos += 1
            assert o in ("->", "v", "/"); b = un(); assert toks[pos] == ")"; pos += 1
            return ({"->": ">"}.get(o, o), a, b)
        assert t[0].isupper(); return t
    r = un(); assert pos == len(toks), s; return r
def sb(f, m): return m.get(f, f) if isinstance(f, str) else (f[0],) + tuple(sb(x, m) for x in f[1:])
def let(f): return {f} if isinstance(f, str) else set().union(*map(let, f[1:]))
def val(f, v):
    if isinstance(f, str): return v[f]
    if f[0] == "~": return 1 - val(f[1], v)
    a, b = val(f[1], v), val(f[2], v)
    return max(1 - a, b) if f[0] == ">" else max(a, b) if f[0] == "v" else 1 - a * b
def taut(f):
    L = sorted(let(f)); return all(val(f, dict(zip(L, r))) for r in itertools.product((0, 1), repeat=len(L)))
def match(s, f, m):
    if isinstance(s, str): return m.setdefault(s, f) == f
    return not isinstance(f, str) and s[0] == f[0] and all(match(x, y, m) for x, y in zip(s[1:], f[1:]))
# ---- the axioms, typed by the referee from the photographs of page 16
F_ = "((~C->(Q->~P))->((C->(Q->R))->((P->Q)->(P->R))))"
AX = {
 "long": ["(((A->(B->A))->(" + F_ + "->T))->(U->T))"],
 "Lukasiewicz": ["((A->B)->((B->C)->(A->C)))", "(A->(~A->B))", "((~A->A)->A)"],
 "Nicod": ["((A/(B/C))/((D/(D/D))/((E/B)/((A/E)/(A/E)))))"],
 "Whitehead-Russell": ["(~(A v A) v A)", "(~A v (B v A))", "(~(A v B) v (B v A))", "(~(~A v B) v (~(C v A) v (C v B)))"]}
AX = {k: [parse(x) for x in v] for k, v in AX.items()}
class Sg:
    def __init__(s, kind): s.k = kind
    def n(s, a): return ("/", a, a) if s.k == "Nicod" else ("~", a)
    def i(s, a, b):
        return ("/", a, ("/", b, b)) if s.k == "Nicod" else ("v", ("~", a), b) if s.k[0] == "W" else (">", a, b)
    def det(s, M, m, c):
        if s.k == "Nicod": return M[0] == "/" and M[1] == m and M[2][0] == "/" and M[2][2] == c
        return M == s.i(m, c)
    def cut(s, M):
        if s.k == "Nicod": assert M[0] == "/" and M[2][0] == "/" and M[2][1] == M[2][2]; return M[1], M[2][1]
        if s.k[0] == "W": assert M[0] == "v" and M[1][0] == "~"; return M[1][1], M[2]
        assert M[0] == ">"; return M[1], M[2]
    def goals(s):
        i, n, (A, B, C) = s.i, s.n, "ABC"
        return {"K": i(A, i(B, A)), "S": i(i(A, i(B, C)), i(i(A, B), i(A, C))), "N": i(i(n(B), n(A)), i(A, B))}
J("the four axiom sets as I read them in the ink are identical", lambda: all(taut(f) for v in AX.values() for f in v))
# ---- proofs.txt replayed by a separate checker
txt = open(os.path.join(HERE, "..", "proof", "checks", "proofs.txt"), encoding="utf8").read()
blocks = dict(re.findall(r"^== ([\w-]+): [^\n]*\n(.*?)(?=^== |\Z)", txt, re.M | re.S))
PROVED = {}
def replay(name):
    s = Sg(name); L = {}; named = {}
    for ln in blocks[name].strip("\n").split("\n"):
        m = re.fullmatch(r"\s*([KSN]) is line (\d+)", ln)
        if m: named[m[1]] = L[int(m[2])]; continue
        k, f, why = re.fullmatch(r"(\d+)\. (.*?)   \[(.*)\]", ln).groups(); k, f = int(k), parse(f)
        assert k == len(L) + 1
        if why.startswith("axiom"): ok = f in AX[name]
        elif "detached" in why: a, b = map(int, re.fullmatch(r"(\d+), detached with (\d+)", why).groups()); ok = s.det(L[a], L[b], f)
        else: ok = match(L[int(why.split(",")[0])], f, {})
        assert ok, f"line {k}"; L[k] = f
    assert named == s.goals(); PROVED[name] = set(L.values()); return f"{len(L)} lines"
for nm in AX: J(f"{nm}: every line of proofs.txt is an axiom, a substitution instance or a detachment; K, S, N reached", lambda nm=nm: replay(nm))
# ---- section 1 and 2 done again, literally as the text says, with formulas given in full
def sec1():
    s = Sg("long"); i, n = s.i, s.n; G = AX["long"][0]; K = i("A", i("B", "A")); F = parse(F_); g = s.goals()
    def mp(M, m): a, b = s.cut(M); assert a == m; return b
    K1 = i(K, i(F, K)); one = sb(G, {"T": K}); assert one == i(K1, i("U", K)) and match(K, K1, {})
    two = sb(G, {"A": K, "B": F, "T": K}); assert two == i(i(K1, i(F, K)), i("U", K))
    th = mp(two, sb(one, {"U": F})); assert th == i("U", K); assert mp(sb(th, {"U": th}), th) == K
    kk = lambda a, b: i(a, i(b, a)); wf = i("W", F)
    x = mp(sb(G, {"T": wf}), mp(kk(kk(F, "W"), K), kk(F, "W"))); assert x == i("U", wf)
    assert mp(sb(mp(sb(x, {"U": K}), K), {"W": K}), K) == F
    assert mp(sb(F, {"C": "P"}), kk(n("P"), "Q")) == sb(g["S"], {"A": "P", "B": "Q", "C": "R"})
    ss = lambda a, b, c: i(i(a, i(b, c)), i(i(a, b), i(a, c)))
    H, t = i(n("B"), n("A")), K; f6 = sb(F, {"C": "B", "R": "B", "P": "A", "Q": t})
    M1, r = s.cut(f6); M2, r2 = s.cut(r); M3, e = s.cut(r2); assert e == i("A", "B") and M2 == kk("B", t) and M3 == i("A", t)
    assert mp(kk(t, "A"), t) == M3; c = kk(n("A"), t)
    hm = mp(ss(n("B"), n("A"), i(t, n("A"))), mp(kk(c, n("B")), c)); assert hm == i(H, M1)
    cur = mp(kk(f6, H), f6)
    for M, hM in ((M1, hm), (M2, mp(kk(M2, H), M2)), (M3, mp(kk(M3, H), M3))):
        cur = mp(mp(ss(H, M, s.cut(s.cut(cur)[1])[1]), cur), hM)
    return cur == g["N"]
J("section 1, steps 1-6, each made by me from exactly the lines it names: K, F, S, N", sec1)
LAWS = []
def sec2():
    j = lambda a, b: ("/", a, b); s = Sg("Nicod"); i, n = s.i, s.n; ax = AX["Nicod"][0]
    def mp(M, m): assert M[0] == "/" and M[1] == m and M[2][0] == "/"; return M[2][2]
    A_ = lambda a, b, c, d, e: sb(ax, dict(zip("ABCDE", (a, b, c, d, e)))); pi = lambda d: j(d, j(d, d))
    Si = lambda a, b, e: j(j(e, b), n(j(a, e)))
    def r1(p, w): x, (_, y, z) = p[1], p[2]; r = mp(A_(x, y, z, "D", w), p); assert r == j(j(w, y), n(j(x, w))); return r
    def r2(p, d): v, (_, P, W) = p[1], p[2]; r = mp(r1(r1(A_(P[1], P[2][1], P[2][2], d, "E"), W), v), p); assert r == j(j(W, pi(d)), v); return r
    th3 = lambda a, b, c, e, d: r2(A_(a, b, c, "D", e), d)
    P = j("A", j("B", "C")); assert th3("A", "B", "C", "E", "D") == j(j(Si("A", "B", "E"), pi("D")), P)
    four = lambda S1: r2(th3(P, S1, pi("D1"), "E", "D"), "D")
    for S1 in ("Z", Si("D", "D", "E")): assert four(S1) == j(j(j(S1, pi("D1")), pi("D")), j(Si(P, S1, "E"), pi("D")))
    I5 = mp(four(Si("D", "D", "E")), th3("D", "D", "D", "E", "D1")); assert I5 == pi("D") == i("D", "D")
    idn = lambda x: sb(I5, {"D": x}); sw = lambda a, b: r1(idn(b), a)          # (a/b)->(b/a)
    assert sw("B", "A") == i(j("B", "A"), j("A", "B")); fl = lambda p: mp(sw(p[1], p[2]), p)
    def ch(p, q): x, y = s.cut(p); y2, z = s.cut(q); assert y == y2; r = mp(r1(p, n(z)), fl(q)); assert r == i(x, z); return r
    def toZ(p): x, (_, y, z) = p[1], p[2]; w = fl(mp(r1(sw(z, y), x), p)); r = mp(r1(w, n(z)), fl(idn(z))); assert r == i(x, z); return r
    def toY(p): x, (_, y, z) = p[1], p[2]; return toZ(fl(mp(r1(sw(z, y), x), p)))
    assert toZ(j("X", j("Y", "Z"))) == i("X", "Z") and toY(j("X", j("Y", "Z"))) == i("X", "Y")
    a2 = toZ(ax); assert a2 == i(P, i(j("E", "B"), j("A", "E")))
    x = sb(a2, {"C": "B", "E": n("C")}); X = i("A", "C")
    u = sw("B", n("C")); suf = ch(sw(j(n("C"), "B"), n(X)), r1(u, n(X)))
    assert ch(x, suf) == AX_st[0]
    # ~A -> (A/B): (A/B)/~(A/B) seen as X/(Y/Z) after exchange
    q = j("A", "B"); w = fl(idn(q)); assert w == j(n(q), q); na = fl(toY(w)); assert na == i(n("A"), q)
    nb = fl(toZ(w)); assert nb == i(n("B"), q)
    d3 = fl(idn(n(n("A")))); assert d3 == i(n(n(n("A"))), n("A")); dn = fl(mp(r1(d3, "A"), idn("A"))); assert dn == i("A", n(n("A")))
    assert ch(dn, sb(na, {"A": n("A"), "B": n("B")})) == AX_st[1]
    LAWS.extend([na, nb, sw("A", "B"), r1(fl(idn(n("B"))), "A")])
    return fl(idn(n("A"))) == AX_st[2]
def st(f): s = Sg("Nicod"); return f if isinstance(f, str) else s.n(st(f[1])) if f[0] == "~" else s.i(st(f[1]), st(f[2]))
AX_st = [st(f) for f in AX["Lukasiewicz"]]
J("section 2, steps 1-8, each made by me from the axiom, rules (i), (ii) and the lines before it: D/(D/D), chain, Lukasiewicz's three", sec2)
def sec25():
    j = lambda a, b: ("/", a, b); x = j(j("Z", j("G", j("G", "G"))), j("D", j("D", "D"))); return not taut(x)
J("step 2.5: for an arbitrary S1 the minor premise is not even identical, so the restriction the text makes is needed", sec25)
# ---- section 4 with my own deduction theorem and induction; leaves are instances of proved schemas
class Comp(Sg):
    """term: (formula, 'thm') | (formula, 'hyp') | (formula, major, minor)"""
    def __init__(s, kind, op, extra):
        super().__init__(kind); s.op = op; s.sch = list(s.goals().values()) + extra; s.lib = {}; s.build()
    def T(s, f): return (f, "thm")
    def ap(s, M, *ms):
        for m in ms: a, b = s.cut(M[0]); assert a == m[0], "detachment"; M = (b, M, m)
        return M
    def kk(s, a, b): return s.T(s.i(a, s.i(b, a)))
    def lam(s, h, t):
        memo = {}
        def go(t):
            if id(t) in memo: return memo[id(t)]
            f = t[0]
            if f == h: hh = s.i(h, h); r = s.ap(s.T(s.i(s.i(h, s.i(hh, h)), s.i(s.i(h, hh), hh))), s.kk(h, hh), s.kk(h, h))
            elif len(t) == 2: r = s.ap(s.kk(f, h), t)
            else: x = t[2][0]; r = s.ap(s.T(s.i(s.i(h, s.i(x, f)), s.i(s.i(h, x), s.i(h, f)))), go(t[1]), go(t[2]))
            memo[id(t)] = r; assert r[0] == s.i(h, f); return r
        s.keep.append(t); return go(t)
    def put(s, nm, hs, t):
        for h in reversed(hs): t = s.lam(h, t)
        s.audit(t); s.lib[nm] = t[0]; s.sch.append(t[0]); return t
    def audit(s, t):
        seen = set(); st_ = [t]
        while st_:
            x = st_.pop()
            if id(x) in seen: continue
            seen.add(id(x))
            if len(x) == 2: assert x[1] == "thm" and any(match(c, x[0], {}) for c in s.sch), "leaf"
            else: assert s.det(x[1][0], x[2][0], x[0]); st_ += [x[1], x[2]]
        return len(seen)
    def I(s, nm, **m): return s.T(sb(s.lib[nm], m))
    def build(s):
        s.keep = []; i, n, H = s.i, s.n, lambda f: (f, "hyp"); A, B, C = "ABC"; g = s.goals()
        N = lambda b, a: s.T(sb(g["N"], {"A": a, "B": b}))
        s.put("efq", [n(A)], s.ap(N(B, A), s.ap(s.kk(n(A), n(B)), H(n(A)))))
        d = n(n(A)); s.put("dne", [d], s.ap(N(A, d), s.ap(s.I("efq", A=n(A), B=n(d)), H(d)), H(d)))
        s.put("dni", [], s.ap(N(d, A), s.I("dne", A=n(A))))
        s.put("cp", [i(A, B)], s.ap(N(n(A), n(B)), s.lam(d, s.ap(s.I("dni", A=B), s.ap(H(i(A, B)), s.ap(s.I("dne"), H(d)))))))
        f, h, t = i(A, C), i(n(A), C), i(A, i(B, A)); q = H(n(C))
        na = s.ap(s.I("cp", B=C), H(f), q); body = s.ap(s.I("efq", A=C, B=n(t)), q, s.ap(H(h), na))
        s.put("cases", [f, h], s.ap(N(C, t), s.lam(n(C), body), s.kk(A, B)))
        s.put("imp0", [A, n(B)], s.ap(s.I("cp", A=i(A, B), B=B), s.lam(i(A, B), s.ap(H(i(A, B)), H(A))), H(n(B))))
        F = (s.op, A, B); a, na, b, nb = H(A), H(n(A)), H(B), H(n(B)); T = s.T; s.tab = {}
        def tab(x, y, t, v):
            X, Y = A if x else n(A), B if y else n(B); r = s.put(f"t{x}{y}", [X, Y], t); s.tab[x, y] = r[0]
            assert r[0] == i(X, i(Y, F if v else n(F)))
        if s.op == ">":
            tab(0, 0, s.ap(s.I("efq"), na), 1); tab(0, 1, s.ap(s.I("efq"), na), 1); tab(1, 1, s.ap(s.kk(B, A), b), 1); tab(1, 0, s.ap(s.I("imp0"), a, nb), 0)
        if s.op == "v":
            o = lambda x, y: ("v", x, y); add = lambda x, y: T(i(x, o(y, x))); pe = lambda x, y: T(i(o(x, y), o(y, x)))
            for y in (0, 1): tab(1, y, s.ap(pe(B, A), s.ap(add(A, B), a)), 1)
            tab(0, 1, s.ap(add(B, A), b), 1)
            su = T(i(i(A, n(n(A))), i(o(B, A), o(B, n(n(A))))))     # r21 ; then ~~A v B is ~A -> B
            k = s.ap(pe(B, n(n(A))), s.ap(su, s.I("dni"), s.ap(pe(A, B), H(F)))); assert k[0] == i(n(A), B)
            tab(0, 0, s.ap(s.I("cp", A=F, B=B), s.lam(F, s.ap(k, na)), nb), 0)
        if s.op == "/":
            j = lambda x, y: ("/", x, y); e = {"A": A, "B": B}
            tab(0, 0, s.ap(T(i(n(A), F)), na), 1); tab(0, 1, s.ap(T(i(n(A), F)), na), 1); tab(1, 0, s.ap(T(i(n(B), F)), nb), 1)
            # (A/B)->(~~B/A) by (i) on ~~B->B, then exchange: A/~~B = A->~B
            z = s.ap(T(i(j(n(n(B)), A), j(A, n(n(B))))), s.ap(T(i(j(A, B), j(n(n(B)), A))), H(F))); assert z[0] == i(A, n(B))
            tab(1, 1, s.ap(s.I("cp", A=F, B=n(B)), s.lam(F, s.ap(z, a)), s.ap(s.I("dni", A=B), b)), 0)
    def prove(s, f):
        L = sorted(let(f)); s.keep = []
        def row(g, v):
            if isinstance(g, str): return (g if v[g] else s.n(g), "hyp")
            if g[0] == "~":
                r = row(g[1], v); return s.ap(s.I("dni", A=g[1]), r) if val(g[1], v) else r
            x, y = val(g[1], v), val(g[2], v)
            return s.ap(s.T(sb(s.tab[x, y], {"A": g[1], "B": g[2]})), row(g[1], v), row(g[2], v))
        def el(k, v):
            if k == len(L): r = row(f, v); assert r[0] == f, "not identical"; return r
            p = L[k]; x = s.lam(p, el(k + 1, {**v, p: 1})); y = s.lam(s.n(p), el(k + 1, {**v, p: 0}))
            return s.ap(s.I("cases", A=p, C=f), x, y)
        t = el(0, {}); assert t[0] == f; return s.audit(t)
j_ = lambda x, y: ("/", x, y); n_ = lambda x: j_(x, x)
SPEC = {"long": (">", []), "Lukasiewicz": (">", []), "Whitehead-Russell": ("v", AX["Whitehead-Russell"]),
        "Nicod": ("/", [parse("((A/A)/((A/B)/(A/B)))"), parse("((B/B)/((A/B)/(A/B)))"), parse("((A/B)/((B/A)/(B/A)))"),
                        ("/", j_("A", "B"), n_(j_(n_(n_("B")), "A")))])}
def small(op, neg, L, size):
    by = [list(L)]
    for k in range(1, size + 1): by.append(([("~", x) for x in by[k-1]] if neg else []) + [(op, x, y) for q in range(k) for x in by[q] for y in by[k-1-q]])
    return [f for b in by for f in b]
def comp(nm, size, L="AB"):
    op, ex = SPEC[nm]; c = Comp(nm, op, ex); fs = small(op, op != "/", L, size); m = k = r = 0
    for f in fs:
        if taut(f): k += 1; m = max(m, c.prove(f))
        else:
            r += 1
            if r % 20 == 0:
                try: c.prove(f); return False
                except AssertionError as e: assert str(e) == "not identical"
    return f"{k} of {len(fs)}, largest {m} nodes"
J("Nicod: the four stroke laws my tables for 4(b) use are formulas derived in the check of section 2", lambda: LAWS == SPEC["Nicod"][1])
def sec3():
    has = lambda nm, *fs: all(any(match(p, parse(f), {}) for p in PROVED[nm]) for f in fs)
    k = sb(AX["Whitehead-Russell"][1], {"B": ("~", "B")}) == Sg("Whitehead-Russell").goals()["K"]
    return k and has("Lukasiewicz", "(A->((A->B)->B))", "((A->(B->C))->(B->(A->C)))", "((A->(A->B))->(A->B))") and has("Whitehead-Russell", "(~(A v (B v C)) v (B v (A v C)))")
J("section 3: K is r20 with ~B for B; assertion, exchange, contraction and (Av(BvC))->(Bv(AvC)) stand in the replayed proofs", sec3)
for nm, z in (("long", 3), ("Lukasiewicz", 3), ("Whitehead-Russell", 3), ("Nicod", 5)):
    J(f"{nm}: my own section 4 (own deduction theorem, tables, induction): a derivation for every identical formula in A, B with at most {z} connectives, none for the sampled others", lambda nm=nm, z=z: comp(nm, z))
def three():
    rnd = random.Random(7); out = []
    def rf(op, d): return rnd.choice("ABC") if d == 0 or rnd.random() < .2 else ("~", rf(op, d-1)) if op != "/" and rnd.random() < .25 else (op, rf(op, d-1), rf(op, d-1))
    for nm, (op, ex) in SPEC.items():
        c = Comp(nm, op, ex); k = 0
        while k < 40:
            f = rf(op, 4)
            if len(let(f)) == 3 and taut(f): c.prove(f); k += 1
        out.append(f"{nm} {k}")
    return ", ".join(out)
J("random identical formulas in exactly three letters, depth at most 4, proved the same way (a sample)", three)
# ---- attack by models: a matrix with the axiom designated and the rule safe must designate the conclusions
def models():
    ks = [lambda t, a, b, c: 0]; tot = good = 0; V = range(3)
    for tb in itertools.product(V, repeat=9):
        t = lambda x, y: tb[3 * x + y]
        for D in ((0,), (0, 1)):              # up to renaming of the values
            tot += 1; imp = lambda a, b: t(a, t(b, b)); n = lambda a: t(a, a)
            if any(t(t(a, t(b, c)), t(t(d, t(d, d)), t(t(e, b), t(t(a, e), t(a, e))))) not in D for a, b, c, d, e in itertools.product(V, repeat=5)): continue
            if any(x in D and t(x, t(y, z)) in D and z not in D for x, y, z in itertools.product(V, repeat=3)): continue
            good += 1
            for a, b, c in itertools.product(V, repeat=3):
                assert imp(a, a) in D and imp(a, imp(b, a)) in D and imp(imp(n(b), n(a)), imp(a, b)) in D and imp(imp(a, imp(b, c)), imp(imp(a, b), imp(a, c))) in D
    assert good; return f"{good} models among {tot} matrices"
J("Nicod: no matrix of three values with the axiom designated and his rule safe fails K, S, N or D/(D/D)", models)
