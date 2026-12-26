"""Referee's own checks.  Nothing of the first reader's code is used.  Formulas have NAMED bound variables and the
calculus has an explicit renaming rule, so case 8 of the lemma is exercised here.
free: a b c (things), A1 B1 C0 (formula variables; the digit is the number of places); bound: x y z, X1 Y1 Z0 ...
('p',name,args) ('not',f) ('imp',f,g) ('and',f,g) ('all'|'ex',v,f)"""
import itertools, random, collections
class No(Exception): pass
def need(c, w="refused"):
    if not c: raise No(w)
n = bad = 0
def J(ok, s):
    global n, bad
    n += 1; bad += not ok; print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {s}")
p = lambda v, *a: ("p", v, a)
imp = lambda f, g: ("imp", f, g)
And = lambda f, g: ("and", f, g)
Not = lambda f: ("not", f)
al = lambda v, f: ("all", v, f)
ex = lambda v, f: ("ex", v, f)
isform = lambda v: v[0].isupper()
FREE = ["a", "b", "c", "A1", "B1", "C0"]; BND = {"a": "xyz", 1: ["X1", "Y1", "U1"], 0: ["X0", "Y0", "Z0"]}
kinds = lambda v: BND[int(v[1])] if isform(v) else BND["a"]
def names(f):
    if f[0] == "p": return {f[1], *f[2]}
    if f[0] in ("all", "ex"): return {f[1]} | names(f[2])
    return set().union(*map(names, f[1:]))
fv = lambda f: names(f) & set(FREE)
def wf(f, sc=()):
    if f[0] == "p":
        need(len(f[2]) == int(f[1][1])); need(all(v in FREE or v in sc for v in (f[1], *f[2])), "unbound")
    elif f[0] in ("all", "ex"): need(f[1] not in sc and f[1] not in FREE, "same sign nested"); wf(f[2], sc + (f[1],))
    else:
        for g in f[1:]: wf(g, sc)
    return f
def put(f, v, w):                                   # letter v by letter w
    if f[0] == "p": return ("p", w if f[1] == v else f[1], tuple(w if a == v else a for a in f[2]))
    if f[0] in ("all", "ex"): return (f[0], f[1], put(f[2], v, w))
    return (f[0],) + tuple(put(g, v, w) for g in f[1:])
def putf(f, v, body):                               # formula variable v by body, whose argument place is written '*'
    if f[0] == "p": return (put(body, "*", f[2][0]) if f[2] else body) if f[1] == v else f
    if f[0] in ("all", "ex"): return (f[0], f[1], putf(f[2], v, body))
    return (f[0],) + tuple(putf(g, v, body) for g in f[1:])
def at(f, path, h):
    if not path: return h(f)
    i = path[0]; need(i < len(f) and isinstance(f[i], tuple) and f[0] != "p"); return f[:i] + (at(f[i], path[1:], h),) + f[i+1:]
def taut(f):
    S = set()
    def at_(g):
        if g[0] in ("p", "all", "ex"): S.add(g)
        else: [at_(h) for h in g[1:]]
    def v(g, e):
        if g in e: return e[g]
        if g[0] == "not": return not v(g[1], e)
        if g[0] == "imp": return not v(g[1], e) or v(g[2], e)
        return v(g[1], e) and v(g[2], e)
    at_(f); S = sorted(S, key=str)
    return all(v(f, dict(zip(S, b))) for b in itertools.product((0, 1), repeat=len(S)))
AX = [imp(al("x", p("A1", "x")), p("A1", "a")), imp(p("A1", "a"), ex("x", p("A1", "x")))]
def step(D, r, a):
    if r == "taut": need(taut(a[0]), "not identical"); f = a[0]
    elif r == "ax": f = AX[a[0]]
    elif r == "prem": f = a[0]
    elif r == "mp": need(D[a[1]][0] == "imp" and D[a[1]][1] == D[a[0]]); f = D[a[1]][2]
    elif r == "sub": i, v, t = a; f = putf(D[i], v, t) if isform(v) else put(D[i], v, t)
    elif r == "ren":
        i, path, w = a
        def h(g): need(g[0] in ("all", "ex") and w in kinds2(g[1]) and w not in names(g)); return (g[0], w, put(g[2], g[1], w))
        f = at(D[i], path, h)
    else:
        i, v, w = a; g = D[i]; need(g[0] == "imp"); _, l, q = g
        if r == "all": need(v not in fv(l), "proviso"); need(w in kinds(v)); f = imp(l, al(w, put(q, v, w)))
        elif r == "ex": need(v not in fv(q), "proviso"); need(w in kinds(v)); f = imp(ex(w, put(l, v, w)), q)
        elif r == "allinv": need(q[0] == "all" and q[1] in kinds(v) and isform(v)); f = imp(l, put(q[2], q[1], v))
        elif r == "exinv": need(l[0] == "ex" and l[1] in kinds(v) and isform(v)); f = imp(put(l[2], l[1], v), q)
    return wf(f)
def kinds2(x): return next(k for k in BND.values() if x in k)
class Der:
    def __init__(s): s.D = []; s.S = []
    def add(s, r, *a): f = step(s.D, r, a); s.D.append(f); s.S.append((r, a)); return len(s.D) - 1
    def by(s, f, *I):
        g = f
        for i in reversed(I): g = imp(s.D[i], g)
        k = s.add("taut", g)
        for i in I: k = s.add("mp", i, k)
        return k
def recheck(E): D = []; [D.append(step(D, r, a)) for r, a in E.S]; return D == E.D
def lift(E, P):
    """cases 1-8; case 8 renames in the part G only and never touches P"""
    L = Der(); m = []; I = lambda f: imp(P, f)
    for (r, a), f in zip(E.S, E.D):
        if r == "prem": need(f == P); j = L.add("taut", I(P))
        elif r in ("taut", "ax"): j = L.by(I(f), L.add(r, *a))
        elif r == "mp": j = L.by(I(f), m[a[0]], m[a[1]])
        elif r == "sub": j = L.add("sub", m[a[0]], *a[1:])
        elif r == "ren": j = L.add("ren", m[a[0]], (2,) + a[1], a[2])
        else:
            _, l, q = E.D[a[0]]
            j = L.by(imp(And(P, l), q) if r in ("all", "allinv") else imp(l, imp(P, q)), m[a[0]])
            j = L.by(I(f), L.add(r, j, *a[1:]))
        need(L.D[j] == I(f), "line not reached"); m.append(j)
    return L
def preds(N, k):
    T = list(itertools.product(range(N), repeat=k))
    for b in itertools.product((0, 1), repeat=len(T)): yield {t for t, c in zip(T, b) if c}
def ev(f, N, e):
    k = f[0]
    if k == "p": return tuple(e[a] for a in f[2]) in e[f[1]]
    if k == "not": return not ev(f[1], N, e)
    if k == "imp": return not ev(f[1], N, e) or ev(f[2], N, e)
    if k == "and": return ev(f[1], N, e) and ev(f[2], N, e)
    d = preds(N, int(f[1][1])) if isform(f[1]) else range(N)
    return (all if k == "all" else any)(ev(f[2], N, {**e, f[1]: t}) for t in d)
def true(f, N):
    V = sorted(fv(f))
    return all(ev(f, N, dict(zip(V, c))) for c in itertools.product(*[list(preds(N, int(v[1]))) if isform(v) else range(N) for v in V]))
def cl(f, pre):
    for v, w in pre: f = al(w, put(f, v, w))
    return wf(f)

# J01  the statement itself, complete for two formula variables without argument, as truth functions
F4 = range(16); val = lambda f, a, b: f >> (2*a + b) & 1
comp = lambda f, g, h: sum(val(f, val(g, a, b), val(h, a, b)) << (2*a + b) for a in (0, 1) for b in (0, 1))
def derivable(f):
    S = {f, 15}
    while True:
        T = S | {comp(g, h, k) for g in S for h in F4 for k in F4} | {h for g in S for h in F4 if (~g | h) & 15 in S}
        if T == S: return S
        S = T
R = {f: derivable(f) for f in F4}
J(all((g in R[f] and f in R[g]) == ((f == 15) == (g == 15)) for f in F4 for g in F4),
  "all 256 pairs of truth functions of A, B: derivable from each other exactly when the closures (X)(Y).. are equivalent")

# J02  random derivations with named variables
prem = [al("X1", al("x", p("X1", "x"))), al("x", ex("X1", And(p("X1", "x"), Not(p("X1", "x"))))),
        al("X1", imp(al("x", p("X1", "x")), ex("y", p("X1", "y")))), al("X0", imp(p("X0"), al("Y0", p("Y0")))), ex("x", al("X1", imp(p("X1", "x"), p("X1", "x"))))]
Aa, Bb, C = p("A1", "a"), p("B1", "b"), p("C0")
base = [Aa, Bb, C, al("x", p("A1", "x")), ex("X1", And(p("X1", "a"), C)), al("X0", p("X0")), al("X1", imp(p("X1", "a"), p("X1", "b"))), al("y", ex("x", imp(p("A1", "x"), p("B1", "y"))))]
def paths(f, q=()):
    if f[0] in ("all", "ex"): yield q
    if f[0] != "p":
        for i, g in enumerate(f):
            if isinstance(g, tuple): yield from paths(g, q + (i,))
def rnd(seed):
    Z = random.Random(seed); E = Der(); P = Z.choice(prem); E.add("prem", P)
    for _ in range(260):
        if len(E.D) >= 28: break
        r = Z.choice(["taut", "mp", "mp", "sub", "sub", "ren", "ren", "all", "all", "ex", "ex", "allinv", "exinv", "ax", "weak"]); i = Z.randrange(len(E.D)); g = E.D[i]
        if len(str(g)) > 700: continue
        try:
            if r == "taut": x, y = Z.choice(base), Z.choice(base); E.add("taut", Z.choice([imp(x, x), imp(And(x, y), x), imp(x, imp(y, x))]))
            elif r == "weak": E.by(imp(Z.choice(base), g), i)
            elif r == "ax": E.add("ax", Z.randrange(2))
            elif r == "mp":
                c = [(i, j) for i, x in enumerate(E.D) for j, y in enumerate(E.D) if y[0] == "imp" and y[1] == x]
                if c: E.add("mp", *Z.choice(c))
            elif r == "sub":
                if not fv(g): continue
                v = Z.choice(sorted(fv(g)))
                if isform(v): E.add("sub", i, v, put(Z.choice(base), "a", "*") if v[1] == "1" else Z.choice(base))
                else: E.add("sub", i, v, Z.choice("abc"))
            elif r == "ren":
                q = list(paths(g))
                if q: q = Z.choice(q); h = g; [h := h[k] for k in q]; E.add("ren", i, q, Z.choice(kinds2(h[1])))
            else: v = Z.choice(FREE[3:] if "inv" in r else FREE); E.add(r, i, v, Z.choice(kinds(v)))
        except No: pass
    return E, P
cnt = collections.Counter(); ok = True; lines = 0; sem = tried = 0; N = 500
for s in range(N):
    E, P = rnd(s); ok &= recheck(E)
    try: L = lift(E, P)
    except No: ok = False; continue
    ok &= recheck(L) and all(r != "prem" for r, _ in L.S); lines += len(E.D); cnt.update(r for r, _ in E.S)
    if len(fv(E.D[-1])) <= 4 and len(str(E.D[-1])) < 500: tried += 1; sem += true(imp(P, E.D[-1]), 1) and true(imp(P, E.D[-1]), 2)
J(ok and min(cnt[r] for r in ("sub", "ren", "all", "ex", "allinv", "exinv", "mp", "ax")) >= 50,
  f"lemma, {N} random derivations with named variables and renaming: each of {lines} lines G lifted to P -> G; " + " ".join(f"{k}:{v}" for k, v in sorted(cnt.items())))
J(sem == tried and tried > 100, f"of these, {sem} of {tried} last lines P -> G computed true in domains of 1 and 2 things")

# J04, J05  two pairs of formulas: equivalence of the closures from the two derivations, and back
def gen(E, i, v, w):
    T = imp(p("C0"), p("C0")) if v != "C0" else imp(al("Z0", p("Z0")), al("Z0", p("Z0")))
    j = E.add("all", E.by(imp(T, E.D[i]), i), v, w); return E.by(E.D[j][2], j)
def drop(E, i, v):
    f = E.D[i]
    if isform(v): T = imp(al("Z0", p("Z0")), al("Z0", p("Z0"))); j = E.add("allinv", E.by(imp(T, f), i), v, None); return E.by(E.D[j][2], j)
    k = E.add("sub", E.add("ax", 0), "a", "c")
    if f[1] != "x": k = E.add("ren", k, (1,), f[1])              # first rename, else inner signs could clash
    k = E.add("sub", k, "A1", put(f[2], f[1], "*"))
    return E.add("mp", i, E.add("sub", k, "c", v))
def pair(A, pa, B, pb, d, e):
    big = []
    for X, px, Y, py, h in ((A, pa, B, pb, d), (B, pb, A, pa, e)):
        E = Der(); P = cl(X, px); i = E.add("prem", P)
        for v, _ in reversed(px): i = drop(E, i, v)
        need(E.D[i] == X); i = h(E, i); need(E.D[i] == Y)
        for v, w in py: i = gen(E, i, v, w)
        L = lift(E, P); need(recheck(L) and L.D[-1] == imp(P, cl(Y, py)) and all(r != "prem" for r, _ in L.S)); big.append(L)
        E = Der(); i = E.add("prem", X); q = E.add("prem", imp(P, cl(Y, py)))      # back, from one half of the equivalence
        for v, w in px: i = gen(E, i, v, w)
        i = E.add("mp", i, q)
        for v, _ in reversed(py): i = drop(E, i, v)
        need(recheck(E) and E.D[i] == Y)
    return True
A0 = p("C0")
def safe(g):
    try: return g()
    except No as e: print("   ", e); return False
Or = lambda f, g: imp(Not(f), g)
X, Y = Or(Aa, p("B1", "a")), And(Bb, imp(C, Aa))
def d(E, i):
    j = E.by(Aa, E.add("sub", i, "B1", p("A1", "*"))); k = E.add("sub", E.add("sub", j, "a", "b"), "A1", p("B1", "*")); return E.by(Y, j, k)
def e(E, i): j = E.add("sub", E.by(Bb, i), "b", "a"); return E.by(X, j)
J(safe(lambda: pair(X, [("a", "x"), ("B1", "Y1"), ("A1", "X1")], Y, [("b", "y"), ("a", "x"), ("C0", "Z0"), ("B1", "Y1"), ("A1", "X1")], d, e))
  and not true(imp(X, Y), 2), "a pair with exactly the variables of r16-r17, (A,B,a) and (A,B,C,a,b): both implications of the closures derived, and back; open formulas not equivalent")
Xc = al("x", imp(p("A1", "x"), p("A1", "a"))); Yc = imp(p("A1", "b"), al("x", p("A1", "x")))
def d2(E, i):                                       # from (x)(A(x)->A(a)) to A(b)->(x)A(x)
    j = drop(E, i, "b"); j = E.add("sub", j, "a", "c"); j = E.add("all", j, "c", "x"); return j
def e2(E, i):
    k = E.add("ax", 0); j = E.by(imp(p("A1", "b"), Aa), i, k); return gen(E, j, "b", "x")
J(safe(lambda: pair(Xc, [("a", "y"), ("A1", "X1")], Yc, [("b", "y"), ("A1", "X1")], d2, e2)),
  "a second pair, with inner bound variables: (x)(A(x)->A(a)) and A(b)->(x)A(x), both ways")

# J06  controls: each place where 'P closed' is used is needed; the checker refuses
def fails(P, *S):
    E = Der(); E.add("prem", P)
    for r, *a in S: E.add(r, *a)
    try: lift(E, P); return False
    except No: return not (true(imp(P, E.D[-1]), 1) and true(imp(P, E.D[-1]), 2))
T = imp(C, C)
J(fails(Aa, ("sub", 0, "a", "b")) and fails(C, ("sub", 0, "C0", Not(C)))
  and fails(Aa, ("taut", imp(Aa, imp(T, Aa))), ("mp", 0, 1), ("all", 2, "a", "x"))
  and fails(Not(Aa), ("taut", imp(Not(Aa), imp(Aa, Not(T)))), ("mp", 0, 1), ("ex", 2, "a", "x")),
  "open premise: cases 4 (a and A), 5 and 6 each break, and P -> G is false in at most 2 things")
# J07  semantic form of cases 5, 6: complete over a domain of 2 things
J(all((not all(not P or not U or V[a] for a in (0, 1)) or (not P or not U or all(V))) and
      (not all(not V[a] or not P or U for a in (0, 1)) or (not any(V) or not P or U))
      for P in (0, 1) for U in (0, 1) for V in itertools.product((0, 1), repeat=2)), "cases 5 and 6 as rules on truth values, complete for 2 things, P and U constant")
print(f"{n-bad} of {n} pass")
