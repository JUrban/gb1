"""Terms with ' (successor), d( ) and d( , ) (his delta), +, functions and eps(x, F): what tools/logic.py lacks.
Syntax: as in logic.py, with every bracket of "or" beside "and" written out; all x. F, ex x. F, exf f. F (function
variable); s!=t, s<t, s<=t.  Letters with ( ) are predicates in formula position, functions in term position."""
import re, itertools
TOK = re.compile(r"\s*(<->|->|!=|<=|[~&|(),.=<+']|[A-Za-z][A-Za-z0-9_]*|0)")
ARITY = {}

def parse(s):
    toks = []; i = 0; s = s.strip()
    while i < len(s):
        m = TOK.match(s, i)
        if not m: raise ValueError("cannot read " + s[i:i+10])
        toks.append(m.group(1)); i = m.end()
    p = [0]; ar = {}
    def pk(k=0): return toks[p[0]+k] if p[0]+k < len(toks) else None
    def tk(t=None):
        x = pk()
        if x is None or (t and x != t): raise ValueError(f"expected {t or 'more'}, found {x} at sign {p[0]+1}")
        p[0] += 1; return x
    def iff():
        f = imp()
        while pk() == "<->": tk(); f = ("iff", f, imp())
        return f
    def imp():
        f = dis()
        if pk() == "->": tk(); return ("imp", f, imp())
        return f
    def dis():
        f = con()
        while pk() == "|": tk(); f = ("or", f, con())
        return f
    def con():
        f = un()
        while pk() == "&": tk(); f = ("and", f, un())
        return f
    def un():
        x = pk()
        if x == "~": tk(); return ("not", un())
        if x in ("all", "ex", "exf"): tk(); v = tk(); tk("."); return (x, v, iff())
        if x and x[0].isupper():
            tk(); a = args() if pk() == "(" else ()
            if ar.setdefault(x, len(a)) != len(a): raise ValueError(f"{x} with {ar[x]} and with {len(a)} arguments")
            return ("pred", x, a)
        if x == "(":
            q = p[0]
            try:
                tk(); f = iff(); tk(")")
                if pk() not in ("=", "!=", "<", "<=", "+", "'"): return f
            except ValueError: pass
            p[0] = q
        l = term(); o = tk()
        if o not in ("=", "!=", "<", "<="): raise ValueError(f"no relation sign but {o}")
        r = term()
        return {"=": ("eq", l, r), "!=": ("not", ("eq", l, r)), "<": ("lt", l, r), "<=": ("le", l, r)}[o]
    def args():
        tk("("); a = [term()]
        while pk() == ",": tk(); a.append(term())
        tk(")"); return tuple(a)
    def term():
        t = post()
        while pk() == "+": tk(); t = ("fn", "+", (t, post()))
        return t
    def post():
        x = tk()
        if x == "(": t = term(); tk(")")
        elif x == "0": t = ("fn", "0", ())
        elif x == "eps": tk("("); v = tk(); tk(","); f = iff(); tk(")"); t = ("eps", v, f)
        elif x[0].islower(): t = ("fn", x, args()) if pk() == "(" else ("v", x)
        else: raise ValueError(f"no term at {x}")
        while pk() == "'": tk(); t = ("fn", "s", (t,))
        return t
    f = iff()
    if p[0] != len(toks): raise ValueError(f"left over from sign {p[0]+1}: {pk()}")
    return f

def F(x): return parse(x) if isinstance(x, str) else x
def T(x): return parse(x + "=0")[1] if isinstance(x, str) else x

def free(f):
    k = f[0]
    if k == "v": return {f[1]}
    if k in ("fn", "pred"): return set().union(*[free(a) for a in f[2]])
    if k in ("all", "ex", "eps"): return free(f[2]) - {f[1]}
    if k == "exf": return free(f[2])
    return set().union(*[free(a) for a in f[1:]])

def sub(f, m):
    """simultaneous substitution of terms for free variables; refuses a capture"""
    k = f[0]
    if k == "v": return m.get(f[1], f)
    if k in ("fn", "pred"): return (k, f[1], tuple(sub(a, m) for a in f[2]))
    if k in ("all", "ex", "eps"):
        m2 = {v: t for v, t in m.items() if v != f[1] and v in free(f[2])}
        for t in m2.values():
            if f[1] in free(t): raise ValueError("capture of " + f[1])
        return (k, f[1], sub(f[2], m2))
    if k == "exf": return (k, f[1], sub(f[2], m))
    return (k,) + tuple(sub(a, m) for a in f[1:])

def inst(f, kind, name, params, body):
    """put body (in params) for the predicate ("pred") or function ("fn") name"""
    f = F(f); k = f[0]
    if k == "v": return f
    if k in ("fn", "pred"):
        a = tuple(inst(x, kind, name, params, body) for x in f[2])
        return sub(body, dict(zip(params, a))) if (k, f[1]) == (kind, name) else (k, f[1], a)
    if k in ("all", "ex", "eps", "exf"):
        return (k, f[1], inst(f[2], kind, name, params, body))
    return (k,) + tuple(inst(a, kind, name, params, body) for a in f[1:])

def unfold(f):
    """(a)A := A eps_a not-A,  (Ea)A := A eps_a A"""
    k = f[0]
    if k == "v": return f
    if k in ("fn", "pred"): return (k, f[1], tuple(unfold(a) for a in f[2]))
    if k == "ex": b = unfold(f[2]); return sub(b, {f[1]: ("eps", f[1], b)})
    if k == "all": b = unfold(f[2]); return sub(b, {f[1]: ("eps", f[1], ("not", b))})
    if k in ("eps", "exf"): return (k, f[1], unfold(f[2]))
    return (k,) + tuple(unfold(a) for a in f[1:])

def ev(f, M, e):
    k = f[0]
    if k == "v": return e[f[1]]
    if k == "fn": return M["fn"][f[1]](*[ev(a, M, e) for a in f[2]])
    if k == "eps": return M["eps"][frozenset(d for d in M["dom"] if ev(f[2], M, {**e, f[1]: d}))]
    if k == "pred": return tuple(ev(a, M, e) for a in f[2]) in M["pred"][f[1]]
    if k == "eq": return ev(f[1], M, e) == ev(f[2], M, e)
    if k == "lt": return ev(f[1], M, e) < ev(f[2], M, e)
    if k == "le": return ev(f[1], M, e) <= ev(f[2], M, e)
    if k == "not": return not ev(f[1], M, e)
    if k == "and": return ev(f[1], M, e) and ev(f[2], M, e)
    if k == "or": return ev(f[1], M, e) or ev(f[2], M, e)
    if k == "imp": return (not ev(f[1], M, e)) or ev(f[2], M, e)
    if k == "iff": return ev(f[1], M, e) == ev(f[2], M, e)
    if k == "all": return all(ev(f[2], M, {**e, f[1]: d}) for d in M["dom"])
    if k == "ex": return any(ev(f[2], M, {**e, f[1]: d}) for d in M["dom"])
    if k == "exf":
        D = M["dom"]
        return any(ev(f[2], {**M, "fn": {**M["fn"], f[1]: dict(zip(D, v)).__getitem__}}, e)
                   for v in itertools.product(D, repeat=len(D)))
    raise ValueError(k)

def sig(f, bf=()):
    P, G, eps = {}, {}, False
    def go(f, bf):
        nonlocal eps
        k = f[0]
        if k == "v": return
        if k in ("fn", "pred"):
            if k == "pred": P[f[1]] = len(f[2])
            elif f[1] not in bf: G[f[1]] = len(f[2])
            for a in f[2]: go(a, bf)
        elif k in ("all", "ex", "eps"):
            eps = eps or k == "eps"; go(f[2], bf)
        elif k == "exf": go(f[2], bf + (f[1],))
        else:
            for a in f[1:]: go(a, bf)
    go(f, bf); return P, G, eps

def choices(n):
    D = range(n); subs = [frozenset(c) for r in range(n+1) for c in itertools.combinations(D, r)]
    for v in itertools.product(*[sorted(s) or list(D) for s in subs]): yield dict(zip(subs, v))

def counter(f, n):
    """first countermodel with 1..n things, over all predicates, functions, choice functions and values; else None"""
    f = F(f); P, G, eps = sig(f); fv = sorted(free(f))
    for k in range(1, n+1):
        D = list(range(k)); tup = {p: list(itertools.product(D, repeat=a)) for p, a in P.items()}
        for bits in itertools.product(*[itertools.product((0, 1), repeat=len(tup[p])) for p in P]):
            pr = {p: {t for t, b in zip(tup[p], bs) if b} for p, bs in zip(P, bits)}
            for g in itertools.product(*[itertools.product(D, repeat=k**a) for a in G.values()]):
                fn = {h: (lambda tb: lambda *x: tb[x])(dict(zip(itertools.product(D, repeat=G[h]), v))) for h, v in zip(G, g)}
                for ch in (choices(k) if eps else (None,)):
                    M = {"dom": D, "pred": pr, "fn": fn, "eps": ch}
                    for vs in itertools.product(D, repeat=len(fv)):
                        if not ev(f, M, dict(zip(fv, vs))): return k, pr, g, ch, dict(zip(fv, vs))
    return None

def delta(a, b=None):
    if b is None: return a - 1 if a else 0
    for _ in range(b): a = delta(a)         # his recursion, computed
    return a
NAT = {"dom": None, "pred": {}, "eps": None, "fn": {"0": lambda: 0, "s": lambda a: a+1, "+": lambda a, b: a+b, "d": delta}}

def nat_counter(f, n=12):
    f = F(f); fv = sorted(free(f))
    for vs in itertools.product(range(n+1), repeat=len(fv)):
        if not ev(f, NAT, dict(zip(fv, vs))): return dict(zip(fv, vs))
    return None

def mutants(f, letters=None):
    """every formula that differs from f in one free-standing small letter"""
    f = F(f); L = sorted(letters or free(f)); out = []
    def go(g, wrap):
        if g[0] == "v":
            out.extend(wrap(("v", x)) for x in L if x != g[1]); return
        if g[0] in ("fn", "pred"):
            for i, a in enumerate(g[2]): go(a, lambda x, i=i: wrap((g[0], g[1], g[2][:i] + (x,) + g[2][i+1:])))
        elif g[0] in ("all", "ex", "eps", "exf"): go(g[2], lambda x: wrap((g[0], g[1], x)))
        else:
            for i in range(1, len(g)): go(g[i], lambda x, i=i: wrap(g[:i] + (x,) + g[i+1:]))
    go(f, lambda x: x); return out

# --- sums, d( ) and d( , ) with letters: a term is (constant part k, sorted tuple of letters/blocked terms)
class Calc:
    """normal form of terms from his recursion d(a,0)=a, d(a,b')=d(d(a,b)), d0=0, d(a')=a, and the laws of + ;
    ih: a list (x, y, value) of d(x,y)=value allowed as hypotheses; lemmas: 'zero' d(0,c)=0, 'succ' d(a',b')=d(a,b),
    'canc' d(a+c,b+c)=d(a,b)."""
    def __init__(self, ih=(), lemmas=(), eqs=None):
        self.eqs = eqs or {}; self.lem = lemmas; self.ih = {}
        self.ih = {(self.nf(x), self.nf(y)): self.nf(v) for x, y, v in ih}
    def nf(self, t):
        t = T(t)
        if t[0] == "v":
            return self.nf(self.eqs[t[1]]) if t[1] in self.eqs else (0, (t[1],))
        o, a = t[1], [self.nf(x) for x in t[2]]
        if o == "0": return (0, ())
        if o == "s": return (a[0][0]+1, a[0][1])
        if o == "+": return (a[0][0]+a[1][0], tuple(sorted(a[0][1]+a[1][1], key=str)))
        return self.pred(a[0]) if len(a) == 1 else self.D(*a)
    def pred(self, x):
        if x[0]: return (x[0]-1, x[1])
        return x if not x[1] else (0, (("d", x),))
    def D(self, x, y):
        if (x, y) in self.ih: return self.ih[x, y]
        if y == (0, ()): return x
        if "zero" in self.lem and x == (0, ()): return x
        if "canc" in self.lem:
            X, Y = list(x[1]), list(y[1]); m = min(x[0], y[0])
            for u in list(X):
                if u in Y: X.remove(u); Y.remove(u)
            x2, y2 = (x[0]-m, tuple(X)), (y[0]-m, tuple(Y))
            if (x2, y2) != (x, y): return self.D(x2, y2)
        if "succ" in self.lem and x[0] and y[0]: return self.D((x[0]-1, x[1]), (y[0]-1, y[1]))
        if y[0]: return self.pred(self.D(x, (y[0]-1, y[1])))
        return (0, (("D", x, y),))
    def eq(self, s, t): return self.nf(s) == self.nf(t)
    def pos(self, t): return self.nf(t)[0] > 0
    def zero(self, t): return self.nf(t) == (0, ())
