"""Complete decision of sentences about the natural numbers with +, <, = and divisibility by fixed numbers (Cooper).
Formula: True/False, ("lt",t) t<0, ("dv",d,t) d|t, ("nd",d,t), ("and",[..]), ("or",[..]), ("not",f), ("ex",v,f), ("all",v,f)."""
from math import gcd
def T(c=0, **k): return (tuple(sorted((a, b) for a, b in k.items() if b)), c)
def add(s, t, m=1):
    d = dict(s[0])
    for a, b in t[0]: d[a] = d.get(a, 0) + m * b
    return (tuple(sorted((a, b) for a, b in d.items() if b)), s[1] + m * t[1])
def mul(s, m): return (tuple((a, b * m) for a, b in s[0]) if m else (), s[1] * m)
def lt(s, t): return lt0(add(s, t, -1))
def lt0(t):
    if not t[0]: return t[1] < 0
    g = 0
    for _, b in t[0]: g = gcd(g, b)
    return ("lt", (tuple((a, b // g) for a, b in t[0]), -((-t[1] - 1) // g) - 1))
def eq(s, t): return And(lt(s, add(t, T(1))), lt(t, add(s, T(1))))
def dv(d, t, neg=False):
    t = (tuple((a, b % d) for a, b in t[0] if b % d), t[1] % d)
    if not t[0] or d == 1: return (t[1] % d == 0) != neg
    return ("nd" if neg else "dv", d, t)
def junct(k, fs):
    out = {}; stop = k == "or"
    for f in fs:
        if f is stop: return stop
        if f is (not stop): continue
        for g in (f[1] if f[0] == k else [f]): out[g] = 1
    if not out: return not stop
    return next(iter(out)) if len(out) == 1 else (k, tuple(out))
def And(*f): return junct("and", f)
def Or(*f): return junct("or", f)
def Not(f):
    if isinstance(f, bool): return not f
    k = f[0]
    if k == "lt": return lt0(add(T(-1), f[1], -1))
    if k == "dv": return ("nd",) + f[1:]
    if k == "nd": return ("dv",) + f[1:]
    if k in ("and", "or"): return junct("or" if k == "and" else "and", [Not(g) for g in f[1]])
def Imp(a, b): return Or(Not(a), b)
def sub(f, x, t, lam):
    """put t for lam*x"""
    if isinstance(f, bool): return f
    if f[0] in ("and", "or"): return junct(f[0], [sub(g, x, t, lam) for g in f[1]])
    s = f[-1]; c = dict(s[0]).get(x, 0)
    if not c: return f
    m = lam // abs(c); r = add(mul((tuple(p for p in s[0] if p[0] != x), s[1]), m), t, 1 if c > 0 else -1)
    return lt0(r) if f[0] == "lt" else dv(f[1] * m, r, f[0] == "nd")
def atoms(f, x):
    if isinstance(f, bool): return
    if f[0] in ("and", "or"):
        for g in f[1]: yield from atoms(g, x)
    elif dict(f[-1][0]).get(x): yield f
def low(f, x):
    """f for x below every bound"""
    if isinstance(f, bool): return f
    if f[0] in ("and", "or"): return junct(f[0], [low(g, x) for g in f[1]])
    c = dict(f[-1][0]).get(x, 0)
    return c > 0 if f[0] == "lt" and c else f
def Ex(x, f):
    """there is a natural number x"""
    f = And(lt(T(-1), T(**{x: 1})), f)
    if f is False: return False
    if f[0] == "or": return Or(*[Ex(x, g) for g in f[1]])
    if f[0] == "and":
        o = next((g for g in f[1] if g[0] == "or" and any(True for _ in atoms(g, x))), None)
        if o and len(o[1]) <= 6: return Or(*[Ex(x, And(g, *[h for h in f[1] if h is not o])) for g in o[1]])
    A = list(atoms(f, x)); lam = 1
    for a in A: c = abs(dict(a[-1][0])[x]); lam = lam * c // gcd(lam, c)
    dl = lam; B = {}
    for a in A:
        c = dict(a[-1][0])[x]; m = lam // abs(c)
        if a[0] == "lt":
            if c < 0: B[mul((tuple(p for p in a[-1][0] if p[0] != x), a[-1][1]), m)] = 1
        else: dl = dl * a[1] * m // gcd(dl, a[1] * m)
    out = []
    g = low(f, x)                          # f has the bound x >= 0, so this part is False
    for j in range(1, dl + 1):
        if g is not False: out.append(And(sub(g, x, T(j), lam), dv(lam, T(j))))
        for b in B: s = add(b, T(j)); out.append(And(dv(lam, s), sub(f, x, s, lam)))
    return Or(*out)
def All(x, f): return Not(Ex(x, Not(f)))
def ExN(vs, f):
    for v in reversed(vs.split()): f = Ex(v, f)
    return f
def AllN(vs, f): return Not(ExN(vs, Not(f)))
V = lambda n: T(**{n: 1})

# the clauses for a relation given by a rule R(s,t) -> formula
def clauses(R):
    x, y, z, u, v = map(V, "xyzuv")
    return {
        "irr": All("x", Not(R(x, x))),
        "tra": AllN("x y z", Imp(And(R(x, y), R(y, z)), R(x, z))),
        "tot": All("x", Ex("y", R(x, y))),
        "non": Ex("x", All("y", Not(R(y, x)))),
        "umk": AllN("u x y", Imp(And(R(x, u), R(y, u)), eq(x, y))),
        "ein": AllN("x u v", Imp(And(R(x, u), R(x, v)), eq(u, v))),
        "W": AllN("x y u v", Imp(And(R(x, u), R(y, u), R(v, x)), R(v, y))),
    }
