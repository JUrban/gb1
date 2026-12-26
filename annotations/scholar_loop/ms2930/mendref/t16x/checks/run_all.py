"""Referee's own checks; uses none of the first reader's code and not tools/logic.py.
Formulas: ('at',P,(letters)), ('not',f), (op,f,g) op in and/or/imp/iff, ('all'/'ex',x,f).  Free letters a b c n; bound x y z."""
import itertools, random
from functools import lru_cache
BOUND = "xyz"; OPS = ("and", "or", "imp", "iff"); cnt = [0, 0]
def J(ok, text):
    cnt[0] += 1; cnt[1] += bool(ok); print(f"J{cnt[0]:02d} {'PASS' if ok else 'FAIL'} {text}")
def at(P, *t): return ("at", P, tuple(t))
def ren(f, s, t):
    """letter t for letter s at argument places (all of them)"""
    if f[0] == "at": return ("at", f[1], tuple(t if u == s else u for u in f[2]))
    if f[0] in ("all", "ex"): return (f[0], f[1], ren(f[2], s, t))
    return (f[0],) + tuple(ren(g, s, t) for g in f[1:])
def occurs(f, s):
    if f[0] == "at": return s in f[2]
    if f[0] in ("all", "ex"): return f[1] == s or occurs(f[2], s)
    return any(occurs(g, s) for g in f[1:])
def signs(f):
    return 0 if f[0] == "at" else 1 + sum(signs(g) for g in f[1:] if isinstance(g, tuple))
def formula(f, k=0):
    """p. 63 r17-r21 literally: (x)F(x) from a formula F(n) that does not contain x"""
    if f[0] == "at": return not any(t in BOUND for t in f[2])
    if f[0] in ("all", "ex"):
        if ("sign", f[1]) in inner(f[2]): return False
        return formula(ren(f[2], f[1], f"n{k}"), k + 1)
    return all(formula(g, k) for g in f[1:])
def inner(f):
    if f[0] == "at": return set()
    if f[0] in ("all", "ex"): return {("sign", f[1])} | inner(f[2])
    return set().union(*(inner(g) for g in f[1:]))
def plug(K, X):
    if K[0] == "at": return ren(X, "a", K[2][0]) if K[1] == "H" else K
    if K[0] in ("all", "ex"): return (K[0], K[1], plug(K[2], X))
    return (K[0],) + tuple(plug(g, X) for g in K[1:])
def hasH(K):
    if K[0] == "at": return K[1] == "H"
    return any(hasH(g) for g in K[1:] if isinstance(g, tuple))

# --- semantics in domains of 1 and 2 things: one bit for every (R, Q, values of the letters)
LET = ("a", "n", "x", "y", "z")
def worlds(n):
    return [(R, Q, v) for R in itertools.product((0, 1), repeat=n * n) for Q in itertools.product((0, 1), repeat=n)
            for v in itertools.product(range(n), repeat=len(LET))]
W = {n: worlds(n) for n in (1, 2)}; IX = {n: {w: i for i, w in enumerate(W[n])} for n in W}
FULL = {n: (1 << len(W[n])) - 1 for n in W}
@lru_cache(None)
def half(n, l, d): return sum(1 << i for i, w in enumerate(W[n]) if w[2][LET.index(l)] == d)
def shift(n, l): return n ** (len(LET) - 1 - LET.index(l))
@lru_cache(None)
def val(f, n):
    F = FULL[n]
    if f[0] == "at":
        p = [LET.index(t) for t in f[2]]
        if f[1] == "R": return sum(1 << i for i, (R, Q, v) in enumerate(W[n]) if R[v[p[0]] * n + v[p[1]]])
        return sum(1 << i for i, (R, Q, v) in enumerate(W[n]) if Q[v[p[0]]])
    if f[0] == "not": return F ^ val(f[1], n)
    if f[0] in ("all", "ex"):
        v = val(f[2], n)
        if n == 1: return v
        h0, h1, s = half(2, f[1], 0), half(2, f[1], 1), shift(2, f[1])
        lo, hi = v & h0, (v & h1) >> s
        r = lo & hi if f[0] == "all" else lo | hi
        return r | (r << s)
    a, b = val(f[1], n), val(f[2], n)
    return {"and": a & b, "or": a | b, "imp": (F ^ a) | b, "iff": F ^ a ^ b}[f[0]]
def valid(f): return all(val(f, n) == FULL[n] for n in (1, 2))

A = ("not", ("all", "z", ("not", at("R", "z", "a")))); B = ("ex", "x", at("R", "x", "a"))
C, D = at("R", "a", "a"), ("and", at("R", "a", "a"), ("or", at("Q", "a"), ("not", at("Q", "a"))))
E, G = ("all", "y", ("imp", at("R", "a", "y"), at("Q", "y"))), ("not", ("ex", "y", ("and", at("R", "a", "y"), ("not", at("Q", "y")))))
PAIRS = [(A, B), (C, D), (E, G)]

# 1. the statement, propositional part: all contexts in H, C with at most two layers, by truth values
def lay(fs): return list(dict.fromkeys(fs + [("not", f) for f in fs] + [(o, f, g) for o in OPS for f in fs for g in fs]))
def tv(f, h, c):
    if f in ("H", "C"): return h if f == "H" else c
    if f[0] == "not": return not tv(f[1], h, c)
    p, q = tv(f[1], h, c), tv(f[2], h, c)
    return {"and": p and q, "or": p or q, "imp": (not p) or q, "iff": p == q}[f[0]]
def hh(f): return f == "H" or (f != "C" and any(hh(g) for g in f[1:]))
L2 = [f for f in lay(lay(["H", "C"])) if hh(f)]
J(len(L2) == 1471 and all((a != b) or tv(f, a, c) == tv(f, b, c) for f in L2 for a in (0, 1) for b in (0, 1) for c in (0, 1)),
  f"propositional statement (as an implication) by truth tables for all {len(L2)} contexts in H, C of depth <= 2; the count agrees with K04")

# 2. the statement with quantifiers, contexts written freely (clashes included), then sorted by p. 63 r21
a0 = [at(P, t) for P in "HQ" for t in "axy"]
quant = lambda fs: [(q, x, f) for q in ("all", "ex") for x in "xy" for f in fs]
l1 = lay(a0) + quant(a0)
l2 = quant(l1) + [("not", f) for f in l1] + [(o, f, g) for o in OPS for f in l1 for g in a0]
l3 = quant(l2)
ctx = [K for K in dict.fromkeys(l1 + l2 + l3) if hasH(K)]
good = bad = clash = 0
for K in ctx:
    for X, Y in PAIRS:
        F, T = plug(K, X), plug(K, Y)
        if formula(F) and formula(T):
            good += 1; bad += not valid(("iff", F, T))
        elif formula(F) != formula(T): clash += not valid(("iff", F, T))
J(all(valid(("iff", X, Y)) for X, Y in PAIRS) and good > 1000 and bad == 0,
  f"K[A] ~ K[B] holds in all structures of 1 and 2 things: {good} cases (contexts to depth 3, 3 pairs A, B), {bad} failures")
J(clash > 0, f"the hypothesis on formulas is needed: {clash} contexts where one side is no formula and the equivalence fails")

r = random.Random(7)
def rnd(d, free, b):
    if d == 0 or r.random() < .08: return at(r.choice("HHQ"), r.choice(free))
    k = r.choice(("not",) + OPS + ("all", "ex") * 2)
    if k == "not": return (k, rnd(d - 1, free, b))
    if k in ("all", "ex"):
        x = r.choice("xyz"); return (k, x, rnd(d - 1, free + [x] * 2, b))
    return (k, rnd(d - 1, free, b), rnd(max(0, d - r.choice((1, 2, 3))), free, b))
n = bad = 0; deep = 0
for _ in range(60000):
    K = rnd(7, ["a"], 0)
    if not hasH(K) or signs(K) < 6: continue
    X, Y = r.choice(PAIRS); F, T = plug(K, X), plug(K, Y)
    if formula(F) and formula(T): n += 1; deep = max(deep, signs(K)); bad += not valid(("iff", F, T))
    if n == 1500: break
J(n >= 300 and bad == 0, f"the same for {n} random contexts with 6 to {deep} signs, {bad} failures")

# 3. steps 7 and 8, the first part: K[X] a formula => x not in X, K1(n)[X] a formula without x, equal to the body with n for x
tot = off = 0; ok = True
for K in ctx:
    if K[0] not in ("all", "ex"): continue
    x = K[1]; K1 = ren(K[2], x, "n")
    for X in {p for q in PAIRS for p in q}:
        S = plug(K, X); g = plug(K1, X)
        if formula(S):
            tot += 1
            ok &= not occurs(X, x) and formula(g) and not occurs(g, x) and g == ren(S[2], x, "n") and signs(K1) == signs(K) - 1
            ok &= ren(g, "n", x) == S[2] and not occurs(S, "n")      # the schema gives exactly the body back; n not in the side member
        else: off += occurs(g, x)
J(ok and tot > 1000 and off > 0, f"steps 7, 8: all claims on F1, G1 and the conditions of both schemata hold in {tot} cases; x stands in K1(n)[X] in {off} cases, none with K[X] a formula")

# 4. links of steps 2-6, each from exactly the lines it uses, by truth tables over F1 G1 F2 G2
def follows(prem, con): return all(con(*v) for v in itertools.product((False, True), repeat=4) if all(p(*v) for p in prem))
p1, p2 = (lambda f, g, h, k: f == g), (lambda f, g, h, k: h == k)
links = [([p1], lambda f, g, h, k: (not f) == (not g)), ([p1], lambda f, g, h, k: (f and h) == (g and h)), ([], lambda f, g, h, k: (g and h) == (h and g)),
         ([p2], lambda f, g, h, k: (h and g) == (k and g)), ([p1], lambda f, g, h, k: (f or h) == (g or h)), ([p2], lambda f, g, h, k: (h or g) == (k or g)),
         ([], lambda f, g, h, k: ((not f) or h) == (h if f else True)), ([p1, p2], lambda f, g, h, k: ((not f) or h) == ((not g) or k)),
         ([p1, p2], lambda f, g, h, k: (f == h) == (g == k))]
J(all(follows(*l) for l in links) and not follows([p1], links[3][1]) and not follows([p1], links[5][1]),
  "steps 2-6: every link follows from its premises; the third links of steps 3, 4 need F2 ~ G2 (the induction hypothesis for K2), not F1 ~ G1 alone")

# 5. semantic control of the lines of steps 7, 8 for the closed pair of sample formulas
tot = 0; ok = True
for K in ctx[:]:
    if K[0] not in ("all", "ex"): continue
    for X, Y in PAIRS:
        S, T = plug(K, X), plug(K, Y)
        if not (formula(S) and formula(T)): continue
        K1 = ren(K[2], K[1], "n"); f, g = plug(K1, X), plug(K1, Y); tot += 1
        ls = [("iff", f, g), ("imp", S, f), ("imp", S, g), ("imp", T, f), ("imp", S, T), ("imp", T, S)] if K[0] == "all" else \
             [("iff", f, g), ("imp", g, T), ("imp", f, T), ("imp", g, S), ("imp", S, T), ("imp", T, S)]
        ok &= all(valid(l) for l in ls)
J(ok and tot > 1000, f"steps 7, 8: every displayed line holds in domains of 1 and 2 in {tot} cases")

# 6. condition 3
im = ("imp", ("iff", at("Q", "a"), at("R", "a", "a")), ("iff", ("all", "x", at("Q", "x")), ("all", "x", at("R", "x", "x"))))
J(val(im, 1) == FULL[1] and val(im, 2) != FULL[2], "condition 3: as an implication it holds for 1 thing and fails for 2")

# 7. the assertion of K02 compares a table entry with itself: it is true of any table whatever
junk = [tuple(r.random() for _ in range(4)) for _ in range(200)]
J(all(t[2*x+u] == t[2*y+v] for t in junk for x, y, u, v in itertools.product((0, 1), repeat=4) if x == y and u == v),
  "K02's assertion is also true of 200 tables of random numbers: it cannot fail")
print(f"{cnt[1]} of {cnt[0]} pass")
