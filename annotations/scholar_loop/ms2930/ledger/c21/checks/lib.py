"""k-fold transform, truth tables on bit masks, a small clause solver. Uses the parser of tools/logic.py."""
import os, sys, random, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from logic import parse, taut, equiv, follows, from_tex, valid_upto, satisfiable_upto, holds, instance_of

P = lambda s: parse(s) if isinstance(s, str) else s

def T(f, k, env=None):
    """transform over 1..k; quantifiers become n-ary ("AND", ...) / ("OR", ...); prime formulas ("var", "A_1_2")"""
    f = P(f); env = env or {}; o = f[0]
    if o == "pred": return ("var", "_".join([f[1]] + [str(env[a]) for a in f[2]]))
    if o == "var": return f
    if o in ("all", "ex"): return ("AND" if o == "all" else "OR",) + tuple(T(f[2], k, {**env, f[1]: i}) for i in range(1, k + 1))
    return (o,) + tuple(T(x, k, env) for x in f[1:])

def names(f):
    return {f[1]} if f[0] == "var" else set().union(*[names(x) for x in f[1:]])

def mask(f, V, full):
    o = f[0]
    if o == "var": return V[f[1]]
    a = [mask(x, V, full) for x in f[1:]]
    if o in ("AND", "and"):
        r = full
        for x in a: r &= x
        return r
    if o in ("OR", "or"):
        r = 0
        for x in a: r |= x
        return r
    if o == "not": return full ^ a[0]
    if o == "imp": return (full ^ a[0]) | a[1]
    if o == "iff": return full ^ a[0] ^ a[1]
    raise ValueError(o)

def table(f, ns):
    n = len(ns); full = (1 << (1 << n)) - 1; V = {}
    for i, v in enumerate(ns):
        b = 1 << i; m = ((1 << b) - 1) << b; w = 2 * b
        while w < (1 << n): m |= m << w; w *= 2
        V[v] = m
    return mask(f, V, full), full

def ident(f):
    m, full = table(f, sorted(names(f))); return m == full

def kid(s, k): return ident(T(s, k))

def same(f, g):
    ns = sorted(names(f) | names(g)); return table(f, ns)[0] == table(g, ns)[0]

def rename(f, m):
    if f[0] == "var": return m(f[1])
    return (f[0],) + tuple(rename(x, m) for x in f[1:])

def drop(f):
    """leave out doubled members of the conjunctions and disjunctions that came from quantifiers"""
    if f[0] == "var": return f
    a = [drop(x) for x in f[1:]]
    if f[0] in ("AND", "OR"):
        u = []
        for x in a:
            if x not in u: u.append(x)
        return u[0] if len(u) == 1 else (f[0],) + tuple(u)
    return (f[0],) + tuple(a)

def rnd(rng, d, vs=(), nq=0):
    """random closed formula with predicates A, B (one place), R (two places)"""
    if vs and (d == 0 or rng.random() < .15):
        p = rng.choice("ABR"); return ("pred", p, tuple(rng.choice(vs) for _ in range(2 if p == "R" else 1)))
    if not vs or (rng.random() < .4 and nq < 3):
        v = "xyz"[nq]; return (rng.choice(("all", "ex")), v, rnd(rng, max(d - 1, 0), vs + (v,), nq + 1))
    o = rng.choice(("not", "and", "or", "imp"))
    return (o,) + tuple(rnd(rng, d - 1, vs, nq) for _ in range(1 if o == "not" else 2))

# --- the formula of page 85-88 as clauses; literal (i, j, True/False) stands for A_ij / not A_ij
def premise(k):
    N = range(1, k + 1)
    return [{(i, i, False)} for i in N] + [{(i, j, False), (j, l, False), (i, l, True)} for i in N for j in N for l in N]

def supposition(k):
    """premise true and every member of the consequent false (86 r14)"""
    return premise(k) + [{(i, j, True) for j in range(1, k + 1)} for i in range(1, k + 1)]

def sat(cl, asg=None):
    asg = dict(asg or {})
    while True:
        new = []; unit = None
        for c in cl:
            if any(asg.get(l[:2]) is l[2] for l in c): continue
            r = {l for l in c if l[:2] not in asg}
            if not r: return None
            if len(r) == 1: unit = next(iter(r)); break
            new.append(r)
        if unit: asg[unit[:2]] = unit[2]; continue
        break
    if not new: return asg
    l = min(min(new, key=len))
    for l in (l, (l[0], l[1], not l[2])):
        r = sat(new, {**asg, l[:2]: l[2]})
        if r is not None: return r
    return None

def ent(cl, given, goal):
    """do clauses cl and literals given entail the disjunction goal?"""
    return sat(cl + [{g} for g in given] + [{(i, j, not b)} for i, j, b in goal]) is None

F = "(all x. ~A(x,x)) & (all x. all y. all z. (A(x,y) & A(y,z) -> A(x,z))) -> ex x. all y. ~A(x,y)"
