"""Referee's own checks for R154. Formulas are flat strings in Polish notation, one character a sign:
P1 R2 S0 predicates; ~ > & | connectives; A E quantifiers followed by their letter. Nothing of the first reader is used."""
import itertools as I, random, sys
FREE, BND, AR = set("abcde"), set("wxyz"), {"P": 1, "R": 2, "S": 0}
bad = 0
def J(n, ok, t):
    global bad; bad += not ok; print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {t}")
def end(F, i):
    "index after the subformula that starts at i"
    c = F[i]
    if c in AR: return i + 1 + AR[c]
    if c in "AE": return end(F, i + 2)
    return end(F, i + 1) if c == "~" else end(F, end(F, i + 1))
def formula(F):
    "63 r21, read from outside: scopes as intervals"
    if end(F, 0) != len(F): return False
    q = [(i + 1, end(F, i)) for i, c in enumerate(F) if c in "AE"]
    for i, c in enumerate(F):
        if c in BND:
            n = sum(F[s] == c and s <= i < e for s, e in q)
            if n != 1: return False
    return True
def renamings(F, letters):
    "all lines reachable by one renaming, 59 r04"
    for i, c in enumerate(F):
        if c in "AE":
            e = end(F, i); v = F[i + 1]
            for w in letters:
                if w not in F[i:e]:
                    G = F[:i] + F[i:e].replace(v, w) + F[e:]
                    if formula(G): yield G
def schema(F, dual):
    "63 r08-r10: the result, or None if not allowed"
    m = end(F, 1); L, R = F[1:m], F[m:]
    A, B = (R, L) if dual else (L, R)
    if "a" in A or "x" in B: return None
    Q = ("E" if dual else "A") + "x" + B.replace("a", "x")
    G = ">" + (Q + A if dual else A + Q)
    return G if formula(G) else None
def reach(F, T, ok, letters):
    "renamings from F to T by blind search"
    seen = {F}; todo = [F]
    while todo:
        if T in seen: return True
        todo = [G for H in todo for G in dict.fromkeys(renamings(H, letters)) if ok(G) and G not in seen and not seen.add(G)]
    return T in seen
def side(F, dual):
    m = end(F, 1); return (F[1:m], F[m:]) if dual else (F[m:], F[1:m])          # B, A
def build(q, k, ins, free, bnd):
    "every formula with q quantifiers and k connectives, all four connectives, both quantifiers at every depth"
    if q == k == 0:
        L = free + ins; yield from ("P" + s for s in L); yield from ("R" + s + t for s in L for t in L)
    if q:
        for v in bnd:
            if v not in ins:
                for f in build(q - 1, k, ins + v, free, bnd): yield "A" + v + f; yield "E" + v + f
    if k:
        for f in build(q, k - 1, ins, free, bnd): yield "~" + f
        for i in range(q + 1):
            for j in range(k):
                R = list(build(q - i, k - 1 - j, ins, free, bnd))
                for f in build(i, j, ins, free, bnd):
                    for g in R:
                        for o in ">&|": yield o + f + g
def by_the_page(A, B, dual, search):
    "answer.md steps 1-6 for b, y; True if every step is allowed and the end is the theorem"
    F = ">" + (B + A if dual else A + B)
    c = next(t for t in "cde" if t not in F)          # step 1: c must be new
    if "a" in F: F = F.replace("a", c)
    F = F.replace("b", "a")
    B1, A1 = side(F, dual)
    def ren(X, s, t, encl=""):
        "Lemma 2: x->y one quantifier at a time, checked as one-step renamings"
        while s in X:
            i = next(i for i in range(len(X)) if X[i] in "AE" and X[i + 1] == s); e = end(X, i)
            Y = X[:i] + X[i:e].replace(s, t) + X[e:]
            if Y not in renamings(X, t): return None
            X = Y
        return X
    T = B1.replace("x", "y")
    B2 = ren(B1, "x", "y")
    if B2 != T or (search and not reach(B1, T, lambda G: 1, "xy")): return False
    F = schema(">" + (B2 + A1 if dual else A1 + B2), dual)
    if F is None: return False
    F = F.replace(c, "a"); Q, A3 = side(F, dual)
    Z = Q.replace("x", "w")
    if A3 != A or Z not in renamings(Q, "w"): return False
    Z = ren(Z, "y", "x")
    if Z is None or Z.replace("w", "y") not in renamings(Z, "y"): return False
    return Z.replace("w", "y") == ("E" if dual else "A") + "y" + B.replace("b", "y")
AS = ["S", "Pa", "Rcd", "AxRxa", "EyRay", "AxEyRxy", ">AyPyExRxa"]
n = 0; ok = True
for q, k in ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1)):
    for B in build(q, k, "", "ab", "xz"):
        for A in AS if (q, k) != (1, 1) else AS[2::2]:
            for d in (0, 1): ok &= by_the_page(A, B, d, q < 2 and k < 1 or n % 97 == 0); n += 1
J(1, ok, f"steps 1-6 accepted by my own checker, both quantifiers and all connectives at every depth, b present or idle: {n} cases")
r = random.Random(17)
def rnd(d, free, bnd, ins=""):
    c = r.random(); o = [v for v in bnd if v not in ins]
    if d == 0 or c < .1: return "R" + r.choice(free + ins * 2) + r.choice(free + ins * 2)
    if c < .6 and o: v = r.choice(o); return r.choice("AE") + v + rnd(d - 1, free, bnd, ins + v)
    if c < .68: return "~" + rnd(d - 1, free, bnd, ins)
    return r.choice(">&|") + rnd(d - 1, free, bnd, ins) + rnd(d - 1, free, bnd, ins)
ok = True; hx = 0
for _ in range(6000):
    A, B = rnd(5, "ad", "xyz"), rnd(6, "abd", "xz"); hx += "x" in B; ok &= formula(A) and formula(B) and all(by_the_page(A, B, d, 0) for d in (0, 1))
J(2, ok, f"the same on 6000 random pairs of depth 5 and 6, {hx} with x in B")
# Lemma 1, stronger: ANY set of places of free letters may be refilled
ok = True; n = 0
for q, k in ((1, 0), (2, 0), (1, 1)):
    for F in build(q, k, "", "a", "xz"):
        p = [i for i, c in enumerate(F) if c in FREE]
        for s in I.product("ae", repeat=len(p)):
            G = list(F)
            for i, c in zip(p, s): G[i] = c
            G = "".join(G); n += 1; ok &= formula(G) and [c for c in G if c in BND] == [c for c in F if c in BND]
J(3, ok, f"Lemma 1 in the form that closes its one tacit step: free letters replaced at any chosen places, {n} cases")
# Lemma 2: ALL maximal runs of legal x->y renamings end in F[x->y]
ok = True; n = 0
for q, k in ((1, 0), (2, 0), (1, 1), (2, 1)):
    for F in build(q, k, "", "a", "xz"):
        if q + k == 3 and r.random() > .15: continue
        S = {F}
        while any("x" in G for G in S):
            N = set()
            for G in S:
                m = {H for H in renamings(G, "y") if H.count("x") < G.count("x")}
                ok &= bool(m) or "x" not in G; N |= m if "x" in G else {G}
            S = N
            if not S: break
        ok &= S == {F.replace("x", "y")}; n += 1
J(4, ok, f"Lemma 2: every order of the renamings x -> y stays legal and ends in F[x->y], {n} formulas")
# semantics
def val(F, i, D, M, e):
    c = F[i]
    if c in AR: return M[c][tuple(e[t] for t in F[i + 1:i + 1 + AR[c]])], i + 1 + AR[c]
    if c in "AE":
        V = []
        for d in D: x, j = val(F, i + 2, D, M, {**e, F[i + 1]: d}); V.append(x)
        return (all if c == "A" else any)(V), j
    x, j = val(F, i + 1, D, M, e)
    if c == "~": return not x, j
    y, j = val(F, j, D, M, e)
    return {">": not x or y, "&": x and y, "|": x or y}[c], j
MODELS = []
for m in (1, 2):
    D = range(m)
    for p in I.product((0, 1), repeat=m):
        for t in I.product((0, 1), repeat=m * m):
            for s in (0, 1): MODELS.append((D, {"P": {(d,): p[d] for d in D}, "R": dict(zip(I.product(D, D), t)), "S": {(): s}}))
def true_in(F, D, M):
    L = sorted(set(F) & FREE); return all(val(F, 0, D, M, dict(zip(L, v)))[0] for v in I.product(D, repeat=len(L)))
def thm(A, B, d): return (">" + B + A, ">Ey" + B.replace("b", "y") + A) if d else (">" + A + B, ">" + A + "Ay" + B.replace("b", "y"))
ok = True; n = h = 0
for q, k in ((0, 0), (1, 0), (0, 1), (2, 0)):
    for B in build(q, k, "", "ab", "xz"):
        if q == 2 and r.random() > .2: continue
        for A in ("Pa", "EyRay", "S"):
            for d in (0, 1):
                p, c = thm(A, B, d)
                for D, M in MODELS:
                    if true_in(p, D, M): h += 1; ok &= true_in(c, D, M)
                n += 1
J(5, ok, f"no counterexample: premise true for all values, conclusion too, in every structure of 1-2 things ({n} pairs, premise true {h} times)")
def fails(p, c): return any(true_in(p, D, M) and not true_in(c, D, M) for D, M in MODELS)
J(6, fails(">PbPb", ">PbAyPy") and fails(">|S~S>RbbRbb", ">|S~SAy>RbbRyb") and not formula("AyEyRyy"),
  "each hypothesis is needed: b in A, b left over in B, y in B(b)")
J(7, not reach("AxEyRyx", "AyExRxy", lambda G: 1, "xy") and reach("AxEyRyx", "AyExRxy", lambda G: 1, "xyz"),
  "step 6: exchange impossible with x, y alone (whole search space), possible with a third letter")
# K12 completed: reading N also on the initial formulas, formula substitution and detachment
def N(F, i=0):
    c = F[i]
    if c in AR: j = i + 1 + AR[c]; return F[i:j], j
    if c in "AE":
        g, j = N(F, i + 2); return ("&S~S" if F[i:i + 2] == "Ay" else F[i:i + 2] + g), j
    g, j = N(F, i + 1)
    if c == "~": return "~" + g, j
    h, j = N(F, j); return c + g + h, j
valid = lambda F: all(true_in(F, D, M) for D, M in MODELS)
ok = True; n = 0
for q, k in ((0, 0), (1, 0), (0, 1), (2, 0)):
    for C in build(q, k, "", "ab", "yz"):
        for F in (">Ax" + C.replace("b", "x") + C.replace("b", "a"), ">" + C.replace("b", "a") + "Ex" + C.replace("b", "x")):
            n += 1; ok &= valid(N(F)[0])
        ok &= N(">" + C + C)[0] == ">" + N(C)[0] * 2
p, c = thm("|Pd~Pd", "|Pb~Pb", 0)
J(8, ok and valid(N(p)[0]) and not valid(N(c)[0]), f"K12 completed: under its reading the initial formulas of 63 r07 also stay valid ({n} instances); theorem fails")
sys.exit(bad > 0)
