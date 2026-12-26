"""Helpers: numpy evaluation in finite structures, exact decision of one-place formulas, a normal form by proved rules."""
import sys, os, itertools, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import numpy as np
from logic import parse, show, taut, follows, subst, instance_of, mp, _signature, atoms
P = lambda s: parse(s) if isinstance(s, str) else s

def depth(f):
    if f[0] in ("var", "pred", "eq"): return 0
    if f[0] in ("all", "ex"): return 1 + depth(f[2])
    return max(depth(g) for g in f[1:])

def ev(f, n, I, env=None):
    """truth of f on {0..n-1}; I: predicate -> bool array, propositional variable -> bool"""
    f = P(f); D = max(1, depth(f)); one = (1,) * D
    env = {k: np.full(one, v) for k, v in (env or {}).items()}
    def go(f, e, d):
        k = f[0]
        if k == "var": return np.full(one, bool(I[f[1]]))
        if k == "pred": return I[f[1]][tuple(e[a] for a in f[2])]
        if k == "eq": return e[f[1]] == e[f[2]]
        if k == "not": return ~go(f[1], e, d)
        if k == "and": return go(f[1], e, d) & go(f[2], e, d)
        if k == "or": return go(f[1], e, d) | go(f[2], e, d)
        if k == "imp": return ~go(f[1], e, d) | go(f[2], e, d)
        if k == "iff": return go(f[1], e, d) == go(f[2], e, d)
        sh = list(one); sh[d] = n
        r = go(f[2], {**e, f[1]: np.arange(n).reshape(sh)}, d + 1)
        return (r.all if k == "all" else r.any)(axis=d, keepdims=True)
    return bool(go(f, env, 0).all())

def structures(f, n):
    pr, fr = _signature(P(f)); names = sorted(pr); props = sorted(atoms(P(f)))
    for bits in itertools.product(*[range(2 ** (n ** pr[p])) for p in names]):
        I = {p: np.array([(b >> i) & 1 for i in range(n ** pr[p])], bool).reshape((n,) * pr[p]) for p, b in zip(names, bits)}
        for pv in itertools.product((False, True), repeat=len(props)):
            J = {**I, **dict(zip(props, pv))}
            for e in itertools.product(range(n), repeat=len(fr)):
                yield J, dict(zip(sorted(fr), e))

def cm(f, n):
    """countermodel on 1..n things (size, structure) or None; exhaustive"""
    f = P(f)
    for k in range(1, n + 1):
        for I, e in structures(f, k):
            if not ev(f, k, I, e): return k, I, e
    return None

def monadic(f):
    """Exact decision for one-place letters without identity: a structure is, for every formula, the same as
    the set of the kinds of things that occur in it.  None if valid, else a countermodel."""
    f = P(f); pr, fr = _signature(f); assert all(a <= 1 for a in pr.values()) and not fr, "closed one-place formulas only"
    names = sorted(pr); props = sorted(atoms(f)); K = 2 ** len(names)
    for m in range(1, 2 ** K):
        T = [t for t in range(K) if m >> t & 1]
        I = {p: np.array([(t >> i) & 1 for t in T], bool) for i, p in enumerate(names)}
        for pv in itertools.product((False, True), repeat=len(props)):
            if not ev(f, len(T), {**I, **dict(zip(props, pv))}): return T, dict(zip(props, pv))
    return None

def free(f):
    if f[0] in ("var",): return set()
    if f[0] == "pred": return set(f[2])
    if f[0] == "eq": return set(f[1:])
    if f[0] in ("all", "ex"): return free(f[2]) - {f[1]}
    return set().union(*[free(g) for g in f[1:]])

# ---- quantifiers driven inwards; every rule used is one of RULES (one-place, so decided exactly by monadic())
RULES = ["~(all x. A(x)) <-> (ex x. ~A(x))", "~(ex x. A(x)) <-> (all x. ~A(x))",
         "(ex x. (A(x) | B(x))) <-> ((ex x. A(x)) | (ex x. B(x)))", "(all x. (A(x) & B(x))) <-> ((all x. A(x)) & (all x. B(x)))",
         "(ex x. (A(x) & q)) <-> ((ex x. A(x)) & q)", "(all x. (A(x) | q)) <-> ((all x. A(x)) | q)",
         "(ex x. q) <-> q", "(all x. q) <-> q", "~(p -> q) <-> (p & ~q)", "(p -> q) <-> (~p | q)",
         "~(p & q) <-> (~p | ~q)", "~(p | q) <-> (~p & ~q)", "~~p <-> p"]

def nnf(f, neg=False):
    k = f[0]
    if k in ("var", "pred", "eq"): return ("not", f) if neg else f
    if k == "not": return nnf(f[1], not neg)
    if k == "imp": return nnf(("or", ("not", f[1]), f[2]), neg)
    if k in ("and", "or"): return ({"and": "or", "or": "and"}[k] if neg else k, nnf(f[1], neg), nnf(f[2], neg))
    return ({"all": "ex", "ex": "all"}[k] if neg else k, f[1], nnf(f[2], neg))

def flat(k, f): return flat(k, f[1]) + flat(k, f[2]) if f[0] == k else [f]
def join(k, fs):
    r = fs[0]
    for g in fs[1:]: r = (k, r, g)
    return r

def inward(f):
    k = f[0]
    if k in ("var", "pred", "eq", "not"): return f
    if k in ("and", "or"): return (k, inward(f[1]), inward(f[2]))
    v, b = f[1], inward(f[2])
    if v not in free(b): return b
    dist, pull = ("or", "and") if k == "ex" else ("and", "or")
    if b[0] == dist: return join(dist, [inward((k, v, g)) for g in flat(dist, b)])
    if b[0] == pull:
        gs = flat(pull, b); out = [g for g in gs if v not in free(g)]; inn = [g for g in gs if v in free(g)]
        if out: return join(pull, [inward((k, v, join(pull, inn)))] + out)
    return (k, v, b)

def canon(f):
    """string without names of bound variables, members of conjunctions and disjunctions sorted"""
    def go(f, e, d):
        k = f[0]
        if k == "var": return f[1]
        if k == "pred": return f[1] + "(" + ",".join(e.get(a, a) for a in f[2]) + ")"
        if k == "not": return "~" + go(f[1], e, d)
        if k in ("and", "or"): return "(" + {"and": " & ", "or": " | "}[k].join(sorted({go(g, e, d) for g in flat(k, f)})) + ")"
        return f"{k}{d}." + go(f[2], {**e, f[1]: f"#{d}"}, d + 1)
    return go(inward(nnf(P(f))), {}, 0)

def rnd(rng, n, ar, p=None):
    p = rng.random() if p is None else p
    return rng.random((n,) * ar) < p

# ---- random formulas with one two-place letter R, evaluated for many R at once
def allR(n): return np.array([[(b >> i) & 1 for i in range(n * n)] for b in range(2 ** (n * n))], bool).reshape(-1, n, n)
def rmatrix(rg, vs, members, size):
    return [[(rg.random() < .5, rg.choice(vs), rg.choice(vs)) for _ in range(rg.randint(1, size))] for _ in range(members)]
def evR(prefix, dnf, Rs):
    """prefix: list of ('A' or 'E', variable); dnf: disjunction of conjunctions; truth value for every R"""
    n = Rs.shape[1]; m = len(prefix); g = {}
    for i, (_, v) in enumerate(prefix):
        sh = [1] * (m + 1); sh[i + 1] = n; g[v] = np.arange(n).reshape(sh)
    b = np.arange(len(Rs)).reshape([-1] + [1] * m); val = np.zeros([len(Rs)] + [n] * m, bool)
    for c in dnf:
        x = True
        for s, a, t in c: x = x & (Rs[b, g[a], g[t]] == s)
        val = val | x
    for i in range(m, 0, -1): val = (val.all if prefix[i - 1][0] == "A" else val.any)(axis=i)
    return val
