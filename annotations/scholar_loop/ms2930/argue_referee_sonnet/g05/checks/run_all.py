"""Referee checks for g05, written without the first reader's code.
An arrangement is a dict letter -> rational position; only the order and ties matter."""
import itertools, random
from fractions import Fraction as Q

def spots(s):
    v = sorted(set(s.values()))
    if not v: return [Q(0)]
    return [v[0] - 1] + v + [(a + b) / 2 for a, b in zip(v, v[1:])] + [v[-1] + 1]
def val(f, s, dom=None):
    o = f[0]
    if o == "R": return s[f[1]] < s[f[2]]
    if o == "n": return not val(f[1], s, dom)
    if o == "&": return val(f[1], s, dom) and val(f[2], s, dom)
    if o == "v": return val(f[1], s, dom) or val(f[2], s, dom)
    if o == ">": return not val(f[1], s, dom) or val(f[2], s, dom)
    if o == "=": return val(f[1], s, dom) == val(f[2], s, dom)
    g = all if o == "A" else any
    return g(val(f[2], {**s, f[1]: p}, dom) for p in (spots(s) if dom is None else dom))
def free(f):
    if f[0] in ("T", "B"): return set()
    if f[0] == "R": return {f[1], f[2]}
    if f[0] in "AE": return free(f[2]) - {f[1]}
    return set().union(*[free(g) for g in f[1:]])
def sub(f, a, b):
    if f[0] == "R": return ("R",) + tuple(b if x == a else x for x in f[1:])
    if f[0] in "AE": return f if f[1] == a else (f[0], f[1], sub(f[2], a, b))
    return (f[0],) + tuple(sub(g, a, b) for g in f[1:])
def arrs(L):
    out = [{}]
    for c in L: out = [{**s, c: p} for s in out for p in spots(s)]
    return out
CACHE = {}
def ar(V):
    k = tuple(sorted(V))
    if k not in CACHE: CACHE[k] = arrs(k)
    return CACHE[k]
def true(f): return all(val(f, s) for s in ar(free(f)))
def rnd(g, d, vs, q=0):
    if d == 0 or g.random() < .15: return ("R", g.choice(vs), g.choice(vs))
    if q < 3 and g.random() < .45:
        x = "xyz"[q]; return (g.choice("AE"), x, rnd(g, d - 1, vs + [x], q + 1))
    o = g.choice("n&v>=")
    return (o,) + tuple(rnd(g, d - 1, vs, q) for _ in range(1 if o == "n" else 2))

R = lambda a, b: ("R", a, b)
IRR = ("A", "x", ("n", R("x", "x")))
TR = ("A", "x", ("A", "y", ("A", "z", (">", ("&", R("x", "y"), R("y", "z")), R("x", "z")))))
SER = ("A", "x", ("E", "y", R("x", "y")))
CON = ("E", "x", ("A", "y", ("n", R("x", "y"))))
F = (">", ("&", IRR, TR), CON)

def J01():
    r = [val(f, {}) for f in (IRR, TR, SER, CON, F)]
    return r == [True, True, True, False, False], "irr, trans, serial true; consequent and F false (own evaluator over rational positions)"
def qe(f):
    o = f[0]
    if o in ("R", "T", "B"): return f
    if o == "A": return ("n", qe(("E", f[1], ("n", f[2]))))
    if o == "E":
        x, body = f[1], qe(f[2]); ws = sorted(free(body) - {x})
        def at(g, z, eps):
            k = g[0]
            if k in ("T", "B"): return g
            if k == "R":
                p, q = g[1], g[2]
                if p == x and q == x: return ("B",)
                if p == x: return ("T",) if z is None else R(z, q)
                if q == x: return ("B",) if z is None else (("n", R(z, p)) if eps else R(p, z))
                return g
            return (k,) + tuple(at(h, z, eps) for h in g[1:])
        out = at(body, None, False)
        for z in ws:
            out = ("v", out, ("v", at(body, z, False), at(body, z, True)))
        return out
    return (o,) + tuple(qe(g) for g in f[1:])
def ev(f, s):
    if f[0] == "T": return True
    if f[0] == "B": return False
    if f[0] == "R": return s[f[1]] < s[f[2]]
    if f[0] == "n": return not ev(f[1], s)
    a, b = ev(f[1], s), ev(f[2], s)
    return {"&": a and b, "v": a or b, ">": (not a) or b, "=": a == b}[f[0]]
def J02():
    g = random.Random(11); n = 0
    for _ in range(400):
        f = rnd(g, 3, ["a", "b"])
        h = qe(f)
        for s in ar("ab"):
            n += 1
            if val(f, s) != ev(h, s): return False, str(f)
    return True, f"arrangement value = result of an independent quantifier elimination (virtual substitution) for dense order, {n} cases"
def J03():
    n = 0
    for k in range(6):
        L = "abcde"[:k]
        for s in arrs(L):
            key = lambda t, V: tuple(tuple((t[x] > t[y]) - (t[x] < t[y]) for y in V) for x in V)
            for r in range(k + 1):
                for V in itertools.combinations(L, r):
                    W = V + ("n",); n += 1
                    big = {key({**s, "n": p}, W) for p in spots(s)}
                    small = {key({**{v: s[v] for v in V}, "n": p}, W) for p in spots({v: s[v] for v in V})}
                    if big != small: return False, str((s, V))
    return True, f"lemma S7 exhaustive up to 5 old letters, {n} cases"
def J04():
    g = random.Random(12); n = 0
    for _ in range(300):
        A = rnd(g, 3, ["a", "b"]); Au = ("A", "u", sub(A, "a", "u")); Eu = ("E", "u", sub(A, "a", "u"))
        n += 1
        if not (true((">", Au, A)) and true((">", A, Eu))): return False, str(A)
    return True, f"both initial quantifier formulas true, {n} random A(a)"
def J05():
    g = random.Random(13); hit = [0, 0, 0]
    for _ in range(3000):
        P, B = rnd(g, 2, ["b", "c"]), rnd(g, 2, ["a", "b"]); Bu = sub(B, "a", "u")
        if true((">", P, B)):
            hit[0] += 1
            if not true((">", P, ("A", "u", Bu))): return False, "all"
        if true((">", B, P)):
            hit[1] += 1
            if not true((">", ("E", "u", Bu), P)): return False, "ex"
        C = rnd(g, 2, ["a", "b"])
        if true(C) and true((">", C, P)):
            hit[2] += 1
            if not true(P): return False, "mp"
    bad = true((">", R("a", "b"), R("a", "b"))) and not true((">", R("a", "b"), ("A", "u", R("u", "b"))))
    return min(hit) > 10 and bad, f"schemas and detachment preserve truth (premises held {hit}); without the eigenvariable condition they do not"
def J06():
    X = R("a", "c")
    before = (">", X, R("a", "c")); after = (">", X, R("b", "c"))
    return true(before) and not true(after), "S12 as argued: A = X->R(a,c) with X:=R(a,c) is true everywhere, but A[b/a] with the same X is not; S9 alone does not give the step"
def J07():
    g = random.Random(14); n = 0
    for _ in range(3000):
        X = rnd(g, 2, ["a", "c"]); A = (">", X, rnd(g, 2, ["a", "c"]))
        X2 = sub(X, "a", "d"); A2 = (">", X2, A[2])
        if true(A2):
            n += 1
            goal = (">", X2, sub(A[2], "a", "b"))
            if not true(goal) or not true(sub(goal, "d", "a")): return False, str(A)
    return n > 100, f"repair of S12: rename a in the put-in formula to d, substitute, identify d with a again ({n} cases)"

if __name__ == "__main__":
    for i in range(1, 8):
        r, w = globals()[f"J{i:02d}"](); print(f"J{i:02d} {'PASS' if r else 'FAIL'} {w}", flush=True)
