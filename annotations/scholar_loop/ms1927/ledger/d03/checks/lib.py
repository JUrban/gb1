"""Small prover (equational search) and helpers for pages 7-10."""
import ast, itertools
from fractions import Fraction as Q

def term(s):
    """'a+(b+c)' -> tuple term; s(x) is the successor x'."""
    def go(n):
        if isinstance(n, ast.BinOp): return ({ast.Add: '+', ast.Mult: '*'}[type(n.op)], go(n.left), go(n.right))
        if isinstance(n, ast.Call): return ('s', go(n.args[0]))
        if isinstance(n, ast.Name): return n.id
        if isinstance(n, ast.Constant): return str(n.value)
        raise ValueError(s)
    return go(ast.parse(s.strip(), mode='eval').body)
def eq(s): l, r = s.split('='); return term(l), term(r)
def size(t): return 1 if isinstance(t, str) else 1 + sum(map(size, t[1:]))
def names(t):
    if isinstance(t, str): return set() if t == '1' else {t}
    return set().union(*map(names, t[1:]))
def sub(t, m):
    if isinstance(t, str): return m.get(t, t)
    return (t[0],) + tuple(sub(x, m) for x in t[1:])
def match(p, t, m, vs):
    if isinstance(p, str):
        if p in vs:
            if p in m: return m if m[p] == t else None
            m = dict(m); m[p] = t; return m
        return m if p == t else None
    if isinstance(t, str) or p[0] != t[0] or len(p) != len(t): return None
    for x, y in zip(p[1:], t[1:]):
        m = match(x, y, m, vs)
        if m is None: return None
    return m
def steps(t, rules):
    for l, r, vs in rules:
        m = match(l, t, {}, vs)
        if m is not None: yield sub(r, m)
    if not isinstance(t, str):
        for i in range(1, len(t)):
            for u in steps(t[i], rules): yield t[:i] + (u,) + t[i + 1:]
def rules(general=(), ground=()):
    """general: equations whose letters are variables; ground: letters are fixed. Both directions."""
    out = []
    for g, fixed in [(x, False) for x in general] + [(x, True) for x in ground]:
        l, r = eq(g) if isinstance(g, str) else g
        for p, q in ((l, r), (r, l)):
            vs = frozenset() if fixed else frozenset(names(p))
            if fixed or names(q) <= vs: out.append((p, q, vs))
    return out
def prove(goal, general=(), ground=(), extra=4, cap=60000):
    """Two-sided breadth-first search for a chain of replacements; its length, or None within the bound."""
    l, r = eq(goal) if isinstance(goal, str) else goal
    if l == r: return 0
    R = rules(general, ground); lim = max(size(l), size(r)) + extra
    A, B = {l}, {r}; fa, fb = {l}, {r}; n = 0
    while fa and fb and len(A) + len(B) < cap:
        n += 1
        if len(fa) > len(fb): A, B, fa, fb = B, A, fb, fa
        new = set()
        for t in fa:
            for u in steps(t, R):
                if u not in A and size(u) <= lim: A.add(u); new.add(u)
        if new & B: return n
        fa = new
    return None

DEFS = ["a+1=s(a)", "a+s(n)=s(a+n)", "a*1=a", "a*s(n)=a*n+a"]          # page 6
LAWS = [("a+(b+c)=(a+b)+c", 'c'), ("1+a=a+1", 'a'), ("a+b=b+a", 'a'), ("a*(b+c)=a*b+a*c", 'c'),
        ("a*(b*c)=(a*b)*c", 'c'), ("1*a=a*1", 'a'), ("s(a)*b=a*b+b", 'b'), ("a*b=b*a", 'a')]   # page 7
def induct(i, var, cap=60000):
    """law i by induction on var from the definitions and the laws before it (other letters fixed in the hypothesis)."""
    l, r = eq(LAWS[i][0]); prev = DEFS + [x for x, _ in LAWS[:i]]
    b = prove((sub(l, {var: '1'}), sub(r, {var: '1'})), prev, cap=cap)
    s = prove((sub(l, {var: ('s', var)}), sub(r, {var: ('s', var)})), prev, [(l, r)], cap=cap) if b is not None else None
    return b, s

def ev(t, e):
    if isinstance(t, str): return e[t] if t in e else int(t)
    if t[0] == 's': return ev(t[1], e) + 1
    x, y = ev(t[1], e), ev(t[2], e); return x + y if t[0] == '+' else x * y
def identity(e, n=5):
    l, r = e; ns = sorted(names(l) | names(r))
    return all(ev(l, d) == ev(r, d) for v in itertools.product(range(1, n + 1), repeat=len(ns)) for d in [dict(zip(ns, v))])
def mutants(t, letters='abc1'):
    """all terms with one sign read otherwise: a letter, + for . , a prime added to a letter or lost."""
    if isinstance(t, str):
        for x in letters:
            if x != t: yield x
        yield ('s', t); return
    if t[0] == 's': yield t[1]
    else: yield ({'+': '*', '*': '+'}[t[0]],) + t[1:]
    for i in range(1, len(t)):
        for u in mutants(t[i], letters): yield t[:i] + (u,) + t[i + 1:]
def eqmut(e): return sorted({(u, e[1]) for u in mutants(e[0])} | {(e[0], u) for u in mutants(e[1])}, key=str)

def fm(ineqs):
    """Fourier-Motzkin: is the system of (coeffs dict, strict) meaning sum coeffs*x > 0 (or >= 0) unsolvable?"""
    S = [({k: Q(v) for k, v in c.items() if v}, s) for c, s in ineqs]
    for v in sorted({k for c, _ in S for k in c}):
        P = [x for x in S if x[0].get(v, 0) > 0]; N = [x for x in S if x[0].get(v, 0) < 0]
        S = [x for x in S if not x[0].get(v, 0)]
        for (p, s), (n, t) in itertools.product(P, N):
            c = {k: p.get(k, Q(0)) / p[v] - n.get(k, Q(0)) / n[v] for k in set(p) | set(n)}
            S.append(({k: x for k, x in c.items() if x}, s or t))
        if any(not c and s for c, s in S): return True
    return any(not c and s for c, s in S)
def gt(x, y, strict=True):
    c = dict(x)
    for k, v in y.items(): c[k] = c.get(k, 0) - v
    return c, strict

def nonempty(xs):
    xs = list(xs)
    for k in range(1, len(xs) + 1): yield from itertools.combinations(xs, k)
def relations(n):
    P = list(itertools.product(range(n), repeat=2))
    for b in itertools.product((0, 1), repeat=len(P)): yield {p for p, x in zip(P, b) if x}
def strict(R, n):
    return all((x, x) not in R for x in range(n)) and all((x, w) in R for x, y in R for z, w in R if y == z)

# models of the magnitudes: positive rationals, positive integers, dyadics, pairs (p,q) in lexicographic order
QS = [Q(p, q) for p in range(1, 7) for q in range(1, 5)]
LEX = [(Q(p), Q(q, 2)) for p in range(0, 3) for q in range(-3, 4) if p > 0 or q > 0]
def ladd(x, y): return (x[0] + y[0], x[1] + y[1])
def lsub(x, y): return (x[0] - y[0], x[1] - y[1])
LZ = (Q(0), Q(0))
