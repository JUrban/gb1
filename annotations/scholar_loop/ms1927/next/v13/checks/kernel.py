"""A proof checker for the predicate calculus with equality and induction, and a builder for derivations.
A derivation is a list of lines (formula, rule, data).  check() trusts nothing of the builder: it re-tests every line.
Rules (Bernays's own calculus):
  hyp   an assumption: a formula taken as provable, free variables and all
  taut  a propositional tautology, quantified and atomic parts taken as letters
  mp i j            from F and F -> G to G
  allax  (x)F -> F[t]          exax  F[t] -> (Ex)F
  all i  F -> G(x) / F -> (x)G(x),  x not free in F      ex i  G(x) -> F / (Ex)G(x) -> F,  x not free in F
  eq     x = y -> (F -> F[y for x])
  sub i x t         put a term for a free variable in a provable formula
  ren i             rename bound variables
  ind i j n         from S(o) and S(n) -> S(n') to S(n)
Terms are a variable or o (zero) followed by primes.  Hypotheses are never discharged, so all rules are sound for them."""
import itertools, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from logic import parse, show, valid_upto, holds, counter


def P(s): return parse(s) if isinstance(s, str) else s
def base(t): return t.rstrip("'")
def imp(a, b): return ("imp", P(a), P(b))


def free(f):
    k = f[0]
    if k == "var": return set()
    if k == "pred": return {base(t) for t in f[2]} - {"o"}
    if k == "eq": return {base(f[1]), base(f[2])} - {"o"}
    if k in ("all", "ex"): return free(f[2]) - {f[1]}
    return set().union(*(free(x) for x in f[1:]))


def bound(f):
    if f[0] in ("var", "pred", "eq"): return set()
    if f[0] in ("all", "ex"): return {f[1]} | bound(f[2])
    return set().union(*(bound(x) for x in f[1:]))


def put(f, x, t):
    """F[t for x]; refuses a capture"""
    s = lambda r: t + r[len(base(r)):] if base(r) == x else r
    k = f[0]
    if k == "var": return f
    if k == "pred": return (k, f[1], tuple(s(r) for r in f[2]))
    if k == "eq": return (k, s(f[1]), s(f[2]))
    if k in ("all", "ex"):
        if x not in free(f): return f
        if f[1] == base(t): raise ValueError("capture")
        return (k, f[1], put(f[2], x, t))
    return (k,) + tuple(put(g, x, t) for g in f[1:])


def norm(f, env=(), d=0):
    """bound variables by depth: two formulas are renamings of each other iff their norms agree"""
    e = dict(env); s = lambda r: e.get(base(r), base(r)) + r[len(base(r)):]
    k = f[0]
    if k == "var": return f
    if k == "pred": return (k, f[1], tuple(s(r) for r in f[2]))
    if k == "eq": return (k, s(f[1]), s(f[2]))
    if k in ("all", "ex"): return (k, f"#{d}", norm(f[2], tuple({**e, f[1]: f"#{d}"}.items()), d + 1))
    return (k,) + tuple(norm(g, env, d) for g in f[1:])


def is_taut(f):
    names = {}
    def sk(g):
        if g[0] in ("not", "and", "or", "imp", "iff"): return (g[0],) + tuple(sk(x) for x in g[1:])
        return ("var", names.setdefault(g, f"Z{len(names)}"))
    return counter(sk(f)) is None


def ok(lines, n):
    f, r, d = lines[n]
    if any(v != base(v) or v == "o" for v in bound(f)): return False
    L = lambda i: lines[i][0] if 0 <= i < n else None
    try:
        if r == "hyp": return True
        if r == "taut": return is_taut(f)
        if r == "mp": return L(d[1]) == ("imp", L(d[0]), f) and L(d[0]) is not None
        if r == "allax": return f[0] == "imp" and f[1][0] == "all" and f[2] == put(f[1][2], f[1][1], d[0])
        if r == "exax": return f[0] == "imp" and f[2][0] == "ex" and f[1] == put(f[2][2], f[2][1], d[0])
        if r == "all": return f[0] == "imp" and f[2][0] == "all" and L(d[0]) == ("imp", f[1], f[2][2]) and f[2][1] not in free(f[1])
        if r == "ex": return f[0] == "imp" and f[1][0] == "ex" and L(d[0]) == ("imp", f[1][2], f[2]) and f[1][1] not in free(f[2])
        if r == "eq":
            x, y = d; g = f[2][1]
            return f == ("imp", ("eq", x, y), ("imp", g, put(g, x, y))) and x == base(x) != "o"
        if r == "sub": return d[1] == base(d[1]) != "o" and f == put(L(d[0]), d[1], d[2])
        if r == "ren": return norm(L(d[0])) == norm(f)
        if r == "ind": return d[2] == base(d[2]) != "o" and L(d[0]) == put(f, d[2], "o") and L(d[1]) == ("imp", f, put(f, d[2], d[2] + "'"))
    except (ValueError, TypeError, IndexError):
        return False
    return False


def check(lines, goal, allowed):
    """every line right, the last one is the goal, the hypotheses are the allowed ones"""
    bad = [i for i in range(len(lines)) if not ok(lines, i)]
    hy = {f for f, r, _ in lines if r == "hyp"}
    return not bad and lines[-1][0] == P(goal) and hy <= {P(h) for h in allowed}


class Proof:
    def __init__(s): s.lines = []
    def add(s, f, r, *d): s.lines.append((P(f), r, d)); return len(s.lines) - 1
    def f(s, i): return s.lines[i][0]
    def hyp(s, f): return s.add(f, "hyp")
    def mp(s, i, j): return s.add(s.f(j)[2], "mp", i, j)
    def by(s, goal, *refs):
        """goal follows propositionally from the lines refs"""
        g = P(goal)
        for i in reversed(refs): g = ("imp", s.f(i), g)
        n = s.add(g, "taut")
        for i in refs: n = s.mp(i, n)
        return n
    def exax(s, x, F, t): return s.add(imp(put(P(F), x, t), ("ex", x, P(F))), "exax", t)
    def allax(s, x, F, t): return s.add(imp(("all", x, P(F)), put(P(F), x, t)), "allax", t)
    def ex(s, x, i): g = s.f(i); return s.add(imp(("ex", x, g[1]), g[2]), "ex", i)
    def all(s, x, i): g = s.f(i); return s.add(imp(g[1], ("all", x, g[2])), "all", i)
    def eq(s, x, y, F): return s.add(imp(("eq", x, y), imp(P(F), put(P(F), x, y))), "eq", x, y)
    def sub(s, i, x, t): return s.add(put(s.f(i), x, t), "sub", i, x, t)
    def ren(s, i, f): return s.add(f, "ren", i)
    def ind(s, i, j, n): return s.add(s.f(j)[1], "ind", i, j, n)
