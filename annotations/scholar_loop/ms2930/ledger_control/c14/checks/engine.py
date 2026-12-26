"""Exact decision of  premises |- conclusion  for open (quantifier-free) formulas read as universally closed premises.
No function signs occur, so by Herbrand it is enough to put the variables of the conclusion themselves for the
variables of the premises: 'follows' is a proof, not only a search in small domains.  '=' is treated as an ordinary
two-place relation: only the equality axioms that are given as premises are used."""
import sys, os, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from logic import *

def F(s): return parse(s) if isinstance(s, str) else s
def fvars(f):
    f = F(f)
    if f[0] == "pred": return set(f[2])
    if f[0] == "eq": return set(f[1:])
    if f[0] == "var": return set()
    return set().union(*[fvars(x) for x in f[1:]])
def ren(f, m):
    f = F(f)
    if f[0] == "pred": return ("pred", f[1], tuple(m.get(a, a) for a in f[2]))
    if f[0] == "eq": return ("eq",) + tuple(m.get(a, a) for a in f[1:])
    if f[0] == "var": return f
    return (f[0],) + tuple(ren(x, m) for x in f[1:])
def abstract(f, ids):
    """atoms -> propositional letters"""
    f = F(f)
    if f[0] in ("pred", "eq", "var"): return ("var", ids.setdefault(f, "p%d" % len(ids)))
    return (f[0],) + tuple(abstract(x, ids) for x in f[1:])
def prop(premises, c):
    """propositional consequence, atomic formulas as letters, the premises exactly as they stand"""
    ids = {}; return follows([abstract(p, ids) for p in premises], abstract(c, ids))
def same(f, g): return prop([f], g) and prop([g], f)
def cnf(f, sign=True):
    """clauses (frozensets of (atom, sign)); the formulas are small"""
    k = f[0]
    if k in ("pred", "eq", "var"): return [frozenset([(f, sign)])]
    if k == "not": return cnf(f[1], not sign)
    if k == "imp": return cnf(("or", ("not", f[1]), f[2]), sign)
    if k == "iff": return cnf(("and", ("imp", f[1], f[2]), ("imp", f[2], f[1])), sign)
    a, b = cnf(f[1], sign), cnf(f[2], sign)
    if (k == "and") == sign: return a + b
    return [x | y for x in a for y in b]
def sat(cl):
    """DPLL; returns the set of true literals or None"""
    trail = []
    cl = list(cl)
    while True:
        u = next((c for c in cl if len(c) <= 1), None)
        if u is None: break
        if not u: return None
        (l,) = u; trail.append(l); n = (l[0], not l[1])
        cl = [c - {n} for c in cl if l not in c]
    if not cl: return trail
    l = next(iter(min(cl, key=len)))
    for t in (l, (l[0], not l[1])):
        r = sat(cl + [frozenset([t])])
        if r is not None: return trail + r
    return None
def derive(premises, c, extra=()):
    """None if the conclusion follows from the universally closed premises, otherwise a countermodel (true atoms)"""
    c = F(c); dom = sorted(fvars(c) | set(extra)); cl = set()
    for p in map(F, premises):
        vs = sorted(fvars(p))
        for t in itertools.product(dom, repeat=len(vs)): cl |= set(cnf(ren(p, dict(zip(vs, t)))))
    cl = {x for x in cl if not any((a, not s) in x for a, s in x)} | set(cnf(c, False))
    r = sat(cl)
    return None if r is None else [show(a) for a, s in r if s]
def order_ok(f, n=4, mid=1):
    """is f true for all values in the order 0<1<..<n-1, Zw(x,y,z) meaning: argument number mid lies strictly between
    the others?  (4 variables: true in the order of 4 points = true in every linear order)"""
    f = F(f); vs = sorted(fvars(f)); T = set()
    for t in itertools.permutations(range(n), 3):
        o = [t[i] for i in range(3) if i != mid]
        if min(o) < t[mid] < max(o): T.add(t)
    return all(holds(f, range(n), {"Zw": T}, dict(zip(vs, e))) for e in itertools.product(range(n), repeat=len(vs)))
