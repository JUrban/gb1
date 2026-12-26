"""Referee's checks.  Own formulas, own evaluator, own derivation checker and own builder (J09, J10 alone load the
first reader's builder, to put ITS derivations before MY checker).  Formulas: ('var',A) ('pred',P,args) ('not',f)
('and'|'or'|'imp'|'iff',f,g) ('all'|'ex',x,f).  Free letters a.. , names 0,1; bound letters x,y,z,u,v,w."""
import itertools, os, random, sys
n = 0
def J(ok, t):
    global n; n += 1; print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {t}")
OPS = {"and": lambda p, q: p and q, "or": lambda p, q: p or q, "imp": lambda p, q: (not p) or q, "iff": lambda p, q: bool(p) == bool(q)}
bd = lambda t: t[0] in "xyzuvw"
def v(s): return ("var", s)
def p(P, *a): return ("pred", P, a)
def sub(f, m):
    k = f[0]
    if k == "var": return f
    if k == "pred": return (k, f[1], tuple(m.get(t, t) for t in f[2]))
    if k in ("all", "ex"): return (k, f[1], sub(f[2], {a: b for a, b in m.items() if a != f[1]}))
    return (k,) + tuple(sub(g, m) for g in f[1:])
def lets(f):
    k = f[0]
    if k == "var": return set()
    if k == "pred": return set(f[2])
    if k in ("all", "ex"): return lets(f[2]) | {f[1]}
    return set().union(*(lets(g) for g in f[1:]))
def wff(f, sc=frozenset()):
    k = f[0]
    if k == "var": return True
    if k == "pred": return all(not bd(t) or t in sc for t in f[2])
    if k in ("all", "ex"): return bd(f[1]) and f[1] not in sc and wff(f[2], sc | {f[1]})
    return all(wff(g, sc) for g in f[1:])
def plug(K, X, args):
    k = K[0]
    if k == "var": return X if K[1] == "H" else K
    if k == "pred": return sub(X, dict(zip(args, K[2]))) if K[1] == "H" else K
    if k in ("all", "ex"): return (k, K[1], plug(K[2], X, args))
    return (k,) + tuple(plug(g, X, args) for g in K[1:])
def hasH(K):
    return K[1] == "H" if K[0] in ("var", "pred") else hasH(K[2]) if K[0] in ("all", "ex") else any(map(hasH, K[1:]))
def ev(f, M, e, D):
    k = f[0]
    if k == "var": return M[f[1]]
    if k == "pred": return M[f[1]][tuple(e[t] for t in f[2])]
    if k == "not": return not ev(f[1], M, e, D)
    if k == "all": return all(ev(f[2], M, {**e, f[1]: d}, D) for d in range(D))
    if k == "ex": return any(ev(f[2], M, {**e, f[1]: d}, D) for d in range(D))
    return OPS[k](ev(f[1], M, e, D), ev(f[2], M, e, D))
def skel(f, d):                    # the propositional skeleton: prime parts and quantified parts are letters
    k = f[0]
    if k in ("not", "and", "or", "imp", "iff"): return (k,) + tuple(skel(g, d) for g in f[1:])
    return ("var", d.setdefault(f, str(len(d))))
def taut(f):
    d = {}; s = skel(f, d); ns = list(d.values())
    return len(ns) < 13 and all(ev(s, dict(zip(ns, w)), {}, 1) for w in itertools.product((False, True), repeat=len(ns)))

# ---- 1. the statement by truth tables, propositional
def layer(fs, two=("and", "or", "imp", "iff")):
    return list(dict.fromkeys(fs + [("not", f) for f in fs] + [(o, f, g) for o in two for f in fs for g in fs]))
A, B, C, D_, H = map(v, "ABCDH"); IFF = lambda f, g: ("iff", f, g); IMP = lambda f, g: ("imp", f, g)
c1 = layer([H, C, D_]); c2 = [K for K in layer(c1) if hasH(K)]
J(all(taut(IMP(IFF(A, B), IFF(plug(K, A, ()), plug(K, B, ())))) for K in c2), f"p. 65: (A~B)->(K[A]~K[B]) is a tautology for all {len(c2)} contexts in H, C, D of depth up to 2")
J(not taut(IFF(plug(H, A, ()), plug(H, B, ()))) and not taut(IFF(plug(("and", H, C), A, ()), plug(("and", H, C), B, ()))), "without A~B the clause of p. 71 r05-r08 is false (K = H, K = H&C)")

# ---- 2. semantic search for a counterexample, with quantifiers: provably equivalent pairs with signs of their own
R = lambda s, t: p("R", s, t)
no = lambda f: ("not", f); al = lambda x, f: ("all", x, f); ex = lambda x, f: ("ex", x, f)
pairs = [(ex("z", R("a", "z")), no(al("z", no(R("a", "z"))))), (al("z", IMP(R("z", "a"), p("P", "a"))), IMP(ex("w", R("w", "a")), p("P", "a"))),
         (R("a", "b"), no(no(R("a", "b")))), (ex("z", ("and", R("a", "z"), p("P", "b"))), ("and", p("P", "b"), ex("w", R("a", "w")))),
         (p("P", "a"), ("and", p("P", "a"), ("or", R("b", "b"), no(R("b", "b"))))), (al("z", al("w", ("or", R("z", "a"), R("w", "b")))), ("or", al("z", R("z", "a")), al("z", R("z", "b"))))]
def models(D):
    for r in itertools.product((0, 1), repeat=D * D):
        for q in itertools.product((0, 1), repeat=D):
            yield {"R": dict(zip(itertools.product(range(D), repeat=2), r)), "P": {(i,): q[i] for i in range(D)}}
def fails(f, D, Ms):
    fr = [t for t in lets(f) if not bd(t)]
    return any(not ev(f, M, dict(zip(fr, e)), D) for M in Ms for e in itertools.product(range(D), repeat=len(fr)))
M1, M2 = list(models(1)), list(models(2)); rr = random.Random(5); M3 = rr.sample(list(models(3)), 12)
J(all(not fails(IFF(f, g), D, M) for f, g in pairs for D, M in ((1, M1), (2, M2), (3, list(models(3))))), f"{len(pairs)} pairs A(a,b) ~ B(a,b) with signs of their own hold in all structures with 1, 2, 3 things")
ats = [p("H", s, t) for s, t in (("a", "b"), ("b", "a"), ("a", "a"))] + [R("a", "b"), p("P", "a")]
def qs(fs): return [(q, x, sub(f, {a: x})) for q in ("all", "ex") for a, x in (("a", "x"), ("b", "y")) for f in fs if a in lets(f) and x not in lets(f)]
l1 = layer(ats) + qs(ats); l2 = qs(l1) + [no(f) for f in l1] + [(o, f, g) for o in ("and", "or", "imp", "iff") for f in qs(ats) for g in ats]
l3 = qs(l2); CT = [K for K in dict.fromkeys(l1 + l2 + l3) if hasH(K)]
samp = rr.sample(CT, 260); Mx = rr.sample(M2, 14)
J(all(wff(plug(K, f, ("a", "b"))) and not fails(IFF(plug(K, f, ("a", "b")), plug(K, g, ("a", "b"))), D, M) for K in samp for f, g in pairs for D, M in ((2, Mx), (3, M3[:2]))),
  f"no counterexample: {len(samp)} of {len(CT)} contexts with quantifiers x {len(pairs)} pairs, samples of structures with 2 and 3 things")

# ---- 3. my derivation checker and builder (insertion one letter at a time, as p. 63 r13; names 0, 1 allowed)
def check(L, given, goal, simult=False):
    for i, (f, r) in enumerate(L):
        if not wff(f): return False
        k = r[0]; ref = lambda j: L[j][0] if 0 <= j < i else ("none",)
        if k == "given": ok = f == given
        elif k == "id": ok = taut(f)
        elif k == "mp": ok = ref(r[2]) == ("imp", ref(r[1]), f)
        elif k == "ins": ok = (simult or len(r[2]) == 1) and not any(bd(t) or t in "01" for t in r[2]) and not any(bd(t) for t in r[2].values()) and f == sub(ref(r[1]), r[2])
        elif k == "ax":
            u, w = (f[1], f[2]) if r[1] == "all" else (f[2], f[1])
            ok = f[0] == "imp" and u[0] == r[1] and not bd(r[2]) and w == sub(u[2], {u[1]: r[2]})
        elif k == "rule":
            g = ref(r[2]); a, x = r[3], r[4]; ok = g[0] == "imp" and not bd(a) and a not in "01" and bd(x)
            if ok:
                s, b = (g[1], g[2]) if r[1] == "all" else (g[2], g[1]); qf = (r[1], x, sub(b, {a: x}))
                ok = a not in lets(s) and x not in lets(b) and f == (IMP(s, qf) if r[1] == "all" else IMP(qf, s))
        else: ok = False
        if not ok: return False
    return bool(L) and L[-1][0] == goal
def build(K, X, Y, args):
    L = [(IFF(X, Y), ("given",))]; new = (f"e{i}" for i in itertools.count())
    def add(f, r): L.append((f, r)); return len(L) - 1
    def by(goal, *ps):              # goal follows from earlier lines by one identical formula
        f = goal
        for i in reversed(ps): f = IMP(L[i][0], f)
        j = add(f, ("id",))
        for i in ps: j = add(L[j][0][2], ("mp", i, j))
        return j
    def go(K):
        S, T = plug(K, X, args), plug(K, Y, args); k = K[0]
        if not hasH(K): return add(IFF(S, T), ("id",))
        if k == "pred":            # simultaneous insertion got by single ones through new letters
            j = 0; tmp = [next(new) for _ in args]
            for a, t in list(zip(args, tmp)) + list(zip(tmp, K[2])): j = add(sub(L[j][0], {a: t}), ("ins", j, {a: t}))
            return j
        if k in ("all", "ex"):
            e = next(new); i = go(sub(K[2], {K[1]: e})); hs = []; S1, T1 = L[i][0][1:]
            for U1, U, W1, W in ((S1, S, T1, T), (T1, T, S1, S)):
                h = by(IMP(U1, W1), i)
                j = by(IMP(U, W1), add(IMP(U, U1), ("ax", k, e)), h) if k == "all" else by(IMP(U1, W), h, add(IMP(W1, W), ("ax", k, e)))
                hs.append(add(IMP(U, W), ("rule", k, j, e, K[1])))
            return by(IFF(S, T), *hs)
        return by(IFF(S, T), *[go(g) for g in K[1:]])
    if go(K) != len(L) - 1: raise ValueError
    return L, IFF(plug(K, X, args), plug(K, Y, args))
two = ("a", "b"); PA, PB = p("A", *two), p("B", *two); ok = m = 0
for K in CT:
    L, g = build(K, PA, PB, two); ok += check(L, IFF(PA, PB), g); m = max(m, len(L))
J(ok == len(CT), f"own derivations by p. 63 for all {len(CT)} contexts (H with two places, exchanged and equal letters, up to three signs), at most {m} lines")
ok = 0; sm = rr.sample(CT, 200)
for K in sm:
    for f, g in pairs: L, z = build(K, f, g, two); ok += check(L, IFF(f, g), z)
J(ok == len(sm) * len(pairs), f"own derivations for {len(sm)} contexts x {len(pairs)} pairs with signs of their own ({ok})")
names = [al("x", ("or", p("H", "x", "0"), p("H", "0", "x"))), ("iff", p("H", "0", "1"), ex("y", p("H", "y", "y"))), al("x", ex("y", al("z", IMP(p("H", "x", "z"), p("H", "z", "y")))))]
J(all(check(*(lambda t: (t[0], IFF(PA, PB), t[1]))(build(K, PA, PB, two))) for K in names), "case 1 with proper names in the places (not spoken of in answer.md) and a prefix of three signs")

# ---- 4. does my checker refuse?  the two conditions on a and x, and the premise as a theorem only
Pa, Qa = p("A", "a"), p("B", "a"); Ax = al("x", p("A", "x"))
bad = [([(IMP(Pa, Pa), ("id",)), (IMP(Pa, Ax), ("rule", "all", 0, "a", "x"))], IMP(Pa, Ax)),
       ([(IMP(ex("y", R("y", "a")), ex("x", R("x", "a"))), ("given",)), (IMP(ex("y", R("y", "a")), al("x", ex("x", R("x", "x")))), ("rule", "all", 0, "a", "x"))], IMP(ex("y", R("y", "a")), al("x", ex("x", R("x", "x"))))),
       ([(IFF(Pa, Ax), ("id",))], IFF(Pa, Ax))]
L, g = build(al("x", p("H", "x")), Pa, Qa, ("a",)); drop = 0
for i in range(len(L)):            # each line's formula exchanged for that of another line, its reason kept
    drop += all(not check(L[:i] + [(L[j][0], L[i][1])] + L[i + 1:], IFF(Pa, Qa), g) for j in range(len(L)) if L[j][0] != L[i][0] and L[i][1][0] != "id")
J(not any(check(l, l[0][0], g_) for l, g_ in bad) and drop == len(L), f"my checker refuses a in the front member, x in B(a), A(a)~(x)A(x), and exchanged formulas in each of {len(L)} lines")

# ---- 5. the first reader's derivations before my checker
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(here, "..", "proof", "checks"), os.path.join(here, "..", "tools")]
import calculus as fr
ok = tot = 0
for K in CT:
    r = fr.derive(K, PA, PB, two); tot += 1; ok += r[0] is True and check(r[1], IFF(PA, PB), IFF(plug(K, PA, two), plug(K, PB, two)), True)
J(ok == tot, f"the first reader's builder on my {tot} contexts: every derivation passes my checker")
J(all(taut(f) for f in fr.SCH.values()) and len(fr.SCH) == 13, "his 13 identical formulas are tautologies by my truth tables")

# ---- 6. the conditions
E1, E2 = ex("y", R("y", "a")), ex("x", R("x", "a")); T = al("x", ex("x", R("x", "x")))
S = al("x", ex("y", R("y", "x")))
J(not fails(IFF(E1, E2), 2, M2) and fails(IFF(S, T), 2, M2) and not wff(T), "x in B(a): premise holds, the result fails in 2 things, and it is no formula by p. 63 r21")
X = IMP(IFF(p("P", "a"), R("a", "a")), IFF(al("x", p("P", "x")), al("x", R("x", "x"))))
J(not fails(X, 1, M1) and fails(X, 2, M2), "behind (x) only a rule for provable equivalences: the implication fails in 2 things")
