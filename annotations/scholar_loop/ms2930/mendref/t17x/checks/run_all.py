"""Referee's own checks; no code of the first reader is used.
Atom: ('P',t) or ('R',s,t).  Others: ('-',F) ('v'|'&'|'>',F,G) ('A'|'E',w,F).  '#' marks the argument place."""
import itertools, random, sys
bad = 0
def J(n, ok, t):
    global bad; bad += not ok
    print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {t}")
BD = ("x", "y", "z", "w"); BIN = ("v", "&", ">")

def tokens(F):
    """formula as a flat tuple of signs: letters are compared place by place"""
    if F[0] in ("P", "R"): return F
    if F[0] == "-": return ("-",) + tokens(F[1])
    if F[0] in BIN: return (F[0],) + tokens(F[1]) + tokens(F[2])
    return (F[0], F[1]) + tokens(F[2])
def mapl(F, f):
    if F[0] in ("P", "R"): return (F[0],) + tuple(f(t) for t in F[1:])
    if F[0] == "-": return ("-", mapl(F[1], f))
    if F[0] in BIN: return (F[0], mapl(F[1], f), mapl(F[2], f))
    return (F[0], f(F[1]), mapl(F[2], f))
def sub(F, s, t): return mapl(F, lambda l: t if l == s else l)
def has(F, l): return l in tokens(F)
def formula(F, on=frozenset()):
    if F[0] in ("P", "R"): return all(t not in BD or t in on for t in F[1:])
    if F[0] == "-": return formula(F[1], on)
    if F[0] in BIN: return formula(F[1], on) and formula(F[2], on)
    return F[1] in BD and F[1] not in on and formula(F[2], on | {F[1]})
def nameless(F, st=()):
    """binding structure: equal exactly for formulas that differ only in bound letters"""
    if F[0] in ("P", "R"): return (F[0],) + tuple(st.index(t) if t in st else t for t in F[1:])
    if F[0] == "-": return ("-", nameless(F[1], st))
    if F[0] in BIN: return (F[0], nameless(F[1], st), nameless(F[2], st))
    return (F[0], nameless(F[2], (F[1],) + st))
def onestep(F, s, t):
    """all results of ONE legal renaming s -> t of one quantifier in F"""
    def go(G, on):
        if G[0] in ("P", "R"): return
        if G[0] == "-":
            for H in go(G[1], on): yield ("-", H)
        elif G[0] in BIN:
            for H in go(G[1], on): yield (G[0], H, G[2])
            for H in go(G[2], on): yield (G[0], G[1], H)
        else:
            if G[1] == s and not has(G[2], t) and t not in on: yield (G[0], t, sub(G[2], s, t))
            for H in go(G[2], on | {G[1]}): yield (G[0], G[1], H)
    return go(F, frozenset())
def rename_all(F, s, t):
    """follow every order of legal renamings; the set of end formulas"""
    seen = {F}; todo = [F]; end = set()
    while todo:
        G = todo.pop(); nx = list(onestep(G, s, t))
        if not nx: end.add(G)
        for H in nx:
            assert formula(H) and nameless(H) == nameless(F)
            if H not in seen: seen.add(H); todo.append(H)
    return end

def forms(d, free, bnd, on=()):
    L = free + on
    for t in L: yield ("P", t)
    for s in L:
        for t in L: yield ("R", s, t)
    if d:
        for w in bnd:
            if w not in on:
                for G in forms(d - 1, free, bnd, on + (w,)):
                    yield ("A", w, G); yield ("E", w, G)
def rnd(r, d, free, bnd, on=()):
    c = r.random(); L = free + on + on
    if d == 0 or c < .15:
        return ("P", r.choice(L)) if r.random() < .3 else ("R", r.choice(L), r.choice(L))
    if c < .6:
        o = [w for w in bnd if w not in on]
        if o:
            w = r.choice(o); return (r.choice("AE"), w, rnd(r, d - 1, free, bnd, on + (w,)))
    if c < .68: return ("-", rnd(r, d - 1, free, bnd, on))
    return (r.choice(BIN), rnd(r, d - 1, free, bnd, on), rnd(r, d - 1, free, bnd, on))

def prove(A, M, dual):
    """premise A > M[b] (or M[b] > A); M carries '#'. Every line rebuilt and tested against the rule. True or the step that fails"""
    q = "E" if dual else "A"
    A1, M1 = (sub(A, "a", "c"), sub(M, "a", "c"))
    if has(A1, "a") or has(M1, "a"): return "1"
    # step 2 on letters actually written, not on the marker
    A2 = sub(sub(A, "a", "c"), "b", "a"); B2 = sub(sub(sub(M, "#", "b"), "a", "c"), "b", "a")
    if has(A2, "a") or B2 != sub(M1, "#", "a"): return "2"
    e = rename_all(B2, "x", "y")
    if len(e) != 1: return "3"
    B3 = e.pop()
    if has(B3, "x") or B3 != sub(B2, "x", "y"): return "3"
    if [i for i, t in enumerate(tokens(B3)) if t == "a"] != [i for i, t in enumerate(tokens(M)) if t == "#"]: return "4"
    C4 = (q, "x", sub(B3, "a", "x"))
    if not formula(C4): return "4"
    A5, C5 = sub(A2, "c", "a"), sub(C4, "c", "a")
    if A5 != A or C5 != (q, "x", sub(sub(M, "x", "y"), "#", "x")): return "5"
    Z = (q, "z0", sub(C5[2], "x", "z0"))
    if sum(t == "x" for t in tokens(C5)[2:]) != sum(t == "#" for t in tokens(M)): return "6"
    BDx = Z; seen = rename_z(BDx)
    if len(seen) != 1: return "6"
    G = seen.pop()
    if has(G, "y"): return "6"
    G = (q, "y", sub(G[2], "z0", "y"))
    return G == (q, "y", sub(M, "#", "y")) and formula(G) and nameless(G) == nameless(C5)
def rename_z(Z):
    global BD
    BD = BD + ("z0",)
    try: return rename_all(Z, "y", "x")
    finally: BD = BD[:4]

# J01: complete small class, x y z in A, x z in B, a c-free
As = list(forms(1, ("a", "d"), ("x", "y")))
Ms = [F for F in forms(2, ("a", "#"), ("x", "z")) if has(F, "#")]
res = [prove(A, M, d) for M in Ms for A in As[:3] + As[6::9] for d in (0, 1)]
J(1, all(x is True for x in res), f"derivation rebuilt line by line on {len(res)} cases ({len(Ms)} B up to two quantifiers, both schemata)")
r = random.Random(1766); n = hx = 0; ok = True
while n < 5000:
    A = rnd(r, 3, ("a", "d"), ("x", "y", "z")); M = rnd(r, 4, ("a", "d", "#"), ("x", "z", "w"))
    if not has(M, "#"): continue
    n += 1; hx += has(M, "x"); ok &= prove(A, M, n % 2) is True
J(2, ok, f"the same on {n} random pairs with all connectives, {hx} with x bound in B")

# J03, J04: the two lemmas
n = 0; ok = True
for F in forms(2, ("a", "d"), ("x", "z", "w")):
    ok &= rename_all(F, "x", "y") == {sub(F, "x", "y")}; n += 1
for _ in range(3000):
    F = rnd(r, 5, ("a", "d"), ("x", "z", "w")); ok &= rename_all(F, "x", "y") == {sub(F, "x", "y")}; n += 1
J(3, ok, f"Lemma 2: every order of legal renamings ends in F[x->y], {n} formulas")
n = 0; ok = True
for _ in range(4000):
    F = rnd(r, 5, ("a", "b", "d"), BD); G = sub(F, "a", "b")
    ok &= formula(G) and [t for t in tokens(F) if t in BD] == [t for t in tokens(G) if t in BD]; n += 1
J(4, ok, f"Lemma 1 on {n} formulas, also with the new letter already present")
F = ("A", "y", ("E", "x", ("R", "x", "y")))
J(5, rename_all(F, "x", "y") == {F}, "Lemma 2 fails if y is in F: the hypothesis is used")

# J06-J08: the statement itself in all structures with one or two things
def ev(F, e, I):
    k = F[0]
    if k == "P": return I[1] >> e[F[1]] & 1
    if k == "R": return I[2] >> (2 * e[F[1]] + e[F[2]]) & 1
    if k == "-": return not ev(F[1], e, I)
    if k == "v": return ev(F[1], e, I) or ev(F[2], e, I)
    if k == "&": return ev(F[1], e, I) and ev(F[2], e, I)
    if k == ">": return not ev(F[1], e, I) or ev(F[2], e, I)
    g = (ev(F[2], {**e, F[1]: i}, I) for i in range(I[0]))
    return all(g) if k == "A" else any(g)
STR = [(1, p, q) for p in range(2) for q in range(2)] + [(2, p, q) for p in range(4) for q in range(16)]
def breaks(P, C):
    """a structure and values of a, d in which P holds for every b and C fails"""
    for I in STR:
        for a, d in itertools.product(range(I[0]), repeat=2):
            if all(ev(P, {"a": a, "d": d, "b": b}, I) for b in range(I[0])):
                if any(not ev(C, {"a": a, "d": d, "b": b}, I) for b in range(I[0])): return True
    return False
def sides(A, M, dual):
    B = sub(M, "#", "b"); Q = ("E" if dual else "A", "y", sub(M, "#", "y"))
    return ((">", B, A), (">", Q, A)) if dual else ((">", A, B), (">", A, Q))
n = 0; ok = True
S1 = [F for F in forms(1, ("a", "#"), ("x",)) if has(F, "#")]
for A in As[:6] + As[6::6]:
    for M in S1:
        for d in (0, 1): ok &= not breaks(*sides(A, M, d)); n += 1
for _ in range(500):
    A = rnd(r, 2, ("a", "d"), ("x", "y", "z")); M = rnd(r, 3, ("a", "d", "#"), ("x", "z"))
    ok &= not breaks(*sides(A, M, n % 2)); n += 1
J(6, ok, f"no structure with 1-2 things refutes the statement: {n} pairs, both quantifiers")
J(7, breaks(*sides(("P", "b"), ("P", "#"), 0)) and breaks(*sides(("P", "b"), ("P", "#"), 1)) and
     breaks(*sides(("P", "b"), ("R", "#", "b"), 0)), "the same search finds a refutation when b stands also in A (three pairs), so J06 can fail")
def valid(F): return all(ev(F, dict(zip("abd", v)), I) for I in STR for v in itertools.product(range(I[0]), repeat=3))
T = (">", ("P", "a"), (">", ("R", "b", "b"), ("R", "b", "b"))); U = (">", ("v", ("P", "a"), ("-", ("P", "a"))), ("A", "y", (">", ("R", "b", "b"), ("R", "y", "b"))))
J(8, valid(T) and not valid(U), "b also elsewhere in B: valid premise, refutable result; so 66 r15 is needed")

# J09: step 2 from what it cites alone: hypothesis on b, c new, a gone after step 1
yes = no = 0; ok = True
SA = list(forms(1, ("a", "b", "d"), ("x",))); SM = [F for F in forms(1, ("a", "b", "#"), ("x",)) if has(F, "#")]
for A in SA:
    for M in SM:
        hyp = not has(A, "b") and not has(M, "b")
        g = lambda F: tokens(sub(sub(sub(F, "#", "b"), "a", "c"), "b", "a"))
        claim = "a" not in g(A) and [i for i, t in enumerate(g(M)) if t == "a"] == [i for i, t in enumerate(tokens(M)) if t == "#"]
        ok &= claim == hyp; yes += hyp; no += not hyp
J(9, ok, f"step 2: claim holds in all {yes} pairs with the hypothesis on b, fails in all {no} without it")
# J10: step 6 end: B[x->y][y->x] = B exactly when y is not in B
n = 0; ok = True
for _ in range(4000):
    M = rnd(r, 4, ("a", "#"), BD); n += 1
    ok &= (sub(sub(M, "x", "y"), "y", "x") == M) == (not has(M, "y"))
J(10, ok, f"step 6: going back restores B exactly when y is not in B(b) ({n} formulas)")
sys.exit(bad > 0)
