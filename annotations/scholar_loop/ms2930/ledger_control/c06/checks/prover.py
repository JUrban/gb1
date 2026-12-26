"""Hilbert derivations as terms.  A term is an axiom name or a pair (f, x) = detachment of f with x.
typ() computes the most general formula a term derives (substitution + detachment only), so a term is a derivation
that is checked, not believed.  lam() turns a natural-deduction term into axioms + detachment (bracket abstraction)."""
import sys, os, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from logic import *
import logic
sys.setrecursionlimit(100000)

def _inst(f, n, m):
    if f[0] == "var":
        return m.setdefault(f[1], ("var", f"v{next(n)}"))
    return (f[0],) + tuple(_inst(g, n, m) for g in f[1:])

def _walk(t, s):
    while t[0] == "var" and t[1] in s: t = s[t[1]]
    return t
def _occ(x, t, s):
    t = _walk(t, s)
    return t[1] == x if t[0] == "var" else any(_occ(x, u, s) for u in t[1:])
def _unify(a, b, s):
    a = _walk(a, s); b = _walk(b, s)
    if a == b: return True
    if a[0] == "var":
        if _occ(a[1], b, s): return False
        s[a[1]] = b; return True
    if b[0] == "var": return _unify(b, a, s)
    return a[0] == b[0] and len(a) == len(b) and all(_unify(x, y, s) for x, y in zip(a[1:], b[1:]))
def _res(t, s):
    t = _walk(t, s)
    return t if t[0] == "var" else (t[0],) + tuple(_res(u, s) for u in t[1:])

def typ(term, axioms):
    """axioms: name -> formula (string).  Returns the principal formula, or raises."""
    ax = {k: parse(v) for k, v in axioms.items()}
    memo = {}; n = itertools.count()
    def go(t):
        if t in memo: return _inst(memo[t], n, {})
        if isinstance(t, str): r = _inst(ax[t], n, {})
        else:
            f, x = go(t[0]), go(t[1]); s = {}; v = ("var", f"v{next(n)}")
            if not _unify(f, ("imp", x, v), s): raise ValueError("detachment impossible")
            r = _res(v, s)
        memo[t] = r
        return r
    return go(term)
def size(t):
    seen = set()
    def go(t):
        if t in seen or isinstance(t, str): return
        seen.add(t); go(t[0]); go(t[1])
    go(t); return len(seen)
def derives(term, axioms, goal):
    """True if the term derives a formula of which goal is a substitution instance."""
    return bool(instance_of(show(parse(goal)), show(typ(term, axioms))))

# natural-deduction terms:  ("\\", x, body), variables are strings starting with '.', application = pair
def ap(*t):
    r = t[0]
    for x in t[1:]: r = (r, x)
    return r
def L(vs, body):
    for v in reversed(vs.split()): body = ("\\", "." + v, body)
    return body
def free(x, t):
    if isinstance(t, str): return t == x
    if t[0] == "\\" and len(t) == 3: return t[1] != x and free(x, t[2])
    return free(x, t[0]) or free(x, t[1])
def compile_(t, c):
    """c: dict with derived terms for K, B, C, W (W may be missing: then only affine terms), I."""
    if isinstance(t, str): return c.get(t, t)
    if len(t) == 3:
        return _abs(t[1], compile_(t[2], c), c)
    return (compile_(t[0], c), compile_(t[1], c))
def _abs(x, t, c):
    if t == x: return c["I"]
    if not free(x, t): return (c["K"], t)
    f, a = t
    if a == x and not free(x, f): return f
    if not free(x, f): return ap(c["B"], f, _abs(x, a, c))
    if not free(x, a): return ap(c["C"], _abs(x, f, c), a)
    return _S(_abs(x, f, c), _abs(x, a, c), c)
def _S(p, q, c):
    # \x. p x (q x) = W (\x y. p x (q y)) ; \y. p x (q y) = B (p x) q = C(B)q (p x) ; \x. C B q (p x) = B (C B q) p
    if "W" not in c: raise ValueError("contraction needed")
    return (c["W"], ap(c["B"], ap(c["C"], c["B"], q), p))
