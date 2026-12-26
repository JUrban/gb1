"""The rules in force on p. 68 (summary p. 63), as exact syntactic tests, and a few helpers.  Formulas: tools/logic.py."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from logic import *

def P(s): return parse(s) if isinstance(s, str) else s
def names(f):
    """all individual letters in f, free or bound"""
    f = P(f)
    if f[0] == "pred": return set(f[2])
    if f[0] == "eq": return set(f[1:])
    if f[0] == "var": return set()
    if f[0] in ("all", "ex"): return {f[1]} | names(f[2])
    return set().union(*[names(g) for g in f[1:]])
def free(f, b=()):
    f = P(f)
    if f[0] == "pred": return {t for t in f[2] if t not in b}
    if f[0] == "eq": return {t for t in f[1:] if t not in b}
    if f[0] == "var": return set()
    if f[0] in ("all", "ex"): return free(f[2], b + (f[1],))
    return set().union(*[free(g, b) for g in f[1:]])
def put(f, a, x):
    """f with x for every free a (blind to collisions; the rules below exclude them)"""
    f = P(f)
    if f[0] == "pred": return ("pred", f[1], tuple(x if t == a else t for t in f[2]))
    if f[0] == "var": return f
    if f[0] in ("all", "ex"): return f if f[1] == a else (f[0], f[1], put(f[2], a, x))
    return (f[0],) + tuple(put(g, a, x) for g in f[1:])
def imp(f, g): return ("imp", P(f), P(g))
def iff(f, g): return ("iff", P(f), P(g))
def ax_all(f):
    """(x)F(x) -> F(t)"""
    f = P(f); return f[0] == "imp" and f[1][0] == "all" and any(put(f[1][2], f[1][1], t) == f[2] for t in free(f[2]) or {f[1][1]})
def ax_ex(f):
    """F(t) -> (Ex)F(x)"""
    f = P(f); return f[0] == "imp" and f[2][0] == "ex" and any(put(f[2][2], f[2][1], t) == f[1] for t in free(f[1]) or {f[2][1]})
def chain(p, q, c):
    p, q, c = P(p), P(q), P(c); return p[2] == q[1] and c == ("imp", p[1], q[2])
def s_all(p, a, x, c):
    """F -> G(a) / F -> (x)G(x); a not in F, x not in G(a).
    First version: x nowhere in the premise.  Too strict: in p. 68 r19 and p. 69 r15-r17, r25 the member that is not
    bound carries a bound x of its own, which p. 63 allows (its condition is on a only) and which causes no collision."""
    p = P(p); return a not in free(p[1]) and x not in names(p[2]) and P(c) == ("imp", p[1], ("all", x, put(p[2], a, x)))
def s_ex(p, a, x, c):
    """G(a) -> F / (Ex)G(x) -> F; a not in F, x not in G(a)"""
    p = P(p); return a not in free(p[2]) and x not in names(p[1]) and P(c) == ("imp", ("ex", x, put(p[1], a, x)), p[2])
def gen(p, a, x, c):
    """G(a) / (x)G(x) (p. 67)"""
    p = P(p); return x not in names(p) and P(c) == ("all", x, put(p, a, x))
def bind(p, q, a, x, c, op="imp"):
    """derived rule of p. 69: F(a) -> G(a) / (Qx)F(x) -> (Qx)G(x), carried out through its two steps"""
    p = P(p); f, g = p[1], p[2]
    if x in names(p): return False      # the condition of p. 69 r26
    F = (q, x, put(f, a, x)); G = (q, x, put(g, a, x))
    if op == "iff":
        return P(c) == ("iff", F, G) and bind(("imp", f, g), q, a, x, ("imp", F, G)) and bind(("imp", g, f), q, a, x, ("imp", G, F))
    if q == "all":
        r = ("imp", F, f); m = ("imp", F, g)
        ok = ax_all(r) and chain(r, ("imp", f, g), m) and s_all(m, a, x, ("imp", F, G))
    else:
        r = ("imp", g, G); m = ("imp", f, G)
        ok = ax_ex(r) and chain(("imp", f, g), r, m) and s_ex(m, a, x, ("imp", F, G))
    return ok and P(c) == ("imp", F, G)
def dual(f):
    """his remark: exchange the sides of the implication, (x) for (Ex) and conversely"""
    f = P(f)
    if f[0] == "imp": return ("imp", dual(f[2]), dual(f[1]))
    if f[0] in ("all", "ex"): return ({"all": "ex", "ex": "all"}[f[0]], f[1], dual(f[2]))
    return f
def swapAB(f):
    f = P(f)
    if f[0] == "pred": return ("pred", {"A": "B", "B": "A"}.get(f[1], f[1]), f[2])
    if f[0] in ("all", "ex"): return (f[0], f[1], swapAB(f[2]))
    return (f[0],) + tuple(swapAB(g) for g in f[1:])
def formulas(letters, depth, ops=("and", "or", "imp", "iff")):
    fs = [("var", v) for v in letters]
    for _ in range(depth):
        fs = list(dict.fromkeys(fs + [("not", f) for f in fs] + [(o, f, g) for o in ops for f in fs for g in fs]))
    return fs
