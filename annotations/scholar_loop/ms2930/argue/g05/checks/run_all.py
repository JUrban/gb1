"""Checks for g05 (p. 88 r03-r05).  An arrangement of letters is a dict letter -> place 0..m-1 (every place used).
W(f, s): value of f at arrangement s; a quantifier runs over the 2m+1 (m=0: one) ways of placing one more letter."""
import os, sys, random, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from logic import parse, valid_upto, satisfiable_upto

def norm(s):
    r = {v: i for i, v in enumerate(sorted(set(s.values())))}
    return {k: r[v] for k, v in s.items()}
def places(m): return range(2 * m + 1)              # even: a gap, odd: an occupied place
def put(s, c, p):
    d = {k: 2 * v + 1 for k, v in s.items() if k != c}; d[c] = p; return norm(d)
def ext(s, c):
    s = norm({k: v for k, v in s.items() if k != c}); m = len(set(s.values()))
    return [put(s, c, p) for p in places(m)]
def W(f, s, ext=ext):
    o = f[0]
    if o == "pred": return s[f[2][0]] < s[f[2][1]]
    if o == "not": return not W(f[1], s, ext)
    if o == "and": return W(f[1], s, ext) and W(f[2], s, ext)
    if o == "or": return W(f[1], s, ext) or W(f[2], s, ext)
    if o == "imp": return (not W(f[1], s, ext)) or W(f[2], s, ext)
    if o == "all": return all(W(f[2], t, ext) for t in ext(s, f[1]))
    if o == "ex": return any(W(f[2], t, ext) for t in ext(s, f[1]))
    raise ValueError(o)
def arrs(L):
    out = [{}]
    for c in L: out = [t for s in out for t in ext(s, c)]
    return out
key = lambda s: tuple(sorted(s.items()))
cut = lambda s, V: norm({k: v for k, v in s.items() if k in V})
def free(f):
    if f[0] == "pred": return set(f[2])
    if f[0] in ("all", "ex"): return free(f[2]) - {f[1]}
    return set().union(*[free(x) for x in f[1:]])
def ren(f, a, b):                                    # b is never bound in the formulas used here
    if f[0] == "pred": return ("pred", f[1], tuple(b if x == a else x for x in f[2]))
    if f[0] in ("all", "ex"): return f if f[1] == a else (f[0], f[1], ren(f[2], a, b))
    return (f[0],) + tuple(ren(x, a, b) for x in f[1:])
def rnd(g, d, vs, q=0):
    if d == 0: return ("pred", "R", (g.choice(vs), g.choice(vs)))
    if q < 3 and g.random() < .5:
        v = "xyz"[q]; return (g.choice(("all", "ex")), v, rnd(g, d - 1, vs + [v], q + 1))
    o = g.choice(("not", "and", "or", "imp"))
    return (o,) + tuple(rnd(g, d - 1, vs, q) for _ in range(1 if o == "not" else 2))

IRR, TR, SE = "(all x. ~R(x,x))", "(all x. all y. all z. (R(x,y) & R(y,z) -> R(x,z)))", "(all x. ex y. R(x,y))"
CON = "(ex x. all y. ~R(x,y))"; F = f"{IRR} & {TR} -> {CON}"

def K01():
    v = [W(parse(x), {}) for x in (IRR, TR, SE, CON, F)]
    return v == [True, True, True, False, False], "W: irreflexive, transitive, no last thing true; consequent and the formula F false"
def K02():
    return valid_upto(F, 3) is None and satisfiable_upto(f"{IRR} & {TR} & {SE}", 3) is None, "F true, the three formulas together unsatisfiable, in all domains of 1..3 things: no finite domain can serve"
def K03():
    n = 0
    for k in range(5):
        L = "abcd"[:k]
        for s in arrs(L):
            for r in range(k + 1):
                for V in itertools.combinations(L, r):
                    n += 1
                    if {key(cut(t, V + ("c0",))) for t in ext(s, "c0")} != {key(t) for t in ext(cut(s, V), "c0")}: return False, str(s)
    return [len(arrs("abcd"[:k])) for k in range(5)] == [1, 1, 3, 13, 75], f"placing one more letter commutes with leaving letters out: all arrangements of 0..4 letters, all sub-lists ({n})"
def K04():
    g = random.Random(4); n = 0; A = arrs("abcd")
    for _ in range(400):
        f = rnd(g, 5, ["a", "b"])
        for s in g.sample(A, 12):
            n += 1
            if W(f, s) != W(f, cut(s, free(f))): return False, str(f)
    return True, f"value depends only on the arrangement of the free letters: 400 random formulas, {n} cases"
def K05():
    g = random.Random(5); n = 0; A = [s for s in arrs("abc") if s["a"] == s["b"]]
    for _ in range(500):
        f = rnd(g, 5, ["a", "c"])
        for s in A:
            n += 1
            if W(f, s) != W(ren(f, "a", "b"), s): return False, str(f)
    return True, f"letters at the same place are interchangeable: 500 random formulas, {n} cases"
def K06():
    g = random.Random(6); n = 0
    for _ in range(500):
        f = rnd(g, 4, ["a", "b"]); q = ren(f, "a", "u")
        for s in arrs("abc"):
            n += 1
            if not W(("imp", ("all", "u", q), f), s) or not W(("imp", f, ("ex", "u", q)), s): return False, str(f)
    return True, f"(x)A(x)->A(a) and A(a)->(Ex)A(x) true at every arrangement: 500 random A with a parameter, {n} cases"
def K07():
    g = random.Random(7); hit = [0, 0, 0]; true = lambda f: all(W(f, s) for s in arrs(sorted(free(f))))
    for _ in range(2000):
        P, B = rnd(g, 2, ["b", "c"]), rnd(g, 3, ["a", "b"]); q = ("u", ren(B, "a", "u"))
        if true(("imp", P, B)):
            hit[0] += 1
            if not true(("imp", P, ("all",) + q)): return False, "all"
        if true(("imp", B, P)):
            hit[1] += 1
            if not true(("imp", ("ex",) + q, P)): return False, "ex"
        if true(B) and true(("imp", B, P)):
            hit[2] += 1
            if not true(P): return False, "mp"
    return min(hit) > 20, f"the two quantifier schemas and detachment keep 'true at every arrangement': premises held {hit} times"
def K08():
    late = lambda s, c: [t for t in ext(s, c) if t[c] == max(t.values()) or any(t[c] == t[d] for d in t if d != c)]
    f = parse("ex y. (R(a,y) & R(y,b))"); s = {"a": 0, "b": 2, "c": 1}
    bad = W(f, s, late) != W(f, cut(s, "ab"), late)
    return bad and W(f, s) == W(f, cut(s, "ab")), "if new letters may only go to used places or to the end, step S7 fails for (Ey)(a<y & y<b): every gap must be allowed"
def K09():
    d = parse("all x. all y. (R(x,y) -> ex z. (R(x,z) & R(z,y)))"); between = any(0 < z < 1 for z in range(2000))
    return W(d, {}) and not between, "density has value true, though it fails for < among the whole numbers: W is not truth in the number series"
def K10():
    I = range(13); R = lambda i, j: i < j
    return all(not R(i, i) and R(i, i + 1) for i in I) and all(R(i, l) or not (R(i, j) and R(j, l)) for i in I for j in I for l in I), "Herbrand's way: instances of the three formulas over a, fa, .., f^12 a hold together with R(f^i a, f^j a) iff i<j"
def K11():
    return valid_upto(f"({F}) <-> ~({IRR} & {TR} & {SE})", 3) is None, "F is equivalent to the negation of the three formulas together (domains of 1..3; by hand in the calculus)"

if __name__ == "__main__":
    for i in range(1, 12):
        r, w = globals()[f"K{i:02d}"](); print(f"K{i:02d} {'PASS' if r else 'FAIL'} {w}")
