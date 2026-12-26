"""Checker for derivations in the calculus of p. 63, and the builder that turns the induction of answer.md into a
derivation.  A context is a formula with the place-holder H (propositional: the letter H; else H(t1,..,tn)).
Free letters: a, b, c, a1, a2, ..; bound letters: x, y, z, u, v, w (with digits).  The checker does not use the builder."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import logic
P = logic.parse
BIN = ("and", "or", "imp", "iff"); Q = ("all", "ex")
isbound = lambda t: t[0] in "xyzuvw"

# ---- the only identical formulas used -----------------------------------------------------------------------------
S = {
 "case &":  "(A <-> B) -> ((A & C) <-> (B & C))",       # p. 71 r09
 "case v":  "(A <-> B) -> ((A | C) <-> (B | C))",       # p. 71 r10
 "case ~":  "(A <-> B) -> (~A <-> ~B)",                 # p. 71 r11
 "comm &":  "(A & B) <-> (B & A)", "comm v": "(A | B) <-> (B | A)",
 "imp":     "(A -> B) <-> (~A | B)",                    # p. 65 r11
 "iff":     "(A <-> B) <-> ((A -> B) & (B -> A))",      # p. 65 r13
 "refl":    "A <-> A", "sym": "(A <-> B) -> (B <-> A)", # p. 71 r04
 "trans":   "(A <-> B) -> ((B <-> C) -> (A <-> C))",    # p. 66 r06
 "chain":   "(A -> B) -> ((B -> C) -> (A -> C))",       # p. 66 r05
 "split":   "(A <-> B) -> (A -> B)", "join": "(A -> B) -> ((B -> A) -> (A <-> B))"}
SCH = {k: P(v) for k, v in S.items()}

def match(p, f, b):
    if p[0] == "var": return b.setdefault(p[1], f) == f
    return p[0] == f[0] and all(match(x, y, b) for x, y in zip(p[1:], f[1:]))
def fill(p, b):
    return b[p[1]] if p[0] == "var" else (p[0],) + tuple(fill(q, b) for q in p[1:])

def put(f, m):
    """replace individual letters of atoms by the map m (free and bound letters are different letters)"""
    if f[0] == "var": return f
    if f[0] == "pred": return ("pred", f[1], tuple(m.get(t, t) for t in f[2]))
    if f[0] in Q: return (f[0], f[1], put(f[2], {k: v for k, v in m.items() if k != f[1]}))
    return (f[0],) + tuple(put(g, m) for g in f[1:])
def letters(f):
    if f[0] == "var": return set()
    if f[0] == "pred": return set(f[2])
    if f[0] in Q: return {f[1]} | letters(f[2])
    return set().union(*map(letters, f[1:]))
def is_formula(f, over=()):
    """p. 63 r17-r21: (x)F(x) only if x is not in F(a); a bound letter stands only behind its sign"""
    if f[0] == "var": return True
    if f[0] == "pred": return all(t in over for t in f[2] if isbound(t))
    if f[0] in Q: return isbound(f[1]) and f[1] not in over and is_formula(f[2], over + (f[1],))
    return all(is_formula(g, over) for g in f[1:])

def check(lines, given, goal):
    """every line: (formula, reason).  given = the theorem A ~ B.  Returns True or a string naming the fault."""
    for n, (f, r) in enumerate(lines):
        g = lambda i: lines[i][0] if 0 <= i < n else None
        k = r[0]; ok = False
        if not is_formula(f): return f"line {n}: not a formula"
        if k == "given": ok = f == given
        elif k == "id": ok = match(SCH[r[1]], f, {})
        elif k == "mp": ok = g(r[1]) is not None and g(r[2]) == ("imp", g(r[1]), f)
        elif k == "ax":                                 # (x)F(x) -> F(a),  F(a) -> (Ex)F(x)
            if f[0] == "imp":
                q, i = (f[1], f[2]) if r[1] == "all" else (f[2], f[1])
                ok = q[0] == r[1] and not isbound(r[2]) and put(q[2], {q[1]: r[2]}) == i
        elif k == "rule" and g(r[2]) and g(r[2])[0] == "imp":  # the two schemata, r = rule, sign, line, a, x
            _, l, h = g(r[2]); a, x = r[3], r[4]
            side, body = (l, h) if r[1] == "all" else (h, l)
            if not isbound(a) and isbound(x) and a not in letters(side) and x not in letters(body):
                c = (r[1], x, put(body, {a: x}))
                ok = f == (("imp", side, c) if r[1] == "all" else ("imp", c, side))
        elif k == "ins" and g(r[1]):                    # free letters for free letters (p. 63 r13)
            ok = not any(isbound(t) for p in r[2].items() for t in p) and f == put(g(r[1]), r[2])
        if not ok: return f"line {n}: {r} does not give it"
    return True if lines and lines[-1][0] == goal else "goal not reached"

# ---- the builder: the induction --------------------------------------------------------------------------------------
def place(ctx, X, args):
    """put X(args) for H everywhere"""
    if ctx[0] == "var": return X if ctx[1] == "H" else ctx
    if ctx[0] == "pred": return put(X, dict(zip(args, ctx[2]))) if ctx[1] == "H" else ctx
    if ctx[0] in Q: return (ctx[0], ctx[1], place(ctx[2], X, args))
    return (ctx[0],) + tuple(place(g, X, args) for g in ctx[1:])
def has(ctx):
    if ctx[0] in ("var", "pred"): return ctx[1] == "H"
    return has(ctx[2]) if ctx[0] in Q else any(has(g) for g in ctx[1:])

class Build:
    def __init__(s, A, B, args=()):
        s.A, s.B, s.args = A, B, args; s.L = []; s.idx = {}; s.fresh = 0; s.cases = set()
        s.g = s.add(("iff", A, B), ("given",))
    def add(s, f, r):
        if f not in s.idx: s.idx[f] = len(s.L); s.L.append((f, r))
        return s.idx[f]
    def f(s, i): return s.L[i][0]
    def id(s, k, **b): return s.add(fill(SCH[k], b), ("id", k))
    def mp(s, i, j): return s.add(s.f(j)[2], ("mp", i, j))
    def use(s, k, i, **b):                              # schema k = (premise -> conclusion), detached with line i
        m = dict(b); match(SCH[k][1], s.f(i), m); return s.mp(i, s.id(k, **m))
    def use2(s, k, i, j):
        m = {}; match(SCH[k][1], s.f(i), m); match(SCH[k][2][1], s.f(j), m)
        return s.mp(j, s.mp(i, s.id(k, **m)))
    def tr(s, *ii):
        r = ii[0]
        for i in ii[1:]: r = s.use2("trans", r, i)
        return r
    def sym(s, i): return s.use("sym", i)
    def pair(s, op, i, j):
        """F1~G1, F2~G2 / F1 op F2 ~ G1 op G2, op = and, or; only the page's one-sided case and commutativity"""
        c, k = ("case &", "comm &") if op == "and" else ("case v", "comm v")
        (_, F1, G1), (_, F2, G2) = s.f(i), s.f(j)
        return s.tr(s.use(c, i, C=F2), s.id(k, A=G1, B=F2), s.use(c, j, C=G1), s.id(k, A=G2, B=G1))
    def imp(s, i, j):
        (_, F1, G1), (_, F2, G2) = s.f(i), s.f(j)
        return s.tr(s.id("imp", A=F1, B=F2), s.pair("or", s.use("case ~", i), j), s.sym(s.id("imp", A=G1, B=G2)))
    def go(s, c):
        """the line S ~ T for the context c"""
        F = place(c, s.A, s.args)
        if not has(c): return s.id("refl", A=F)
        s.cases.add(c[0] if c[0] != "var" else "H")
        if c[0] == "var": return s.g
        if c[0] == "pred":
            m = dict(zip(s.args, c[2])); return s.add(put(s.f(s.g), m), ("ins", s.g, m))
        if c[0] == "not": return s.use("case ~", s.go(c[1]))
        if c[0] in ("and", "or"): return s.pair(c[0], s.go(c[1]), s.go(c[2]))
        if c[0] == "imp": return s.imp(s.go(c[1]), s.go(c[2]))
        if c[0] == "iff":
            i, j = s.go(c[1]), s.go(c[2]); (_, F1, G1), (_, F2, G2) = s.f(i), s.f(j)
            return s.tr(s.id("iff", A=F1, B=F2), s.pair("and", s.imp(i, j), s.imp(j, i)), s.sym(s.id("iff", A=G1, B=G2)))
        s.fresh += 1; a = f"a{s.fresh}"; q, x = c[0], c[1]      # quantifier: p. 69 r20-r25, for a new letter a
        i = s.go(put(c[2], {x: a})); half = []
        for e in (i, s.sym(i)):
            h = s.use("split", e); _, F1, G1 = s.f(h)
            QF, QG = (q, x, put(F1, {a: x})), (q, x, put(G1, {a: x}))
            if q == "all": m = s.use2("chain", s.add(("imp", QF, F1), ("ax", q, a)), h)
            else: m = s.use2("chain", h, s.add(("imp", G1, QG), ("ax", q, a)))
            half.append(s.add(("imp", QF, QG), ("rule", q, m, a, x)))
        return s.use2("join", *half)

def derive(ctx, A, B, args=()):
    """returns (verdict of the checker, number of lines, cases met, S, T); fresh letters a1, a2, .. must not be in ctx"""
    b = Build(A, B, args); i = b.go(ctx)
    lines = b.L if i == len(b.L) - 1 else b.L[:i + 1]
    S_, T_ = place(ctx, A, args), place(ctx, B, args)
    return check(lines, ("iff", A, B), ("iff", S_, T_)), lines, b.cases, S_, T_
