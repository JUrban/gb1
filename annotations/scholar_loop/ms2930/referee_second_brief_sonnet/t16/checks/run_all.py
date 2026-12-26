"""Referee's own checks; no code of the first reader is used.  Free letters a b c e, bound x y z.
Atoms ('P'|'R'|'C'|'H', args); ('not',f); ('and'|'or'|'imp'|'iff',f,g); ('all'|'ex',x,f).
A formula's value is an int bitmask over all interpretations of P, R, C on a domain of n things."""
import itertools, random

FREE, BOUND, BIN, Q = ("a", "b"), ("x", "y"), ("and", "or", "imp", "iff"), ("all", "ex")
no = 0
def J(ok, text):
    global no; no += 1; print(f"J{no:02d} {'PASS' if ok else 'FAIL'} {text}", flush=True)

def formula(f, over=frozenset()):
    if f[0] in Q: return f[1] not in over and formula(f[2], over | {f[1]})
    if f[0] == "not" or f[0] in BIN: return all(formula(g, over) for g in f[1:])
    return all(t in over for t in f[1] if t in "xyzuv")

def sub(f, m):                      # individual letters by the map m, simultaneously; m's keys are not rebound
    if f[0] in Q: return (f[0], f[1], sub(f[2], {k: v for k, v in m.items() if k != f[1]}))
    if f[0] == "not" or f[0] in BIN: return (f[0],) + tuple(sub(g, m) for g in f[1:])
    return (f[0], tuple(m.get(t, t) for t in f[1]))

def place(k, X, params):
    if k[0] == "H": return sub(X, dict(zip(params, k[1])))
    if k[0] in Q: return (k[0], k[1], place(k[2], X, params))
    if k[0] == "not" or k[0] in BIN: return (k[0],) + tuple(place(g, X, params) for g in k[1:])
    return k

def hasH(k):
    if k[0] == "H": return True
    return any(hasH(g) for g in k[1:] if isinstance(g, tuple) and g and isinstance(g[0], str) and g[0] in BIN + Q + ("not", "H", "P", "R", "C"))

class Dom:
    def __init__(s, n):
        s.n = n
        s.I = list(itertools.product(range(2), range(2 ** n), range(2 ** (n * n))))   # C, P, R
        s.all = (1 << len(s.I)) - 1; s.memo = {}
        m = lambda test: sum(1 << i for i, v in enumerate(s.I) if test(v))
        s.C = m(lambda v: v[0]); s.P = [m(lambda v: v[1] >> d & 1) for d in range(n)]
        s.R = {(d, e): m(lambda v: v[2] >> (d * n + e) & 1) for d in range(n) for e in range(n)}
    def ev(s, f, env):
        k = f[0]
        if k == "C": return s.C
        if k == "P": return s.P[env[f[1][0]]]
        if k == "R": return s.R[env[f[1][0]], env[f[1][1]]]
        if k == "not": return s.all ^ s.ev(f[1], env)
        if k in Q:
            r = s.all if k == "all" else 0
            for d in range(s.n):
                v = s.ev(f[2], {**env, f[1]: d}); r = r & v if k == "all" else r | v
            return r
        p, q = s.ev(f[1], env), s.ev(f[2], env)
        if k == "and": return p & q
        if k == "or": return p | q
        if k == "imp": return (s.all ^ p) | q
        return s.all ^ (p ^ q)
    def valid(s, f, letters=("a", "b", "c", "e")):
        return all(s.ev(f, dict(zip(letters, v))) == s.all for v in itertools.product(range(s.n), repeat=len(letters)))

D = [Dom(1), Dom(2), Dom(3)]
P = lambda t: ("P", (t,)); R = lambda s, t: ("R", (s, t)); C = ("C", ())
T = ("or", C, ("not", C))
PAIRS = [  # (A(c), B(c)), logically equivalent
    (P("c"), ("not", ("not", P("c")))),
    (P("c"), ("and", P("c"), T)),
    (("ex", "y", R("y", "c")), ("ex", "z", R("z", "c"))),
    (("all", "z", R("c", "z")), ("not", ("ex", "z", ("not", R("c", "z"))))),
    (T, ("imp", P("c"), P("c"))),
    (("ex", "y", R("y", "c")), ("ex", "x", R("x", "c"))),
    (R("c", "b"), ("and", R("c", "b"), R("c", "b"))),
    (("all", "z", P("z")), ("not", ("ex", "y", ("not", P("y"))))),
]
J(all(d.valid(("iff", A, B)) for d in D for A, B in PAIRS), f"the {len(PAIRS)} test pairs are equivalent on 1, 2, 3 things")

memo = {}
def contexts(size, scope):
    """every context with exactly `size` logical signs under the bound letters `scope`"""
    key = (size, scope)
    if key not in memo:
        letters = FREE + scope
        if size == 0:
            out = [("H", (t,)) for t in letters] + [P(t) for t in letters] + [C]
        else:
            out = [("not", f) for f in contexts(size - 1, scope)]
            for i in range(size):
                out += [(o, f, g) for o in BIN for f in contexts(i, scope) for g in contexts(size - 1 - i, scope)]
            out += [(q, x, f) for q in Q for x in BOUND if x not in scope
                    for f in contexts(size - 1, tuple(sorted(scope + (x,))))]
        memo[key] = out
    return memo[key]

cs = [k for s in range(3) for k in contexts(s, ()) if hasH(k)]
def run(cs, doms):
    done = skipped = 0; bad = None
    for A, B in PAIRS:
        for k in cs:
            F, G = place(k, A, ("c",)), place(k, B, ("c",))
            if not (formula(F) and formula(G)): skipped += 1; continue
            done += 1
            if bad is None and not all(d.valid(("iff", F, G), FREE) for d in doms): bad = (k, A, B)
    return done, skipped, bad
done, sk, bad = run(cs, D[:2])
J(bad is None, f"statement, complete: all {len(cs)} contexts with <=2 signs x {len(PAIRS)} pairs, {done} formula pairs equivalent on 1 and 2 things ({sk} not formulas, left out) {bad or ''}")

def rand(r, size, scope):
    if size == 0: return r.choice(contexts(0, scope)[:len(FREE + scope)] * 3 + contexts(0, scope))
    k = r.choice(("not",) + BIN + Q * 3)
    free = tuple(x for x in BOUND if x not in scope)
    if k in Q and free:
        x = r.choice(free); return (k, x, rand(r, size - 1, tuple(sorted(scope + (x,)))))
    if k == "not" or k in Q: return ("not", rand(r, size - 1, scope))
    i = r.randrange(size); return (k, rand(r, i, scope), rand(r, size - 1 - i, scope))
r = random.Random(16); deep = []
while len(deep) < 700:
    k = rand(r, r.randint(3, 7), ())
    if hasH(k): deep.append(k)
done, sk, bad = run(deep, D[:2])
J(bad is None, f"statement, sample: {len(deep)} random contexts of 3 to 7 signs, {done} formula pairs, 1 and 2 things {bad or ''}")

# lemma step 7 leans on without saying it: taking the body and putting a new letter e for x commutes with filling H
tot = 0; ok = True
for A, B in PAIRS:
    for k in cs + deep:
        if k[0] not in Q: continue
        F = place(k, A, ("c",))
        if not formula(F): continue
        body = sub(k[2], {k[1]: "e"}); F1 = place(body, A, ("c",)); tot += 1
        ok &= formula(F1) and F1 == sub(F[2], {k[1]: "e"}) and sub(F1, {"e": k[1]}) == F[2]
J(ok and tot > 0, f"step 7: K1(e)[A] is a formula and (x)K1(e)[A](x) is K[A] again, {tot} cases")

# the quantifier rule of steps 7, 8 on the finite domains: from F(e)~G(e) valid to (x)F~(x)G and (Ex)F~(Ex)G
tot = 0; ok = True
for A, B in PAIRS:
    for body in contexts(1, ("x",)):
        k = sub(body, {"x": "e"}); F, G = place(k, A, ("c",)), place(k, B, ("c",))
        if not (hasH(k) and formula(F) and formula(G)): continue
        for q in Q:
            QF, QG = (q, "x", sub(F, {"e": "x"})), (q, "x", sub(G, {"e": "x"}))
            if not (formula(QF) and formula(QG)): continue
            tot += 1
            ok &= D[1].valid(("iff", F, G), ("a", "b", "e")) and D[1].valid(("iff", QF, QG), FREE)
J(ok and tot > 0, f"steps 7, 8: conclusion valid on 2 things in {tot} instances")

# steps 3-6: each line of the chain follows propositionally from the members' equivalences alone
def taut(fn, n): return all(fn(*v) for v in itertools.product((0, 1), repeat=n))
imp = lambda p, q: int(not p or q); iff = lambda p, q: int(p == q)
ok = True
for op in (min, max):
    ok &= taut(lambda F1, G1, F2: imp(iff(F1, G1), iff(op(F1, F2), op(G1, F2))), 3)
    ok &= taut(lambda F2, G2, G1: imp(iff(F2, G2), iff(op(F2, G1), op(G2, G1))), 3)
    ok &= taut(lambda F, G: iff(op(F, G), op(G, F)), 2)
ok &= taut(lambda p, q: iff(imp(p, q), max(1 - p, q)), 2) and taut(lambda p, q: iff(iff(p, q), min(imp(p, q), imp(q, p))), 2)
J(bool(ok), "steps 3 to 6: every link of the chains is an identical formula")

# condition 2 and condition 3 of answer.md
F = ("all", "x", ("ex", "y", R("y", "x"))); G = ("all", "x", ("ex", "x", R("x", "x")))
J(D[1].valid(("iff", ("ex", "y", R("y", "a")), ("ex", "x", R("x", "a"))), ("a",)) and not D[1].valid(("iff", F, G), ()) and not formula(G),
  "condition 2: the bare string fails on 2 things and is no formula")
L = ("imp", ("iff", P("a"), C), ("iff", ("all", "x", P("x")), ("all", "x", C)))
J(D[0].valid(L, ("a",)) and not D[1].valid(L, ("a",)), "condition 3: the implication behind a quantifier fails on 2 things, not on 1")

# K02, K03 of the first reader: their assertions hold for any data, so they cannot fail
same = all(2 * x + u == 2 * y + v for x, y, u, v in itertools.product((0, 1), repeat=4) if x == y and u == v)
four = {(0, 0), (1, 1), (0, 1), (1, 0)} == set(itertools.product((0, 1), repeat=2))
J(same and four, "K02 compares t[i] with t[i]; K03's four functions are all functions of one bit: neither can fail")
