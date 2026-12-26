"""The referee's own checks; nothing of the first reader's code is used.  Formulas have NAMED bound variables, so the
renaming of bound variables (case 8) is a real rule here.
('P',name,args) ('-',f) ('>'|'&'|'v'|'~',f,g) ('all'|'ex',v,f); v is a small letter (thing) or (capital, arity)."""
import itertools, random, collections
n = bad = 0
def J(ok, s):
    global n, bad
    n += 1; bad += not ok; print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {s}")
class No(Exception): pass
def need(c, w="refused"):
    if not c: raise No(w)
BIN = (">", "&", "v", "~"); Q = ("all", "ex")
P = lambda x, *a: ("P", x, a)
imp = lambda f, g: (">", f, g)
con = lambda f, g: ("&", f, g)
neg = lambda f: ("-", f)
isthing = lambda v: isinstance(v, str)
key = lambda f: (f[1], len(f[2]))
def signs(f):
    """all variables that occur, free or bound, and those free"""
    if f[0] == "P": s = set(f[2]) | {key(f)}; return s, s
    if f[0] in Q: o, r = signs(f[2]); return o | {f[1]}, r - {f[1]}
    o, r = set(), set()
    for g in f[1:]: a, b = signs(g); o |= a; r |= b
    return o, r
occ = lambda f: signs(f)[0]
BOUND = lambda v: (v if isthing(v) else v[0]) in tuple("xyzuXYZU")
free = lambda f: {v for v in signs(f)[1] if v not in ("0", ("Sq", 2))}
def wf(f):
    """page 063: (x)F(x) only where x is not already bound in F"""
    if f[0] == "P": return True
    if f[0] in Q: return wf(f[2]) and f[1] not in bnd(f[2])
    return all(map(wf, f[1:]))
def bnd(f):
    if f[0] == "P": return set()
    if f[0] in Q: return bnd(f[2]) | {f[1]}
    return set().union(*map(bnd, f[1:]))
def ren(f, v, w):
    """v by w at the free places of v (a plain letter by a plain letter)"""
    if f[0] == "P":
        return ("P", f[1], tuple(w if a == v else a for a in f[2])) if isthing(v) else (("P", w[0], f[2]) if key(f) == v else f)
    if f[0] in Q: return f if f[1] == v else (f[0], f[1], ren(f[2], v, w))
    return (f[0],) + tuple(ren(g, v, w) for g in f[1:])
def put(f, v, ps, body):
    """the formula `body` with parameters ps for the free formula variable v"""
    if f[0] == "P":
        if key(f) != v: return f
        g = body
        for p, a in zip(ps, f[2]): g = ren(g, p, a)
        return g
    if f[0] in Q: return (f[0], f[1], put(f[2], v, ps, body))
    return (f[0],) + tuple(put(g, v, ps, body) for g in f[1:])
def atoms(f, S):
    if f[0] in ("P",) + Q: S.add(f)
    else:
        for g in f[1:]: atoms(g, S)
def val(f, v):
    k = f[0]
    if k in ("P",) + Q: return v[f]
    if k == "-": return not val(f[1], v)
    a, b = val(f[1], v), val(f[2], v)
    return {">": not a or b, "&": a and b, "v": a or b, "~": a == b}[k]
def taut(f):
    S = set(); atoms(f, S); S = list(S); need(len(S) <= 11, "too many")
    return all(val(f, dict(zip(S, t))) for t in itertools.product((0, 1), repeat=len(S)))
def nq(f): return 0 if f[0] == "P" else (1 + nq(f[2]) if f[0] in Q else sum(map(nq, f[1:])))
def rename(f, i, w):
    """the i-th quantifier of f (from the left) gets the bound variable w"""
    if f[0] in Q:
        if i == 0: need(w not in occ(f[2]), "clash"); return (f[0], w, ren(f[2], f[1], w))
        return (f[0], f[1], rename(f[2], i-1, w))
    out = [f[0]]
    for g in f[1:]:
        m = nq(g); out.append(rename(g, i, w) if 0 <= i < m else g); i -= m
    return tuple(out)
AX = {"all": imp(("all", "x", P("A", "x")), P("A", "a")), "ex": imp(P("A", "a"), ("ex", "x", P("A", "x")))}

def step(r, a, D):
    if r == "prem": g = a[0]
    elif r == "taut": need(taut(a[0])); g = a[0]
    elif r == "ax": g = AX[a[0]]
    elif r == "mp": need(D[a[1]][0] == ">" and D[a[1]][1] == D[a[0]]); g = D[a[1]][2]
    elif r == "subt": i, v, w = a; need(not BOUND(v) and not BOUND(w) and v != "0"); g = ren(D[i], v, w)
    elif r == "subf": i, v, ps, b = a; need(not BOUND(v) and v[0] != "Sq" and not any(BOUND(z) and z not in ps for z in free(b))); g = put(D[i], v, ps, b)
    elif r == "ren": g = rename(D[a[0]], a[1], a[2])
    else:
        i, v = a[:2]; w = a[2] if r in Q else None; f = D[i]; need(f[0] == ">"); _, l, m = f
        if r in Q:
            need(not BOUND(v) and v not in ("0", ("Sq", 2)) and BOUND(w) and isthing(v) == isthing(w) and (isthing(v) or v[1] == w[1]))
            side, body = (l, m) if r == "all" else (m, l)
            need(v not in free(side), "proviso"); need(w not in occ(body), "clash"); h = (r, w, ren(body, v, w))
            g = imp(l, h) if r == "all" else imp(h, m)
        else:                                    # page 114, conversely; only for formula variables
            q = m if r == "allinv" else l; need(q[0] == r[:-3] and not isthing(q[1]) and v[1] == q[1][1] and not BOUND(v))
            h = ren(q[2], q[1], v); g = imp(l, h) if r == "allinv" else imp(h, m)
    need(wf(g), "not a formula"); return g
class Der:
    def __init__(s): s.S, s.D = [], []
    def add(s, r, *a): g = step(r, a, s.D); s.S.append((r, a)); s.D.append(g); return len(s.D) - 1
    def by(s, g, *ix):
        h = g
        for i in reversed(ix): h = imp(s.D[i], h)
        k = s.add("taut", h)
        for i in ix: k = s.add("mp", i, k)
        return k
def lift(E, pr):
    """cases 1-8 of the lemma, written from answer.md; the premise is NOT asked to be closed"""
    L = Der(); m = []
    for (r, a), g in zip(E.S, E.D):
        t = imp(pr, g)
        if r == "prem": need(g == pr); j = L.add("taut", t)
        elif r in ("taut", "ax"): j = L.by(t, L.add(r, *a))
        elif r == "mp": j = L.by(t, m[a[0]], m[a[1]])
        elif r in ("subt", "subf"): j = L.add(r, m[a[0]], *a[1:])
        elif r == "ren": j = L.add(r, m[a[0]], a[1] + nq(pr), a[2])
        else:
            _, l, h = E.D[a[0]]
            j = L.by(imp(con(pr, l), h) if r in ("all", "allinv") else imp(l, imp(pr, h)), m[a[0]])
            j = L.by(t, L.add(r, j, *a[1:]))
        need(L.D[j] == t, "changed premise: " + r); m.append(j)
    return L
# truth in finite domains, named variables
def rel(N, k):
    T = list(itertools.product(range(N), repeat=k))
    return [frozenset(t for t, b in zip(T, bs) if b) for bs in itertools.product((0, 1), repeat=len(T))]
def ev(f, N, I):
    k = f[0]
    if k == "P": return tuple(I[a] for a in f[2]) in I[key(f)]
    if k == "-": return not ev(f[1], N, I)
    if k in Q:
        d = range(N) if isthing(f[1]) else rel(N, f[1][1])
        return (all if k == "all" else any)(ev(f[2], N, {**I, f[1]: e}) for e in d)
    a = ev(f[1], N, I)
    if k == ">": return not a or ev(f[2], N, I)
    b = ev(f[2], N, I); return {"&": a and b, "v": a or b, "~": a == b}[k]
def refuted(f, M=2):
    S = sorted(signs(f)[1], key=str)
    return any(not ev(f, N, dict(zip(S, t))) for N in range(1, M+1)
               for t in itertools.product(*[range(N) if isthing(v) else rel(N, v[1]) for v in S]))

A, B, C, X, Y = P("A"), P("B"), P("C"), P("X"), P("Y"); X0, Y0, A0, B0 = ("X", 0), ("Y", 0), ("A", 0), ("B", 0)
# ---- 1. the statement itself, complete for formulas whose only free variables are A, B without argument
def conseq(t):
    """truth functions of A,B (4-bit) derivable from t: closed under substitution, conjunction and weakening"""
    S = {15, t}
    while True:
        new = {sum(((f >> ((g >> r & 1) + 2*(h >> r & 1))) & 1) << r for r in range(4)) for f in S for g in range(16) for h in range(16)}
        new |= {f & g for f in S for g in S}; new |= {w for f in S for w in range(16) if f & ~w == 0}
        if new <= S: return S
        S |= new
CN = [conseq(t) for t in range(16)]
J(all(((g in CN[f]) and (f in CN[g])) == ((f == 15) == (g == 15)) for f in range(16) for g in range(16)),
  "statement, all 256 pairs of truth functions of A, B: each in the other's closure under substitution and inference exactly when (X)(Y)F ~ (X)(Y)G is true")
# ---- 2. the propositional steps of the lemma, own truth table
p, u, v, g = P("p"), P("u"), P("v"), P("g")
J(all(map(taut, [imp(g, imp(p, g)), imp(p, p), imp(imp(p, u), imp(imp(p, imp(u, g)), imp(p, g))),
    ("~", imp(p, imp(u, v)), imp(con(p, u), v)), ("~", imp(p, imp(v, u)), imp(v, imp(p, u)))])), "cases 1, 2, 3 and the exchanges and importations of 5-7 are identical formulas")
# ---- 3. random derivations with named bound variables, renaming included
CL = [("all", ("X", 1), ("all", "x", P("X", "x"))), ("all", ("X", 1), ("ex", "x", ("v", P("X", "x"), P("X", "0")))),
      ("all", X0, ("all", Y0, imp(X, Y))), ("ex", "x", ("all", "y", neg(P("Sq", "x", "y")))), ("all", "x", ("ex", ("Y", 1), con(P("Y", "x"), neg(P("Y", "0")))))]
BASE = [P("A", "a"), P("B", "b"), A, C, imp(P("A", "b"), C), ("all", "y", P("A", "y")), ("ex", ("Z", 1), con(P("Z", "a"), P("Z", "b"))), ("all", X0, imp(X, B)), con(A, B)]
FV = ["a", "b", ("A", 1), ("B", 1), A0, B0, ("C", 0)]
RULES = ("taut", "ax", "mp", "subt", "subf", "all", "ex", "allinv", "exinv", "ren")
def rnd(seed):
    R = random.Random(seed); pr = R.choice(CL); E = Der(); E.add("prem", pr)
    for _ in range(250):
        if len(E.D) >= 22: break
        r = R.choice(RULES + ("weak", "allinv", "exinv", "mp")); i = R.randrange(len(E.D)); f = E.D[i]
        try:
            if r == "taut": a, b = R.choice(BASE), R.choice(BASE); E.add(r, R.choice([imp(a, a), imp(con(a, b), b), imp(a, ("v", b, a))]))
            elif r == "weak": E.by(imp(R.choice(BASE), f), i)
            elif r == "ax": E.add(r, R.choice(["all", "ex"]))
            elif r == "mp":
                c = [(j, k) for j, s in enumerate(E.D) for k, t in enumerate(E.D) if t[0] == ">" and t[1] == s]
                if c: E.add(r, *R.choice(c))
            elif r == "subt": E.add(r, i, R.choice("ab"), R.choice("abc0"))
            elif r == "subf":
                w = R.choice(FV[2:]); b = R.choice(BASE); ps = ()
                if w not in free(f): continue
                if w[1]: ps = ("u",); b = ren(b, "a", "u")
                E.add(r, i, w, ps, b)
            elif r == "ren":
                if nq(f): E.add(r, i, R.randrange(nq(f)), R.choice(["x", "y", "z", X0, Y0, ("X", 1), ("Z", 1)]))
            elif r in Q: w = R.choice(FV); E.add(r, i, w, R.choice("xyz") if isthing(w) else (R.choice("XYZ"), w[1]))
            else: E.add(r, i, R.choice(FV[2:]))
        except No: pass
    return E, pr
_step = step
def step(r, a, D):
    """as above; a renaming must keep the kind of the variable"""
    if r == "ren":
        def nth(f, i):
            if f[0] in Q: return f[1] if i == 0 else nth(f[2], i-1)
            for g in f[1:]:
                if i < nq(g): return nth(g, i)
                i -= nq(g)
        o = nth(D[a[0]], a[1]); need(isthing(o) == isthing(a[2]) and (isthing(o) or o[1] == a[2][1]), "kind")
    return _step(r, a, D)
cnt = collections.Counter(); ok = True; sem = 0; N = 600
for s in range(N):
    E, pr = rnd(s)
    try: L = lift(E, pr)
    except No as e: ok = False; print("   ", s, e); break
    ok &= L.D[-1] == imp(pr, E.D[-1]) and all(r != "prem" for r, _ in L.S); cnt.update(r for r, _ in E.S)
    if len(signs(L.D[-1])[1]) <= 4 and nq(L.D[-1]) <= 5: sem += 1; ok &= not refuted(L.D[-1])
J(ok and min(cnt[r] for r in RULES) >= 50, f"lemma: {N} random derivations from closed premises lifted by cases 1-8, no premise left; {sem} end formulas true in 1 and 2 things; " + " ".join(f"{r}:{cnt[r]}" for r in RULES))
# ---- 4. every use of 'closed' is needed, for both kinds of variable, in cases 4, 5, 6
def fails(pr, build, word):
    E = Der(); i = E.add("prem", pr); build(E, i)
    try: lift(E, pr)
    except No as e: return word in str(e) and refuted(imp(pr, E.D[-1]))
    return False
T = imp(C, C); Aa = P("A", "a")
bi = lambda r, f, v, w: lambda E, i: E.add(r, E.by(f, i), v, w)
J(all([fails(Aa, lambda E, i: E.add("subt", i, "a", "b"), "changed"), fails(A, lambda E, i: E.add("subf", i, A0, (), neg(A)), "changed"),
       fails(Aa, bi("all", imp(T, Aa), "a", "x"), "proviso"), fails(A, bi("all", imp(T, A), A0, X0), "proviso"),
       fails(Aa, bi("ex", imp(neg(Aa), C), "a", "x"), "proviso"), fails(A, bi("ex", imp(neg(A), C), A0, X0), "proviso")]),
  "with an open premise cases 4, 5, 6 break down for things and for formulas (six examples), each time P -> G is false")
# ---- 5. the example of the page by the theorem, with my own rules
def gen(E, i, v, w): j = E.by(imp(T, E.D[i]), i); j = E.add("all", j, v, w); return E.by(E.D[j][2], j)
def drop(E, i, v): j = E.by(imp(T, E.D[i]), i); j = E.add("allinv", j, v); return E.by(E.D[j][2], j)
cA, cB = ("all", X0, X), ("all", X0, ("all", Y0, con(X, Y)))
E = Der(); i = drop(E, E.add("prem", cA), A0); i = E.add("subf", i, A0, (), con(A, B)); gen(E, gen(E, i, B0, Y0), A0, X0)
G = Der(); i = drop(G, drop(G, G.add("prem", cB), A0), B0); gen(G, G.by(A, i), A0, X0)
L1, L2 = lift(E, cA), lift(G, cB)
J(L1.D[-1] == imp(cA, cB) and L2.D[-1] == imp(cB, cA) and refuted(("~", A, con(A, B))),
  "r19-r20: from the two derivations both halves of (X)X ~ (X)(Y)(X & Y); the open formulas are not equivalent")
# ---- 6. converse half
E = Der(); e = E.add("prem", ("~", cA, cB)); i = E.add("prem", A); i = gen(E, i, A0, X0); i = E.by(cB, i, e); i = drop(E, drop(E, i, A0), B0); a = E.D[i]
E = Der(); e = E.add("prem", ("~", cA, cB)); i = E.add("prem", con(A, B)); i = gen(E, gen(E, i, B0, Y0), A0, X0); i = E.by(cA, i, e); b = E.D[drop(E, i, A0)]
J(a == con(A, B) and b == A, "converse half on the same pair: bind, detach, drop, in both directions")
print(f"{n-bad} of {n} pass")
