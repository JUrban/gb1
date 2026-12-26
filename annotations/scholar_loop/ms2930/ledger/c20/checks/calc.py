"""Helpers: a syntactic checker for his predicate calculus (p. 63, 79), expansion over k things, deletion of arguments."""
import itertools, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from logic import parse, taut, holds, show

P = lambda s: parse(s) if isinstance(s, str) else s

def free(f, b=()):
    k = f[0]
    if k == "var": return set()
    if k == "pred": return {x for x in f[2] if x not in b}
    if k == "eq": return {x for x in f[1:] if x not in b}
    if k in ("all", "ex"): return free(f[2], b + (f[1],))
    return set().union(*[free(x, b) for x in f[1:]])

def sub(f, m, b=()):
    """Simultaneous replacement of free individual variables; refuses capture."""
    def t(x):
        if x in b or x not in m: return x
        if m[x] in b: raise ValueError("capture")
        return m[x]
    k = f[0]
    if k == "var": return f
    if k == "pred": return ("pred", f[1], tuple(t(x) for x in f[2]))
    if k == "eq": return ("eq", t(f[1]), t(f[2]))
    if k in ("all", "ex"): return (k, f[1], sub(f[2], m, b + (f[1],)))
    return (k,) + tuple(sub(x, m, b) for x in f[1:])

def canon(f, m=None, n=0):
    """Rename bound variables by depth, so that equality is equality up to renaming."""
    m = m or {}; k = f[0]
    if k == "var": return f
    if k == "pred": return ("pred", f[1], tuple(m.get(x, x) for x in f[2]))
    if k == "eq": return ("eq", m.get(f[1], f[1]), m.get(f[2], f[2]))
    if k in ("all", "ex"): return (k, f"#{n}", canon(f[2], {**m, f[1]: f"#{n}"}, n + 1))
    return (k,) + tuple(canon(x, m, n) for x in f[1:])

same = lambda f, g: canon(P(f)) == canon(P(g))

def prop(f, names):
    """Skeleton in the propositional calculus: every prime or quantified part becomes a variable."""
    if f[0] in ("var", "pred", "eq", "all", "ex"):
        return ("var", names.setdefault(canon(f), f"p{len(names)}"))
    return (f[0],) + tuple(prop(x, names) for x in f[1:])

def pc(prems, c):
    """c follows from the premises by the propositional calculus alone."""
    n = {}; g = prop(P(c), n)
    for p in prems: g = ("imp", prop(P(p), n), g)
    return taut(g)

def ax_all(f, t):
    f = P(f); return f[0] == "imp" and f[1][0] == "all" and canon(sub(f[1][2], {f[1][1]: t})) == canon(f[2])

def ax_ex(f, t):
    f = P(f); return f[0] == "imp" and f[2][0] == "ex" and canon(sub(f[2][2], {f[2][1]: t})) == canon(f[1])

def bind_ex(prem, a, concl):
    """B(a) -> A  gives  (Ex)B(x) -> A,  a not free in the conclusion."""
    p, c = P(prem), P(concl)
    return (p[0] == c[0] == "imp" and c[1][0] == "ex" and a not in free(c)
            and canon(sub(c[1][2], {c[1][1]: a})) == canon(p[1]) and canon(p[2]) == canon(c[2]))

def expand(f, k, m=None, depth=99):
    """(x) -> conjunction, (Ex) -> disjunction over e1..ek; depth: how many signs deep."""
    m = m or {}; t = f[0]
    if t in ("var",): return f
    if t == "pred": return ("pred", f[1], tuple(m.get(x, x) for x in f[2]))
    if t in ("all", "ex"):
        if depth == 0: return (t, f[1], expand(f[2], k, {a: b for a, b in m.items() if a != f[1]}, 0))
        parts = [expand(f[2], k, {**m, f[1]: f"e{i}"}, depth - 1) for i in range(1, k + 1)]
        r = parts[0]
        for q in parts[1:]: r = ("and" if t == "all" else "or", r, q)
        return r
    return (t,) + tuple(expand(x, k, m, depth) for x in f[1:])

def index(f):
    """A(e1,e2) -> A12"""
    if f[0] == "pred": return ("var", f[1] + "".join(x[1:] for x in f[2]))
    if f[0] == "var": return f
    return (f[0],) + tuple(index(x) for x in f[1:])

def images(f, k):
    """All propositional images over k things, one for each choice of the free variables."""
    f = P(f); fr = sorted(free(f))
    return [index(expand(f, k, dict(zip(fr, c)))) for c in itertools.product([f"e{i}" for i in range(1, k + 1)], repeat=len(fr))]

ident = lambda f, k: all(taut(g) for g in images(f, k))

def delete(f):
    """p. 81: drop signs and arguments; letters with different numbers of places stay different."""
    f = P(f); k = f[0]
    if k == "var": return ("var", f[1] + "_0")
    if k == "pred": return ("var", f"{f[1]}_{len(f[2])}")
    if k in ("all", "ex"): return delete(f[2])
    return (k,) + tuple(delete(x) for x in f[1:])
