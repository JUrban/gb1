"""A proof checker for his calculus (p. 63, as given in first/outline.md).  A Thm can only be made by the rules below:
  taut / tc   identical formulas, detachment (propositional consequence of theorems, quantified parts as letters)
  ax_all      (x)F(x) -> F(t)          ax_ex   F(t) -> (Ex)F(x)
  gen         from P -> B(a) to P -> (x)B(x), or from B(a) to (x)B(x);  exi  from B(a) -> P to (Ex)B(x) -> P
              (a not in P, checked)
  put         substitution for a free individual variable      prem  a formula taken as starting formula
Bound variables: renaming (p. 59) is built in: formulas are compared up to the names of bound variables."""
from page import *
import itertools
BOUND = set("xyzuvw")
def isb(v): return v[0] in BOUND

def db(f, env=()):
    k = f[0]
    if k == "pred": return (k, f[1], tuple(env.index(a) if a in env else a for a in f[2]))
    if k == "var": return f
    if k in ("all", "ex"): return (k, db(f[2], (f[1],) + env))
    return (k,) + tuple(db(x, env) for x in f[1:])
def same(f, g): return db(f) == db(g)
def fr(f, b=()):
    k = f[0]
    if k == "var": return set()
    if k == "pred": return {a for a in f[2] if a not in b}
    if k in ("all", "ex"): return fr(f[2], b + (f[1],))
    return set().union(*[fr(x, b) for x in f[1:]])
def sb(f, v, t):
    """t for free v; refuses capture"""
    k = f[0]
    if k == "var": return f
    if k == "pred": return (k, f[1], tuple(t if a == v else a for a in f[2]))
    if k in ("all", "ex"):
        if f[1] == v or v not in fr(f): return f
        if f[1] == t: raise ValueError("collision of variables")
        return (k, f[1], sb(f[2], v, t))
    return (k,) + tuple(sb(x, v, t) for x in f[1:])

def _abs(f, names):
    if f[0] in ("pred", "var", "all", "ex"):
        return ("var", names.setdefault(db(f), f"p{len(names)}"))
    return (f[0],) + tuple(_abs(x, names) for x in f[1:])
def is_cons(ps, f):
    n = {}; g = _abs(f, n); hs = [_abs(p, n) for p in ps]
    for v in itertools.product((True, False), repeat=len(n)):
        d = dict(zip(n.values(), v))
        if all(value(h, d) for h in hs) and not value(g, d): return False
    return True

_KEY = object()
class Thm:
    def __init__(s, f, hyps, why, key):
        assert key is _KEY
        if any(isb(v) for v in fr(f)): raise ValueError("unbound bound-variable")
        s.f, s.hyps, s.why = f, frozenset(hyps), why
    def __repr__(s): return show(s.f)
def _mk(f, ps, why): return Thm(f, frozenset().union(*[p.hyps for p in ps]) if ps else (), why, _KEY)
def prem(f): return Thm(f, {show(f)}, "premise", _KEY)
def tc(ps, f):
    if not is_cons([p.f for p in ps], f): raise ValueError("not a propositional consequence: " + show(f))
    return _mk(f, ps, "propositional")
def taut_(f): return tc([], f)
def ax_all(q, t): assert q[0] == "all" and not isb(t); return _mk(("imp", q, sb(q[2], q[1], t)), [], "(x)")
def ax_ex(q, t): assert q[0] == "ex" and not isb(t); return _mk(("imp", sb(q[2], q[1], t), q), [], "(Ex)")
def _bind(k, f, a, x):
    if x in fr(f): raise ValueError("x occurs free")
    if a not in fr(f): return (k, x, f)
    return (k, x, sb(f, a, x))
def gen(p, a, x, bare=False):
    f = p.f
    if bare or f[0] != "imp": return _mk(_bind("all", f, a, x), [p], "scheme")
    if a in fr(f[1]): raise ValueError("a in the antecedent")
    return _mk(("imp", f[1], _bind("all", f[2], a, x)), [p], "scheme")
def exi(p, a, x):
    f = p.f; assert f[0] == "imp"
    if a in fr(f[2]): raise ValueError("a in the consequent")
    return _mk(("imp", _bind("ex", f[1], a, x), f[2]), [p], "scheme")
def put(p, a, b): assert not isb(b); return _mk(sb(p.f, a, b), [p], "Einsetzung")
def is_(p, f):
    """the theorem is this formula (up to bound names)"""
    return same(p.f, f)

# ---- derived rules, every one built from the above
_n = itertools.count()
def new(): return f"e{next(_n)}"
N = lambda f: ("not", f)
I = lambda f, g: ("imp", f, g)
E = lambda f, g: ("iff", f, g)
def chain(p, q): return tc([p, q], I(p.f[1], q.f[2]))
def sym(p): return tc([p], E(p.f[2], p.f[1]))
def trans(p, q): return tc([p, q], E(p.f[1], q.f[2]))
def fwd(p): return tc([p], I(p.f[1], p.f[2]))
def bwd(p): return tc([p], I(p.f[2], p.f[1]))
def both(p, q): return tc([p, q], E(p.f[1], p.f[2]))
def refl(f): return taut_(E(f, f))
def mono(k, p, a, x):
    """rule 2 of p. 79 for ->: from P(a) -> Q(a) to (x)P -> (x)Q, (Ex)P -> (Ex)Q"""
    P, Q = _bind(k, p.f[1], a, x), _bind(k, p.f[2], a, x)
    if k == "all": return gen(chain(ax_all(P, a), p), a, x)
    return exi(chain(p, ax_ex(Q, a)), a, x)
def cong(k, p, a, x):
    """rule 2 for an equivalence"""
    return both(mono(k, fwd(p), a, x), mono(k, bwd(p), a, x))
def negall(q):
    x, P = q[1], q[2]; e = new(); X = ("ex", x, N(P)); Pe = sb(P, x, e)
    p1 = gen(tc([ax_ex(X, e)], I(N(X), Pe)), e, x)
    p2 = exi(tc([ax_all(q, e)], I(N(Pe), N(q))), e, x)
    return tc([p1, p2], E(N(q), X))
def negex(q):
    x, P = q[1], q[2]; e = new(); X = ("all", x, N(P)); Pe = sb(P, x, e)
    p1 = gen(tc([ax_ex(q, e)], I(N(q), N(Pe))), e, x)
    p2 = exi(tc([ax_all(X, e)], I(Pe, N(X))), e, x)
    return tc([p1, p2], E(N(q), X))
def pull(k, op, A, x, P):
    """kx(A op P) ~ A op kxP, x not in A;  op = or, and, imp"""
    if x in fr(A): raise ValueError("x occurs in the other member (collision)")
    e = new(); Pe = sb(P, x, e); L = (k, x, (op, A, P)); q = (k, x, P); R = (op, A, q); m = (op, A, Pe)
    if k == "all":
        s = ax_all(L, e)
        if op == "and": h = tc([gen(tc([s], I(L, Pe)), e, x), s], I(L, R))
        else:
            c = N(A) if op == "or" else A
            h = tc([gen(tc([s], I(("and", L, c), Pe)), e, x)], I(L, R))
        return both(h, gen(tc([ax_all(q, e)], I(R, m)), e, x))
    h = exi(tc([ax_ex(q, e)], I(m, R)), e, x); s = ax_ex(L, e)
    if op == "and": b = tc([exi(tc([s], I(Pe, I(A, L))), e, x)], I(R, L))
    else: b = tc([exi(tc([s], I(Pe, L)), e, x), tc([s], I(A if op == "or" else N(A), L))], I(R, L))
    return both(h, b)
def pullant(k, x, P, B):
    """(x)(P->B) ~ ((Ex)P->B)  and  (Ex)(P->B) ~ ((x)P->B)"""
    e = new(); Pe = sb(P, x, e); L = (k, x, I(P, B))
    if k == "all":
        q = ("ex", x, P); R = I(q, B)
        h = tc([exi(tc([ax_all(L, e)], I(Pe, I(L, B))), e, x)], I(L, R))
        return both(h, gen(tc([ax_ex(q, e)], I(R, I(Pe, B))), e, x))
    q = ("all", x, P); R = I(q, B); s = ax_ex(L, e)
    h = exi(tc([ax_all(q, e)], I(I(Pe, B), R)), e, x)
    b = tc([gen(tc([s], I(N(L), Pe)), e, x), s], I(R, L))
    return both(h, b)
def dist(k, op, x, P, Q):
    """(x)(P&Q) ~ (x)P & (x)Q ;  (Ex)(P v Q) ~ (Ex)P v (Ex)Q"""
    assert (k, op) in (("all", "and"), ("ex", "or"))
    e = new(); Pe, Qe = sb(P, x, e), sb(Q, x, e); L = (k, x, (op, P, Q)); p, q = (k, x, P), (k, x, Q); R = (op, p, q)
    if k == "all":
        s = ax_all(L, e); h = tc([gen(tc([s], I(L, Pe)), e, x), gen(tc([s], I(L, Qe)), e, x)], I(L, R))
        return both(h, gen(tc([ax_all(p, e), ax_all(q, e)], I(R, (op, Pe, Qe))), e, x))
    s = ax_ex(L, e); b = tc([exi(tc([s], I(Pe, L)), e, x), exi(tc([s], I(Qe, L)), e, x)], I(R, L))
    return both(exi(tc([ax_ex(p, e), ax_ex(q, e)], I((op, Pe, Qe), R)), e, x), b)
def swap(k, x, y, P):
    """like signs exchanged"""
    def one(x, y):
        e, d = new(), new(); L = (k, x, (k, y, P)); Pe = sb(P, x, e); R1 = (k, x, sb(P, y, d)); R = (k, y, (k, x, P))
        if k == "all": return gen(gen(chain(ax_all(L, e), ax_all((k, y, Pe), d)), e, x), d, y)
        return exi(exi(chain(ax_ex(R1, e), ax_ex(R, d)), d, y), e, x)
    return both(one(x, y), one(y, x))
# conversions: formula -> theorem  formula ~ result
def under(conv, f):
    """apply a conversion behind the first sign (rule 2 for ~)"""
    k, x, P = f; e = new(); return cong(k, conv(sb(P, x, e)), e, x)
def side(i, conv, f):
    p = conv(f[i]); g = list(f); g[i] = p.f[2]; return tc([p], E(f, tuple(g)))
def then(p, conv): return trans(p, conv(p.f[2]))
_vn = itertools.count()
def prenex(f):
    """f ~ a normal form, by the rules of p. 79 and renaming to new letters; returns the theorem"""
    k = f[0]
    if k in ("pred", "var"): return refl(f)
    if k in ("all", "ex"): return under(prenex, f)
    if k == "imp": return then(taut_(E(f, ("or", N(f[1]), f[2]))), prenex)
    if k == "iff":
        a, b = f[1:]; return then(taut_(E(f, ("and", ("or", N(a), b), ("or", N(b), a)))), prenex)
    if k == "not":
        p = side(1, prenex, f)
        def down(g):
            h = g[1]
            if h[0] not in ("all", "ex"): return refl(g)
            return then((negall if h[0] == "all" else negex)(h), lambda t: under(down, t))
        return then(p, down)
    p = then(side(1, prenex, f), lambda g: side(2, prenex, g))
    def out(g):
        op, a, b = g
        if a[0] in ("all", "ex"):
            v = f"x{next(_vn)}"; q = pull(a[0], op, b, v, sb(a[2], a[1], v))
            inner = (a[0], v, (op, sb(a[2], a[1], v), b))
            e = new(); c = cong(a[0], taut_(E((op, sb(a[2], a[1], e), b), (op, b, sb(a[2], a[1], e)))), e, v)
            s = trans(trans(taut_(E(g, (op, b, a))), sym(q)), sym(c)); assert same(s.f[2], inner)
            return then(s, lambda t: under(out, t))
        if b[0] in ("all", "ex"):
            v = f"x{next(_vn)}"; return then(sym(pull(b[0], op, a, v, sb(b[2], b[1], v))), lambda t: under(out, t))
        return refl(g)
    return then(p, out)
def is_prenex(f):
    while f[0] in ("all", "ex"): f = f[2]
    def qf(f): return f[0] in ("pred", "var") or (f[0] not in ("all", "ex") and all(qf(x) for x in f[1:]))
    return qf(f)
