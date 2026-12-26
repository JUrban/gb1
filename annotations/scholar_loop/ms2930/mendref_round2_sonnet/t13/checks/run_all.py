"""Referee's own checks. No code of the first reader is imported; only his proofs.txt is read (J07) as data."""
import os, re, itertools, random
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
def report(n, fn, msg):
    try: r = fn(); print(f"J{n:02d} {'PASS' if r else 'FAIL'} {msg}" + (f" [{r}]" if isinstance(r, str) else ""))
    except Exception as e: print(f"J{n:02d} FAIL {msg} ({type(e).__name__} {str(e)[:100]})")

# formulas: letter | ('n',x) | ('i',x,y) | ('o',x,y) | ('s',x,y)
def parse(t):
    tok = re.findall(r"->|[A-Za-z]\d*|[()~/]| v ", t); p = [0]
    def peek(): return tok[p[0]] if p[0] < len(tok) else None
    def take(): p[0] += 1; return tok[p[0] - 1]
    def unary():
        x = take()
        if x == "~": return ("n", unary())
        if x == "(": f = expr(); assert take() == ")"; return f
        assert x.isalnum(); return x
    def expr():
        f = unary()
        if peek() in ("->", "/", " v "):
            op = {"->": "i", "/": "s", " v ": "o"}[take()]; f = (op, f, expr() if op == "i" else unary())
        return f
    f = expr(); assert p[0] == len(tok), t; return f
def sub(f, m): return m.get(f, f) if isinstance(f, str) else (f[0],) + tuple(sub(x, m) for x in f[1:])
def val(f, v):
    if isinstance(f, str): return v[f]
    if f[0] == "n": return not val(f[1], v)
    a, b = val(f[1], v), val(f[2], v)
    return {"i": (not a) or b, "o": a or b, "s": not (a and b)}[f[0]]
def letters(f): return {f} if isinstance(f, str) else set().union(*map(letters, f[1:]))
def taut(f):
    L = sorted(letters(f)); return all(val(f, dict(zip(L, r))) for r in itertools.product((0, 1), repeat=len(L)))

I = lambda a, b: ("i", a, b); N = lambda a: ("n", a); J = lambda a, b: ("s", a, b)
KF = parse("A->(B->A)")
F = parse("(~C->(Q->~P))->((C->(Q->R))->((P->Q)->(P->R)))")
G = I(I(KF, I(F, "T")), I("U", "T"))
S_ = parse("(A->(B->C))->((A->B)->(A->C))"); N_ = parse("(~B->~A)->(A->B)")
def mp(M, m):
    assert M[0] == "i" and M[1] == m, "bad detachment"; return M[2]

def j1():
    R041 = parse("((A -> (B -> A)) -> (((~C -> (Q -> ~P)) -> ((C -> (Q -> R)) -> ((P -> Q) -> (P -> R)))) -> T)) -> (U -> T)")
    nic = J(J("A", J("B", "C")), J(J("D", J("D", "D")), J(J("E", "B"), J(J("A", "E"), J("A", "E")))))
    return G == R041 and taut(G) and taut(nic)

# thm(hyp...) : implication rules from K,S used only where the text says "by K and S"
def long_steps():
    g1 = sub(G, {"T": KF}); K1 = I(KF, I(F, KF)); assert K1 == sub(KF, {"A": KF, "B": F})
    g2 = sub(G, {"A": KF, "B": F, "T": KF}); assert g2 == I(I(K1, I(F, KF)), I("U", KF))
    a = sub(g1, {"U": F}); assert a == I(K1, I(F, KF))
    b = mp(g2, a); assert b == I("U", KF)
    K = mp(sub(b, {"U": b}), b); assert K == KF
    k = sub(K, {"A": F, "B": "W"}); assert k == I(F, I("W", F))
    k2 = mp(sub(K, {"A": k, "B": KF}), k)
    g3 = mp(sub(G, {"T": I("W", F)}), k2); assert g3 == I("U", I("W", F))
    x = mp(sub(g3, {"U": K}), K); Fth = mp(sub(x, {"W": K}), K); assert Fth == F
    f = sub(Fth, {"C": "P"}); first = sub(K, {"A": N("P"), "B": "Q"})
    S = mp(f, first); assert sub(S, {"P": "A", "Q": "B", "R": "C"}) == S_
    f6 = sub(Fth, {"C": "B", "R": "B", "P": "A", "Q": K})
    assert f6 == I(I(N("B"), I(K, N("A"))), I(I("B", I(K, "B")), I(I("A", K), I("A", "B"))))
    At = mp(sub(K, {"A": K, "B": "A"}), K); assert At == I("A", K)
    assert sub(K, {"A": "B", "B": K}) == I("B", I(K, "B"))
    return True

pi = lambda d: J(d, J(d, d)); n2 = lambda a: J(a, a); im = lambda a, b: J(a, n2(b))
NIC = J(J("A", J("B", "C")), J(pi("D"), J(J("E", "B"), J(J("A", "E"), J("A", "E")))))
def det(x, M):
    assert M[0] == "s" and M[1] == x and M[2][0] == "s", "not Nicod's rule"; return M[2][2]
def ax(a, b, c, d, e): return sub(NIC, dict(A=a, B=b, C=c, D=d, E=e))
def rule_i(p, W, d="D"):
    _, X, (_, Y, Z) = p; r = det(p, ax(X, Y, Z, d, W)); assert r == J(J(W, Y), n2(J(X, W))); return r
def rule_ii(p, d="D"):
    _, V, (_, P, W) = p; _, a, (_, b, c) = P
    r = det(p, rule_i(rule_i(ax(a, b, c, d, "E"), W), V)); assert r == J(J(W, pi(d)), V); return r
Sig = lambda a, b, e: J(J(e, b), n2(J(a, e)))
def three(a, b, c, d, e): return rule_ii(ax(a, b, c, "H", e), d)
def identity(D="D"):
    s1 = Sig("D", "D", "E"); P0 = J("A", J("B", "C"))
    x3 = three(P0, s1, pi("D1"), "D", "M"); four = rule_ii(x3, "D")
    small = three("D", "D", "D", "D1", "E")
    r = det(small, four); assert r == pi("D"); return sub(r, {"D": D})
def j3():
    for a, b, c, d, e in [("A", "B", "C", "D", "E")]:
        assert three(a, b, c, d, e) == J(J(Sig(a, b, e), pi(d)), J(a, J(b, c)))
    return identity() == pi("D")

sw = lambda a, b: rule_i(identity(a), b)                         # (b/a) -> (a/b)
def swap(p): return det(p, sw(p[2], p[1]))
def XY(p):
    _, X, (_, Y, Z) = p; m = swap(identity(Y)); r = det(m, rule_i(p, n2(Y))); assert r == im(X, Y); return r
def XZ(p):
    _, X, (_, Y, Z) = p; w = rule_i(sw(Y, Z), X); q = swap(det(p, w)); assert q == J(X, J(Z, Y))
    r = XY(q); assert r == im(X, Z); return r
def chain(p, q):
    _, X, (_, Y, _) = p; _, _, (_, Z, _) = q; assert p == im(X, Y) and q == im(Y, Z)
    r = det(swap(q), rule_i(p, n2(Z))); assert r == im(X, Z); return r
def suffix(p, Z):
    _, X, (_, Y, _) = p; r = chain(sw(n2(Z), Y), rule_i(p, n2(Z))); assert r == im(im(Y, Z), im(X, Z)); return r
def luk1():
    a7 = XZ(ax("A", "B", "B", "D", n2("C")))
    r = chain(a7, suffix(sw(n2("C"), "B"), im("A", "C")))
    assert r == im(im("A", "B"), im(im("B", "C"), im("A", "C"))); return r
nl = {}
def j5():
    n = n2; ab = J("A", "B"); w = swap(identity(ab))
    a = swap(XY(w)); b = swap(XZ(w)); assert a == im(n("A"), ab) and b == im(n("B"), ab)
    nnA = n(n("A")); u = swap(identity(nnA)); v = det(identity("A"), rule_i(u, "A")); c = swap(v); assert c == im("A", nnA)
    second = chain(c, sub(a, {"A": n("A"), "B": n("B")})); assert second == im("A", im(n("A"), "B"))
    third = swap(identity(n("A"))); assert third == im(im(n("A"), "A"), "A")
    return True
def j6():
    """(A/B) -> (A -> ~B), nowhere in the text of the answer, from rule (i), identity and the rules of step 6."""
    Y = "B"; X = "A"; u = swap(identity(n2(Y))); assert u == J(n2(n2(Y)), J(Y, Y))
    st = chain(rule_i(u, X), sw(X, n2(n2(Y)))); assert st == im(J(X, Y), im(X, n2(Y))); return True

def j7():
    """K,S,N,nl,nr hold but (A/B)->(A->~B) fails: A/B is read as true unless it has the form x/x or x/(y/y)."""
    def v(f, e):
        if isinstance(f, str): return e[f]
        _, a, b = f
        if a == b: return not v(a, e)
        if b[0] == "s" and b[1] == b[2]: return (not v(a, e)) or v(b[1], e)
        return True
    im_, n = im, n2
    forms = [im("A", im("B", "A")), im(im("A", im("B", "C")), im(im("A", "B"), im("A", "C"))), im(im(n("B"), n("A")), im("A", "B")),
             im(n("A"), J("A", "B")), im(n("B"), J("A", "B"))]
    atoms = ["A", "B", "C"]; pool = atoms + [n2(a) for a in atoms] + [J("A", "B"), im("A", "B")]
    for f in forms:                                  # every substitution instance from the pool
        for r in itertools.product(pool, repeat=3):
            g = sub(f, dict(zip(atoms, r)))
            for e in itertools.product((False, True), repeat=3):
                if not v(g, dict(zip(atoms, e))): return False
    return not v(im(J("A", "B"), im("A", n2("B"))), dict(A=True, B=True))

def j8():
    """Every line of the first reader's proofs.txt, decided afresh by the rules alone."""
    ps = open(os.path.join(ROOT, "proof/checks/proofs.txt"), encoding="utf8").read().split("== ")[1:]
    out = []
    for block in ps:
        head, *rows = block.strip().split("\n"); name = head.split(":")[0]
        axioms = {k: parse(v) for k, v in (x.split(": ", 1) for x in head.split("axioms ", 1)[1].split("; "))}
        given = {"long": [G], "Nicod": [NIC]}.get(name)
        if given: assert list(axioms.values()) == given, name
        assert all(taut(f) for f in axioms.values())
        L = {}; found = 0
        for r in rows:
            m = re.match(r"(\d+)\. (.*?)\s+\[(.*)\]$", r)
            if m:
                n, f, why = int(m[1]), parse(m[2]), m[3]
                if why.startswith("axiom "): assert f == axioms[why[6:]]
                elif "detached with" in why:
                    a, b = map(int, re.match(r"(\d+), detached with (\d+)", why).groups()); M, x = L[a], L[b]
                    if name == "Nicod": assert det(x, M) == f
                    elif name.startswith("Whitehead"): assert M == ("o", N(x), f)
                    else: assert mp(M, x) == f
                else:
                    a, rest = why.split(", put ", 1)
                    s = {k: parse(v) for k, v in (p.split(":=") for p in rest.split(", "))}
                    assert sub(L[int(a)], s) == f, (name, n)
                L[n] = f
            else:
                k, n = re.match(r"\s*([KSN]) is line (\d+)", r).groups(); f = L[int(n)]
                imp = {"Nicod": im, "Whitehead-Russell": lambda a, b: ("o", N(a), b)}.get(name, I)
                neg = n2 if name == "Nicod" else N
                A, B, C = "ABC"
                want = {"K": imp(A, imp(B, A)), "S": imp(imp(A, imp(B, C)), imp(imp(A, B), imp(A, C))), "N": imp(imp(neg(B), neg(A)), imp(A, B))}[k]
                assert f == want; found += 1
        assert found == 3; out.append(f"{name} {len(L)}")
    assert len(out) == 4; return "lines " + ", ".join(out)

# ---- own completeness for -> and ~ from K,S,N and for the stroke with nl, nr, st.
# A derivation is a pair (hypotheses used, formula); every detachment is checked. Deduction theorem by the case analysis of 4(a).
def completeness(mode, size):
    imp = I if mode == "imp" else im; neg = N if mode == "imp" else n2
    A, B, C = "ABC"
    axs = [imp(A, imp(B, A)), imp(imp(A, imp(B, C)), imp(imp(A, B), imp(A, C))), imp(imp(neg(B), neg(A)), imp(A, B))]
    K, S, Nn = axs
    def inst(f, **m): return ("th", sub(f, m))
    def fm(d): return d[1] if d[0] in ("h", "th") else d[3]
    def ap(M, *xs):
        for x in xs:
            f = fm(M); y = f[2] if mode == "imp" else f[2][2]; assert f == imp(fm(x), y); M = ("m", M, x, y)
        return M
    def uses(d, h, memo):
        if id(d) not in memo: memo[id(d)] = d == ("h", h) if d[0] == "h" else d[0] == "m" and (uses(d[1], h, memo) or uses(d[2], h, memo))
        return memo[id(d)]
    def lam(h, d):
        u, done = {}, {}
        def go(d):
            if id(d) in done: return done[id(d)]
            if d == ("h", h): r = ap(inst(S, A=h, B=imp(h, h), C=h), inst(K, A=h, B=imp(h, h)), inst(K, A=h, B=h))
            elif not uses(d, h, u): r = ap(inst(K, A=fm(d), B=h), d)
            else: r = ap(inst(S, A=h, B=fm(d[2]), C=d[3]), go(d[1]), go(d[2]))
            done[id(d)] = r; return r
        return go(d)
    H = lambda f: ("h", f)
    t = imp("A", "A")
    X, Y = "X", "Y"; lem = {}
    def closed(d, goal):               # a lemma, proved once on letters: no premise may be left
        seen, st = set(), [d]
        while st:
            x = st.pop()
            if id(x) in seen: continue
            seen.add(id(x)); assert x[0] != "h", "premise left"
            if x[0] == "m": st += [x[1], x[2]]
            else: assert taut(x[1])
        assert fm(d) == goal, "lemma"; return goal
    def use(name, **m): return inst(lem[name], **m)
    # ~X -> (X -> Y)
    b = ap(inst(Nn, A=X, B=Y), ap(inst(K, A=neg(X), B=neg(Y)), H(neg(X))))
    lem["exf"] = closed(lam(neg(X), b), imp(neg(X), imp(X, Y)))
    def exf(na, a, y): x = fm(a); return ap(use("exf", X=x, Y=y), na, a)
    nn = neg(neg(X)); b = lam(neg(X), exf(H(nn), H(neg(X)), neg(t)))
    lem["dne"] = closed(lam(nn, ap(inst(Nn, B=X, A=t), b, lam("A", H("A")))), imp(nn, X))
    def dne(a): return ap(use("dne", X=fm(a)[1][1]), a)
    lem["dni"] = closed(ap(inst(Nn, A=X, B=nn), use("dne", X=neg(X))), imp(X, nn))
    def dni(a): return ap(use("dni", X=fm(a)), a)
    f = imp(X, Y); b = lam(nn, dni(ap(H(f), dne(H(nn)))))
    lem["cp"] = closed(lam(f, ap(inst(Nn, A=neg(Y), B=neg(X)), b)), imp(f, imp(neg(Y), neg(X))))
    def contra(xy):
        g = fm(xy); return ap(use("cp", X=g[1], Y=g[2] if mode == "imp" else g[2][2]), xy)
    fa, fb, h = imp(X, Y), imp(neg(X), Y), neg(Y)
    nx = ap(contra(H(fa)), H(h)); nnx = ap(contra(H(fb)), H(h)); c = lam(h, exf(nnx, nx, neg(t)))
    lem["cases"] = closed(lam(fa, lam(fb, ap(inst(Nn, B=Y, A=t), c, lam("A", H("A"))))), imp(fa, imp(fb, Y)))
    def cases(a, b, x, goal): return ap(use("cases", X=x, Y=goal), a, b)
    def step(g, dx, dy, x, y, v):      # value and derivation of g or its negation
        if mode == "imp":
            a, b = g[1], g[2]
            if not x: return lam(a, exf(dx, H(a), b))
            if y: return ap(inst(K, A=b, B=a), dy)
            r = ap(H(g), dx); return ap(contra(lam(g, r)), dy)
        a, b = g[1], g[2]
        if not x: return ap(("th", imp(neg(a), g)), dx)       # nl, proved in J05
        if not y: return ap(("th", imp(neg(b), g)), dy)       # nr, proved in J05
        r = ap(("th", imp(g, imp(a, neg(b)))), H(g), dx)      # st, proved in J06
        return ap(contra(lam(g, r)), dni(dy))
    def solve(f):
        L = sorted(letters(f))
        def row(v):
            memo = {}
            def go(g):
                if g in memo: return memo[g]
                if isinstance(g, str): r = H(g if v[g] else neg(g))
                elif g[0] == "n":
                    r = go(g[1])
                    if val(g[1], v): r = dni(r)
                else: r = step(g, go(g[1]), go(g[2]), val(g[1], v), val(g[2], v), v)
                memo[g] = r; return r
            return go(f)
        def elim(i, v):
            if i == len(L): return row(v)
            p = L[i]; a = lam(p, elim(i + 1, {**v, p: True})); b = lam(neg(p), elim(i + 1, {**v, p: False}))
            return cases(a, b, p, f)
        d = elim(0, {}); assert fm(d) == f
        seen, st = set(), [d]                  # no premise is left; every theorem leaf is an instance of an identical formula
        while st:
            x = st.pop()
            if id(x) in seen: continue
            seen.add(id(x)); assert x[0] != "h", "premise left"
            if x[0] == "m": st += [x[1], x[2]]
            else: assert taut(x[1])
        return True
    ops = ["i"] if mode == "imp" else ["s"]; by = {0: ["A", "B"]}
    for k in range(1, size + 1):
        by[k] = ([("n", x) for x in by[k-1]] if mode == "imp" else []) + [(o, x, y) for o in ops for i in range(k) for x in by[i] for y in by[k-1-i]]
    ts = [f for k in by for f in by[k] if taut(f)]
    for f in ts: solve(f)
    return f"{len(ts)} formulas"

report(1, j1, "R041 is the formula of step 1; it and Nicod's are identical")
report(2, long_steps, "steps 1.1-1.6 redone line by line: K, F, S and the three members used for N")
report(3, j3, "steps 2.1-2.5 by Nicod's rule alone: 3, 4, 5, D->D")
report(4, lambda: bool(luk1()), "steps 2.6-2.7: swap, X->Y, X->Z, chain, suffix, then Lukasiewicz's first")
report(5, j5, "step 2.8: ~A->(A/B), ~B->(A/B), A->~~A, his second and third")
report(6, j6, "(A/B)->(A->~B), needed by 4(b) for the stroke, follows from rule (i), identity, chain and swap")
report(7, j7, "K,S,N with the two formulas of 2.8 do not give (A/B)->(A->~B): a reading of A/B (instances sampled)")
report(8, j8, "first reader's proofs.txt: every line re-decided by own code, K,S,N are the right formulas")
report(9, lambda: completeness("imp", 4), "own Kalmar proof from K,S,N for identical formulas in A,B, at most 4 connectives")
report(10, lambda: completeness("s", 4), "own Kalmar proof for the stroke (K,S,N, nl, nr, st) in A,B, at most 4 strokes")
