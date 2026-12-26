"""Referee's checks.  Own kernel, own formula reader, own completeness procedure; nothing imported from proof/."""
import os, re, itertools, sys
sys.setrecursionlimit(20000)
HERE = os.path.dirname(os.path.abspath(__file__))
n_ = 0
def J(ok, msg):
    global n_; n_ += 1; print(f"J{n_:02d} {'PASS' if ok else 'FAIL'} {msg}")

# formulas: letter | ('~',x) | ('>',x,y) | ('v',x,y) | ('/',x,y)
def rd(t):
    tk = re.findall(r"->|[()~/]|v|[A-Zt][0-9]?", t); pos = [0]
    def get():
        x = tk[pos[0]]; pos[0] += 1; return x
    def one():
        x = get()
        if x == "~": return ("~", one())
        if x == "(":
            a = expr(); assert get() == ")"; return a
        return x
    def expr():
        a = one()
        if pos[0] < len(tk) and tk[pos[0]] in ("->", "v", "/"):
            o = get(); return ({"->": ">", "v": "v", "/": "/"}[o], a, expr())
        return a
    r = expr(); assert pos[0] == len(tk), t; return r
def sub(f, m): return m.get(f, f) if isinstance(f, str) else (f[0],) + tuple(sub(x, m) for x in f[1:])
def val(f, v):
    if isinstance(f, str): return v[f]
    if f[0] == "~": return not val(f[1], v)
    a, b = val(f[1], v), val(f[2], v)
    return (not a) or b if f[0] == ">" else (a or b if f[0] == "v" else not (a and b))
def lets(f): return {f} if isinstance(f, str) else set().union(*map(lets, f[1:]))
def taut(f):
    l = sorted(lets(f)); return all(val(f, dict(zip(l, r))) for r in itertools.product((0, 1), repeat=len(l)))

class Sys:
    def __init__(s, mode, ax): s.mode, s.ax, s.th = mode, ax, set(ax.values())
    def neg(s, a): return ("/", a, a) if s.mode == "/" else ("~", a)
    def imp(s, a, b):
        if s.mode == ">": return (">", a, b)
        if s.mode == "v": return ("v", ("~", a), b)
        return ("/", a, ("/", b, b))
    def sub(s, f, **m):
        assert f in s.th, "not a theorem"; g = sub(f, m); s.th.add(g); return g
    def mp(s, maj, mino):
        assert maj in s.th and mino in s.th
        if s.mode == ">": assert maj[0] == ">" and maj[1] == mino; c = maj[2]
        elif s.mode == "v": assert maj[0] == "v" and maj[1] == ("~", mino); c = maj[2]
        else: assert maj[0] == "/" and maj[1] == mino and maj[2][0] == "/"; c = maj[2][2]
        s.th.add(c); return c

# ---- the page's formulas, typed here from the photographs of rows r12-r22
K_ = "(A->(B->A))"
F_ = "((~C->(Q->~P))->((C->(Q->R))->((P->Q)->(P->R))))"
G = rd(f"(({K_}->({F_}->T))->(U->T))")
NIC = rd("((A/(B/C))/((D/(D/D))/((E/B)/((A/E)/(A/E)))))")
LUK = {"L1": rd("((A->B)->((B->C)->(A->C)))"), "L2": rd("((~A->A)->A)"), "L3": rd("(A->(~A->B))")}
WR = {"T": rd("(~(A v A) v A)"), "Add": rd("(~A v (B v A))"), "Pe": rd("(~(A v B) v (B v A))"), "Su": rd("(~(~A v B) v (~(C v A) v (C v B)))")}
AXS = {"long": (">", {"G": G}), "Lukasiewicz": (">", LUK), "Nicod": ("/", {"Nic": NIC}), "Whitehead-Russell": ("v", WR)}
J(all(taut(f) for _, a in AXS.values() for f in a.values()), "the nine formulas of the four systems, typed from the photographs, are identical")

# ---- proofs.txt, which no check of the first reader reads
systems, got = {}, {}
txt = open(os.path.join(HERE, "..", "proof", "checks", "proofs.txt"), encoding="utf8").read()
for block in txt.split("== ")[1:]:
    head, *lines = block.strip().split("\n")
    name = head.split(":")[0]; mode, ax = AXS[name]; s = Sys(mode, ax); L = {}; res = {}; bad = []
    for ln in lines:
        m = re.match(r"\s+(\w) is line (\d+)", ln)
        if m: res[m[1]] = L[int(m[2])]; continue
        m = re.match(r"(\d+)\. (.*?)\s+\[(.*)\]$", ln); i, f, w = int(m[1]), rd(m[2]), m[3]
        try:
            if w.startswith("axiom "): assert ax[w[6:]] == f
            elif "detached with" in w:
                a, b = map(int, re.findall(r"\d+", w)); assert s.mp(L[a], L[b]) == f
            else:
                a, rest = w.split(", put ", 1)
                mm = {k: rd(v) for k, v in (p.split(":=") for p in rest.split(", "))}
                assert s.sub(L[int(a)], **mm) == f
        except (AssertionError, KeyError) as e: bad.append(i)
        L[i] = f
    systems[name] = s
    want = {"K": s.imp("A", s.imp("B", "A")), "S": s.imp(s.imp("A", s.imp("B", "C")), s.imp(s.imp("A", "B"), s.imp("A", "C"))), "N": s.imp(s.imp(s.neg("B"), s.neg("A")), s.imp("A", "B"))}
    J(not bad and res == want, f"proofs.txt, {name}: {len(L)} lines each follow from the page's formulas by the rules; K, S, N are reached (bad lines {bad[:3]})")
J(len(systems) == 4, "proofs.txt holds all four systems")

# ---- own completeness procedure (deduction theorem + Kalmar), on top of K, S, N of each system
class Prover:
    def __init__(p, s):
        p.s = s; I = s.imp
        p.K = I("A", I("B", "A")); p.S = I(I("A", I("B", "C")), I(I("A", "B"), I("A", "C"))); p.N = I(I(s.neg("B"), s.neg("A")), I("A", "B"))
        assert {p.K, p.S, p.N} <= s.th
        p.lem = {}; p.tab = {}
    def k(p, a, b): return ("t", p.s.sub(p.K, A=a, B=b))
    def st(p, a, b, c): return ("t", p.s.sub(p.S, A=a, B=b, C=c))
    def nn(p, a, b): return ("t", p.s.sub(p.N, A=a, B=b))
    def ap(p, m, *xs):
        for x in xs:
            f = m[1]; a = x[1]
            if p.s.mode == "/": assert f[2][1] == f[2][2], "not plain detachment"
            b = f[2] if p.s.mode != "/" else f[2][2]
            assert f == p.s.imp(a, b)
            m = ("t", p.s.mp(f, a)) if m[0] == x[0] == "t" else ("m", b, m, x)
        return m
    def lam(p, h, d):
        memo = {}; I = p.s.imp
        def uses(x):
            if x[0] == "t": return False
            if x[0] == "h": return x[1] == h
            return uses(x[2]) or uses(x[3])
        def go(x):
            if id(x) in memo: return memo[id(x)]
            if x == ("h", h): r = p.ap(p.st(h, I(h, h), h), p.k(h, I(h, h)), p.k(h, h))
            elif not uses(x): r = p.ap(p.k(x[1], h), x)
            else: r = p.ap(p.st(h, x[3][1], x[1]), go(x[2]), go(x[3]))
            memo[id(x)] = r; return r
        return go(d)
    def close(p, hyps, body):
        for h in reversed(hyps): body = p.lam(h, body)
        assert body[0] == "t"; return body[1]
    def basics(p):
        n, I, H = p.s.neg, p.s.imp, lambda f: ("h", f); A, B, C = "ABC"
        def T(name, **m): return ("t", p.s.sub(p.lem[name], **m))
        p.lem["efq"] = p.close([n(A), A], p.ap(p.nn(A, B), p.ap(p.k(n(A), n(B)), H(n(A))), H(A)))
        h = n(n(A))
        p.lem["dne"] = p.close([h], p.ap(p.ap(p.nn(h, A), p.ap(T("efq", A=n(A), B=n(h)), H(h))), H(h)))
        p.lem["dni"] = p.close([], p.ap(p.nn(A, h), T("dne", A=n(A))))
        # contraposition
        x = p.ap(T("dni", A=B), p.ap(H(I(A, B)), p.ap(T("dne"), H(h))))
        p.lem["cp"] = p.close([I(A, B)], p.ap(p.nn(n(B), n(A)), p.lam(h, x)))
        # cases:  (A->C)->((~A->C)->C)
        top = I(A, A); f, g = I(A, C), I(n(A), C)
        na = p.ap(T("cp", A=A, B=C), H(f), H(n(C))); c = p.ap(H(g), na)
        x = p.lam(n(C), p.ap(T("efq", A=C, B=n(top)), H(n(C)), c))
        tt = p.close([A], H(A))
        p.lem["cases"] = p.close([f, g], p.ap(p.nn(top, C), x, ("t", tt)))
    def T(p, name, **m): return ("t", p.s.sub(p.lem[name], **m))
    def tables(p):
        n, I, H, mode = p.s.neg, p.s.imp, lambda f: ("h", f), p.s.mode; A, B = "AB"; o = mode
        F = (o, A, B); a, na, b, nb = H(A), H(n(A)), H(B), H(n(B))
        def put(x, y, body):
            goal = F if val(F, {A: x, B: y}) else n(F)
            f = p.close([A if x else n(A), B if y else n(B)], body); assert f == I(A if x else n(A), I(B if y else n(B), goal)); p.tab[x, y] = f
        def negimp(X, Y, x, ny):          # from X and ~Y:  ~(X->Y)
            h = I(X, Y); d = p.close([X, h], p.ap(H(h), H(X)))     # X->((X->Y)->Y)
            return p.ap(p.T("cp", A=h, B=Y), p.ap(("t", d), x), ny)
        if mode == ">":
            put(0, 0, p.ap(p.T("efq"), na)); put(0, 1, p.ap(p.T("efq"), na)); put(1, 1, p.ap(p.k(B, A), b))
            d = p.s.sub(p.close([A, I(A, B)], p.ap(H(I(A, B)), a)))
            put(1, 0, p.ap(p.T("cp", A=I(A, B), B=B), p.ap(("t", d), a), nb))
        if mode == "v":
            s = p.s
            # (X v Y) <-> (~X -> Y) = (~~X v Y), from Su, Pe and double negation
            def chain(X, Y, Z): return p.close([X], p.ap(("t", I(Y, Z)), p.ap(("t", I(X, Y)), H(X))))
            def bridge(X, X2):            # from the theorem X->X2 :  (X v B) -> (X2 v B)
                m = s.mp(s.sub(s.ax["Su"], A=X, B=X2, C=B), I(X, X2))   # (B v X)->(B v X2)
                s1 = s.sub(s.ax["Pe"], A=X, B=B); s3 = s.sub(s.ax["Pe"], A=B, B=X2)
                t = chain((o, X, B), (o, B, X), (o, B, X2)); return chain((o, X, B), (o, B, X2), (o, X2, B))
            fwd = bridge(A, n(n(A))); back = bridge(n(n(A)), A)         # (A v B) <-> (~A -> B)
            put(1, 0, p.ap(("t", back), p.lam(n(A), p.ap(p.T("efq", A=A, B=B), na, a))))
            put(1, 1, p.ap(("t", back), p.ap(p.k(B, n(A)), b)))
            put(0, 1, p.ap(("t", back), p.ap(p.k(B, n(A)), b)))
            h = F
            k = p.lam(h, p.ap(p.ap(("t", fwd), H(h)), na))          # (A v B) -> B   under ~A
            put(0, 0, p.ap(p.T("cp", A=F, B=B), k, nb))
        if mode == "/":
            s = p.s
            J_ = lambda x, y: ("/", x, y)
            def nic(a_, b_, c_, d_, e_): return s.sub(s.ax["Nic"], A=a_, B=b_, C=c_, D=d_, E=e_)
            def one(f, W):                # rule (i) of the text
                X, (_, Y, Z) = f[1], f[2]; return s.mp(nic(X, Y, Z, "D", W), f)
            idt = lambda x: s.sub(p.idt, D=x)
            def swap(f):                  # X/Y  gives  Y/X
                X, Y = f[1], f[2]; return s.mp(one(idt(Y), X), f)
            def low(X, Y):                # theorem  ~(X/Y) -> first member, by one exchange of the identity
                Nn = n(J_(X, Y)); return swap(idt(J_(X, Y)))           # ~(X/Y) / (X/Y)
            # ~X -> (X/Y):  from ~(X/Y)->X by one exchange
            def first(f):                 # U/(Y/Z) gives U->Y
                U, (_, Y, Z) = f[1], f[2]
                return s.mp(one(f, n(Y)), swap(idt(Y)))
            def second(f):                # U/(Y/Z) gives U->Z
                U, (_, Y, Z) = f[1], f[2]
                sw = one(idt(Y), Z)                                      # (Z/Y)->(Y/Z)
                w = s.mp(one(sw, U), f)                                  # (Z/Y)/U
                return first(swap(w))
            x = swap(idt(J_(A, B)))
            nl = swap(first(x)); nr = swap(second(x))
            assert nl == I(n(A), F) and nr == I(n(B), F)
            put(0, 0, p.ap(("t", nl), na)); put(0, 1, p.ap(("t", nl), na)); put(1, 0, p.ap(("t", nr), nb))
            # (X/Y) -> (X -> ~Y)
            dne = p.s.sub(p.lem["dne"], A=B)                            # ~~B -> B
            w = one(dne, A)                                             # (A/B) -> (~~B/A)
            sw = one(idt(A), n(n(B)))                                   # (~~B/A) -> (A/~~B)
            st_ = p.close([F], p.ap(("t", sw), p.ap(("t", w), H(F))))
            k = p.lam(F, p.ap(p.ap(("t", st_), H(F)), a))               # (A/B) -> ~B   under A
            put(1, 1, p.ap(p.T("cp", A=F, B=n(B)), k, p.ap(p.T("dni", A=B), b)))
    def prove(p, f):
        l = sorted(lets(f)); n = p.s.neg
        def row(v):
            memo = {}
            def go(g):
                if g in memo: return memo[g]
                if isinstance(g, str): r = ("h", g if v[g] else n(g))
                elif g[0] == "~":
                    r = go(g[1])
                    if val(g[1], v): r = p.ap(p.T("dni", A=g[1]), r)
                else:
                    r = p.ap(("t", p.s.sub(p.tab[int(bool(val(g[1], v))), int(bool(val(g[2], v)))], A=g[1], B=g[2])), go(g[1]), go(g[2]))
                memo[g] = r; return r
            return go(f)
        def elim(i, v):
            if i == len(l): return row(v)
            q = l[i]
            return p.ap(p.T("cases", A=q, C=f), p.lam(q, elim(i + 1, {**v, q: 1})), p.lam(n(q), elim(i + 1, {**v, q: 0})))
        r = elim(0, {}); assert r[0] == "t" and r[1] == f and f in p.s.th

# Nicod: the text's steps 1-5, followed as written
s = systems.get("Nicod")
j = lambda x, y: ("/", x, y)
pi = lambda d: j(d, j(d, d))
Sg = lambda a, b, e: j(j(e, b), j(j(a, e), j(a, e)))
P0 = j("A", j("B", "C")); S1 = Sg("D", "D", "E")
written = j(j(j(S1, pi("F")), pi("D")), j(Sg("A", "B", "E"), pi("D")))
S4 = Sg(P0, S1, "E")
right = j(j(j(S1, pi("F")), pi("D")), j(S4, pi("D")))
J(not taut(written), "step 2.4 as printed, ((S1/pi(D1))/pi(D))/(S/pi(D)) with S = (E/B)/((A/E)/(A/E)), is NOT identical, so not derivable")
try:
    def nic(a, b, c, d, e): return s.sub(s.ax["Nic"], A=a, B=b, C=c, D=d, E=e)
    def one(f, W): return s.mp(nic(f[1], f[2][1], f[2][2], "D", W), f)
    def two(f, dd):                      # V/(P/W), P = a/(b/c), gives (W/pi(dd))/V
        V, (_, P, W) = f[1], f[2]
        i1 = one(nic(P[1], P[2][1], P[2][2], dd, "E"), W)
        return s.mp(one(i1, V), f)
    def three(a, b, c, dd, e): return two(nic(a, b, c, "G", e), dd)          # (Sg(a,b,e)/pi(dd))/(a/(b/c))
    t4 = two(three(P0, S1, pi("F"), "D", "E"), "D")
    t5min = three("D", "D", "D", "F", "E")
    idt = s.mp(t4, t5min)
    J(t4 == right and taut(right), "step 2.4 mended: with S replaced by S[A:=A/(B/C), B:=S1] the formula is derived from Nicod's formula")
    J(t5min == j(j(S1, pi("F")), pi("D")) and idt == pi("D"), "step 2.5 goes through with the mended step 4: pi(D) = D/(D/D) is derived")
    nicod_id = idt
except (AssertionError, KeyError) as e:
    J(False, f"Nicod steps 2.1-2.5 ({type(e).__name__})"); nicod_id = None

# step 2.6-2.8, own derivations, and completeness in each system
def forms(op, un, L, size):
    by = {0: list(L)}
    for k in range(1, size + 1):
        by[k] = ([("~", x) for x in by[k-1]] if un else []) + [(op, x, y) for i in range(k) for x in by[i] for y in by[k-1-i]]
    return [f for k in by for f in by[k]]
for name, s in systems.items():
    try:
        p = Prover(s); p.idt = nicod_id; p.basics(); p.tables()
        un = 0 if s.mode == "/" else 1; cnt = []
        for L, size in (("ABC", 3), ("AB", 4 if s.mode != "/" else 5)):
            ts = [f for f in forms(s.mode, un, L, size) if taut(f)]
            for f in ts: p.prove(f)
            cnt.append(f"{len(ts)} ({len(L)} letters, <= {size})")
        J(True, f"{name}: own procedure derives every identical formula tried: " + ", ".join(cnt))
    except (AssertionError, KeyError, TypeError) as e:
        J(False, f"{name}: completeness run ({type(e).__name__}: {str(e)[:80]})")

# step 1.6 and step 4(a)
def is_K(f): return not isinstance(f, str) and f[0] == ">" and not isinstance(f[2], str) and f[2][0] == ">" and f[2][2] == f[1]
t_k = rd(K_); t_aa = rd("(A->A)")
J(not is_K((">", "A", t_k)) and is_K((">", "A", t_aa)), "step 1.6: 'A->t is a case of K' fails for t = the theorem K, holds for the choice t = A->A")
J(not taut((">", "A", "B")) and sub("A", {"A": "B"}) == "B", "step 4(a): B follows from the hypothesis A by substitution, yet A->B is not identical: (a) needs 'no substitution into hypotheses'")
