"""Second-order finite-domain checker on top of tools/logic.py's parser.
Same syntax; a quantifier on a capital letter (all X. , ex Y.) runs over all predicates (arity read off the body;
no arguments: over the two truth values).  Capital letters left free are schematic: all interpretations are tried."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from logic import parse, instance_of, subst, show, taut, _signature

def arity(f, X):
    k = f[0]
    if k == "var": return 0 if f[1] == X else None
    if k == "pred": return len(f[2]) if f[1] == X else None
    if k == "eq": return None
    for g in (f[2:] if k in ("all", "ex") else f[1:]):
        a = arity(g, X)
        if a is not None: return a
    return None

def free(f, b=()):
    k = f[0]
    if k == "var": return {(f[1], 0)} - {(x, 0) for x in b}
    if k == "pred": return {(f[1], len(f[2]))} * (f[1] not in b) if False else ({(f[1], len(f[2]))} if f[1] not in b else set()) | {(v, None) for v in f[2] if v not in b}
    if k == "eq": return {(v, None) for v in f[1:] if v not in b}
    if k in ("all", "ex"): return free(f[2], b + (f[1],))
    return set().union(*[free(g, b) for g in f[1:]])

def src(f, n):
    k = f[0]
    if k == "var": return f"{f[1]}"
    if k == "pred":
        e = "0"
        for a in f[2]: e = f"({e})*{n}+{a}" if e != "0" else a
        return f"({f[1]}>>({e})&1)"
    if k == "eq": return f"({f[1]}=={f[2]})"
    if k == "not": return f"(not {src(f[1], n)})"
    if k == "and": return f"({src(f[1], n)} and {src(f[2], n)})"
    if k == "or": return f"({src(f[1], n)} or {src(f[2], n)})"
    if k == "imp": return f"((not {src(f[1], n)}) or {src(f[2], n)})"
    if k == "iff": return f"(bool({src(f[1], n)})==bool({src(f[2], n)}))"
    v = f[1]
    a = arity(f[2], v) if v[0].isupper() else None
    r = n if a is None else 2 ** (n ** a)
    return f"{'all' if k == 'all' else 'any'}({src(f[2], n)} for {v} in range({r}))"

def models(s, n, fixed=None):
    """all interpretations of the free letters on n elements that make s true (generator of dicts)"""
    import itertools
    f = parse(s) if isinstance(s, str) else s
    fixed = fixed or {}
    fr = sorted((x for x in free(f) if x[0] not in fixed), key=str)
    names = [x for x, _ in fr] + list(fixed)
    fn = eval(f"lambda {','.join(names)}: {src(f, n)}")
    for v in itertools.product(*[range(n if a is None else 2 ** (n ** a)) for _, a in fr]):
        if fn(*v, *fixed.values()): yield dict(zip([x for x, _ in fr], v))

def counter(s, n):
    """first (size, interpretation) refuting s on 1..n elements, or None"""
    f = parse(s)
    for k in range(1, n + 1):
        for m in models(("not", f), k): return k, m
    return None

def sizes(s, n):
    """the sizes 1..n on which s has a model"""
    return [k for k in range(1, n + 1) if next(models(s, k), None) is not None]
