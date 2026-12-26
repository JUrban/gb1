"""Helpers: renaming, propositional consequence between first-order formulas, and a complete decision of
entailment between universal formulas (Herbrand).  "=" is treated as an ordinary two-place relation, so nothing
about equality is used beyond the equality axioms that are put among the premisses."""
import itertools, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from logic import *
from logic import _signature
P = lambda s: parse(s) if isinstance(s, str) else s


def ren(f, m):
    """simultaneous substitution for free individual variables"""
    f = P(f); k = f[0]
    if k == "pred": return (k, f[1], tuple(m.get(x, x) for x in f[2]))
    if k == "eq": return (k, m.get(f[1], f[1]), m.get(f[2], f[2]))
    if k == "var": return f
    if k in ("all", "ex"): return (k, f[1], ren(f[2], {a: b for a, b in m.items() if a != f[1]}))
    return (k,) + tuple(ren(x, m) for x in f[1:])


def putpred(f, name, var, g):
    """put the formula g with the neutral variable var for the one-place predicate name"""
    f = P(f); g = P(g); k = f[0]
    if k == "pred": return ren(g, {var: f[2][0]}) if f[1] == name else f
    if k in ("eq", "var"): return f
    if k in ("all", "ex"): return (k, f[1], putpred(f[2], name, var, g))
    return (k,) + tuple(putpred(x, name, var, g) for x in f[1:])


def free(f): return _signature(P(f))[1]


def skel(f, t):
    """propositional skeleton: atoms and quantified parts become letters"""
    if f[0] in ("pred", "eq", "all", "ex", "var"):
        return ("var", t.setdefault(f, f"p{len(t)}"))
    return (f[0],) + tuple(skel(x, t) for x in f[1:])


def pfollows(prem, concl):
    t = {}; ps = [skel(P(p), t) for p in prem]; c = skel(P(concl), t)
    return not _sat_all(ps, c, len(t))


def _sat_all(ps, c, n):
    names = [f"p{i}" for i in range(n)]
    for v in itertools.product((False, True), repeat=n):
        d = dict(zip(names, v))
        if all(value(p, d) for p in ps) and not value(c, d): return d
    return None


def cnf(f, neg=False):
    k = f[0]
    if k in ("pred", "eq"): return [frozenset([(f, not neg)])]
    if k == "not": return cnf(f[1], not neg)
    if k == "imp": f = ("or", ("not", f[1]), f[2]); k = "or"
    if (k == "and") != neg: return cnf(f[1], neg) + cnf(f[2], neg)
    out = []
    for x in cnf(f[1], neg):
        for y in cnf(f[2], neg):
            z = x | y
            if not any((a, not s) in z for a, s in z): out.append(z)
    return out


def sat(clauses):
    clauses = list(set(clauses)); occ = {}
    for i, c in enumerate(clauses):
        for l in c: occ.setdefault(l, []).append(i)
    val = {}

    def setlit(l, trail):
        st = [l]
        while st:
            a, s = st.pop()
            if a in val:
                if val[a] != s: return False
                continue
            val[a] = s; trail.append(a)
            for i in occ.get((a, not s), ()):
                fr = None; n = 0
                for b, t in clauses[i]:
                    if b not in val: fr = (b, t); n += 1
                    elif val[b] == t: break
                else:
                    if n == 0: return False
                    if n == 1: st.append(fr)
        return True

    def go():
        best = None
        for c in clauses:
            n = 0; fr = None
            for b, t in c:
                if b not in val: n += 1; fr = (b, t)
                elif val[b] == t: break
            else:
                if n == 0: return False
                if best is None or n < best[0]: best = (n, fr)
        if best is None: return True
        a, s = best[1]
        for x in (s, not s):
            tr = []
            if setlit((a, x), tr) and go(): return True
            for b in tr: del val[b]
        return False
    tr = []
    for c in clauses:
        if len(c) == 0: return None
        if len(c) == 1 and not setlit(next(iter(c)), tr): return None
    return dict(val) if go() else None


def ground(axioms, consts):
    cl = []
    for ax in axioms:
        ax = P(ax); vs = sorted(free(ax))
        for t in itertools.product(consts, repeat=len(vs)): cl += cnf(ren(ax, dict(zip(vs, t))))
    return cl


def entails(axioms, concl, extra=()):
    """Do the universal closures of the axioms (and the single instances in extra) entail concl?  Complete by
    Herbrand's theorem: no function signs, the free variables of concl and extra are the only constants.
    True, or a countermodel (the true atoms)."""
    concl = P(concl); extra = [P(e) for e in extra]
    cs = sorted(free(concl).union(*[free(e) for e in extra]) | {"a"})
    cl = ground(axioms, cs) + cnf(concl, True)
    for e in extra: cl += cnf(e)
    m = sat(cl)
    return True if m is None else sorted(show(k) for k, v in m.items() if v)


# ---- the formulas of page 55, as read
NEQ3 = "~(a=b) & ~(b=c) & ~(c=a)"
AX = {
    "A": "Zw(a,b,c) -> Zw(c,b,a)",
    "B": NEQ3 + " -> (Zw(b,a,c) | Zw(c,a,b) | Zw(a,b,c) | Zw(c,b,a) | Zw(a,c,b) | Zw(b,c,a))",
    "C": NEQ3 + " -> (Zw(a,b,c) -> ~Zw(a,c,b))",
    "D": "Zw(a,b,c) -> " + NEQ3,
    "9": "~(a=b) & ~(b=c) & ~(c=d) & ~(a=c) & ~(a=d) & ~(b=d) -> (Zw(a,b,c) -> (Zw(a,b,d) | Zw(d,b,c)))",
    "B'": NEQ3 + " -> (Zw(b,a,c) | Zw(c,b,a) | Zw(a,c,b))",
    "C'": "Zw(a,b,c) -> ~Zw(a,c,b)",
    "D'": "~Zw(a,b,a)",
    "9'": "~(a=d) & ~(b=d) & ~(c=d) -> (Zw(a,b,c) -> (Zw(a,b,d) | Zw(d,b,c)))",
}
EQ = ["a=a", "a=b -> (a=c -> b=c)", "a=b -> (Zw(a,c,d) -> Zw(b,c,d))", "a=b -> (Zw(c,a,d) -> Zw(c,b,d))"]
def ax(*n): return [AX[x] for x in n] + EQ


def on_line(f, n=5):
    """f under all assignments of 1..n points of a line, Zw(x,y,z) = y strictly between x and z"""
    f = P(f); vs = sorted(free(f))
    for k in range(1, n + 1):
        I = {"Zw": {(x, y, z) for x in range(k) for y in range(k) for z in range(k) if x < y < z or z < y < x}}
        for t in itertools.product(range(k), repeat=len(vs)):
            if not holds(f, range(k), I, dict(zip(vs, t))): return False
    return True


def conj(f): return conj(f[1]) + conj(f[2]) if f[0] == "and" else [f]


def as_set(f):
    """an implication read as (set of premisses, conclusion): importation, order of conjuncts and of the sides
    of an equation do not count"""
    f = P(f); pr = []
    while f[0] == "imp": pr += conj(f[1]); f = f[2]
    o = lambda g: ("not", ("eq",) + tuple(sorted(g[1][1:]))) if g[0] == "not" and g[1][0] == "eq" else g
    return frozenset(o(p) for p in pr), f
