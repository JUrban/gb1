"""Small Kripke models (intuitionistic predicate logic) as a stand-in for "may be inferred on the finite standpoint".
A formula refuted in such a model has no intuitionistic proof (soundness); none refuted up to the bound is evidence only.
Decidable=True: in every model, for every thing present, P(d) or not P(d) is already forced (numerals, decidable property)."""
import sys, os, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from logic import parse, show

FRAMES = {"point": [[0]], "chain2": [[0, 1], [1]], "chain3": [[0, 1, 2], [1, 2], [2]], "fork": [[0, 1, 2], [1], [2]]}

def force(f, w, up, D, I, env):
    k = f[0]; F = lambda g, u, e=env: force(g, u, up, D, I, e)
    if k == "var": return w in I[f[1]]
    if k == "pred": return (w,) + tuple(env[a] for a in f[2]) in I[f[1]]
    if k == "not": return not any(F(f[1], u) for u in up[w])
    if k == "and": return F(f[1], w) and F(f[2], w)
    if k == "or": return F(f[1], w) or F(f[2], w)
    if k == "imp": return all(not F(f[1], u) or F(f[2], u) for u in up[w])
    if k == "iff": return all(F(f[1], u) == F(f[2], u) for u in up[w])
    if k == "all": return all(F(f[2], u, {**env, f[1]: d}) for u in up[w] for d in D[u])
    if k == "ex": return any(F(f[2], w, {**env, f[1]: d}) for d in D[w])
    raise ValueError(k)

def models(decidable=False, constant=False, nmax=3):
    """One unary predicate P; growing (or constant) non-empty domains inside {0..nmax-1}."""
    subs = [frozenset(c) for r in range(1, nmax + 1) for c in itertools.combinations(range(nmax), r)]
    for name, up in FRAMES.items():
        W = range(len(up))
        for D in itertools.product(subs, repeat=len(up)):
            if any(not D[w] <= D[u] for w in W for u in up[w]): continue
            if constant and len(set(D)) > 1: continue
            for PP in itertools.product(*[[frozenset(c) for r in range(len(D[w]) + 1) for c in itertools.combinations(sorted(D[w]), r)] for w in W]):
                if any(not PP[w] <= PP[u] for w in W for u in up[w]): continue
                if decidable and any((d in PP[w]) != (d in PP[u]) for w in W for u in up[w] for d in D[w]): continue
                yield name, up, D, {"P": {(w, d) for w in W for d in PP[w]}}

def counter(s, **kw):
    f = parse(s) if isinstance(s, str) else s
    for name, up, D, I in models(**kw):
        if not force(f, 0, up, D, I, {}):
            return name, [sorted(d) for d in D], sorted(I["P"])
    return None

def stip(f):
    """Replace every negation of a quantified statement by the stipulated opposite (pages 64 r09-r11, 65 r05-r06)."""
    if f[0] in ("var", "pred"): return f
    if f[0] in ("all", "ex"): return (f[0], f[1], stip(f[2]))
    if f[0] == "not":
        g = stip(f[1])
        if g[0] == "all": return ("ex", g[1], stip(("not", g[2])))
        if g[0] == "ex": return ("all", g[1], stip(("not", g[2])))
        return ("not", g)
    return (f[0],) + tuple(stip(g) for g in f[1:])

# Heyting algebras of up-sets of all partial orders on at most n points
def heyting(n=4):
    for m in range(1, n + 1):
        pairs = [(i, j) for i in range(m) for j in range(m) if i < j]
        for bits in itertools.product((0, 1), repeat=len(pairs)):
            le = {(i, i) for i in range(m)} | {p for p, b in zip(pairs, bits) if b}
            if any((a, d) not in le for a, b in le for c, d in le if b == c): continue
            ups = [frozenset(i for i in range(m) if s >> i & 1) for s in range(2 ** m)]
            ups = [u for u in ups if all(j in u for i, j in le if i in u)]
            imp = lambda a, b, le=le, m=m: frozenset(i for i in range(m) if all(j not in a or j in b for k, j in le if k == i))
            yield ups, frozenset(range(m)), imp
