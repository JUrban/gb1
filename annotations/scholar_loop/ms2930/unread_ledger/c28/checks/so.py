"""Second-order checker for finite domains (tools/logic.py cannot bind predicate or formula variables).

Syntax as in tools/logic.py ( ~ & | -> <-> all ex ), but quantifiers bind ONLY the next unit, as on Bernays's page:
  all x. F(x) -> Q   is  (all x. F(x)) -> Q.   "|" binds closer than "&", as on his page.
Lower-case names: things.  Upper-case names: types given by the caller:
  0 formula variable, 1 2 ... predicate with so many places, ("F", t1, ...) a schematic formula letter whose
  arguments are values of the types t1 ... ("i" for a thing).
An argument may itself be a formula (type 0) or a bare predicate name.
"""
import itertools, re, time
TOK = re.compile(r"\s*(<->|->|[~&|(),.=]|[A-Za-z0-9_']+)")


def parse(s):
    t = []; i = 0; s = s.strip()
    while i < len(s):
        m = TOK.match(s, i)
        if not m: raise ValueError("cannot read " + s[i:])
        t.append(m.group(1)); i = m.end()
    p = [0]
    pk = lambda: t[p[0]] if p[0] < len(t) else None

    def tk(x=None):
        y = pk()
        if y is None or (x and x != y): raise ValueError(f"expected {x} at token {p[0]} of {s}")
        p[0] += 1; return y

    def iff():
        f = imp()
        while pk() == "<->": tk(); f = ("iff", f, imp())
        return f

    def imp():
        f = con()
        if pk() == "->": tk(); return ("imp", f, imp())
        return f

    def con():
        f = dis()
        while pk() == "&": tk(); f = ("and", f, dis())
        return f

    def dis():
        f = un()
        while pk() == "|": tk(); f = ("or", f, un())
        return f

    def un():
        if pk() == "~": tk(); return ("not", un())
        if pk() in ("all", "ex"):
            q = tk(); v = tk(); tk("."); return (q, v, un())
        if pk() == "(":
            tk(); f = iff(); tk(")"); return f
        n = tk()
        if not re.match(r"[A-Za-z0-9]", n): raise ValueError(f"unexpected {n} in {s}")
        if pk() == "(":
            tk(); a = [iff()]
            while pk() == ",": tk(); a.append(iff())
            tk(")"); return ("ap", n, tuple(a))
        if pk() == "=": tk(); return ("eq", ("nm", n), ("nm", tk()))
        return ("nm", n)
    f = iff()
    if p[0] != len(t): raise ValueError(f"left over at token {p[0]} of {s}")
    return f


def free(f, b=()):
    k = f[0]
    if k == "nm": return set() if f[1] in b else {f[1]}
    if k in ("all", "ex"): return free(f[2], b + (f[1],))
    if k == "ap":
        r = set() if f[1] in b else {f[1]}
        for a in f[2]: r |= free(a, b)
        return r
    r = set()
    for a in f[1:]: r |= free(a, b)
    return r


def values(t, n, memo={}):
    if (t, n) in memo: return memo[t, n]
    if t == "i": r = list(range(n))
    elif t == 0: r = [False, True]
    else:
        args = ["i"] * t if isinstance(t, int) else list(t[1:])
        keys = list(itertools.product(*[values(a, n) for a in args]))
        if len(keys) > 16: raise ValueError("too many values")
        r = [frozenset(k for k, z in zip(keys, bits) if z) for bits in itertools.product((False, True), repeat=len(keys))]
    memo[t, n] = r
    return r


def ty(v, T): return T[v] if v in T else ("i" if not v[0].isupper() else 0)


def ev(f, e, n, T):
    k = f[0]
    if k == "nm": return e[f[1]]
    if k == "ap": return tuple(ev(a, e, n, T) for a in f[2]) in e[f[1]]
    if k == "eq": return ev(f[1], e, n, T) == ev(f[2], e, n, T)
    if k == "not": return not ev(f[1], e, n, T)
    if k == "and": return ev(f[1], e, n, T) and ev(f[2], e, n, T)
    if k == "or": return ev(f[1], e, n, T) or ev(f[2], e, n, T)
    if k == "imp": return (not ev(f[1], e, n, T)) or ev(f[2], e, n, T)
    if k == "iff": return ev(f[1], e, n, T) == ev(f[2], e, n, T)
    it = (ev(f[2], {**e, f[1]: v}, n, T) for v in values(ty(f[1], T), n))
    return all(it) if k == "all" else any(it)


def counter(s, T, n):
    """None if s holds in every domain of 1..n things, else (size, countermodel)."""
    f = parse(s) if isinstance(s, str) else s
    names = sorted(free(f)); t0 = time.time()
    for d in range(1, n + 1):
        for vs in itertools.product(*[values(ty(v, T), d) for v in names]):
            e = dict(zip(names, vs))
            if not ev(f, e, d, T): return d, {k: (sorted(v) if isinstance(v, frozenset) else v) for k, v in e.items()}
            if time.time() - t0 > 20: raise ValueError("over the time bound")
    return None


def sub_pred(f, name, params, body):
    """Put body (with params as named variables) for the predicate/formula variable `name`, free occurrences."""
    k = f[0]
    if k == "nm": return body if (f[1] == name and not params) else f
    if k == "ap":
        a = tuple(sub_pred(x, name, params, body) for x in f[2])
        if f[1] == name:
            return ren(body, dict(zip(params, a)))
        return ("ap", f[1], a)
    if k in ("all", "ex"):
        if f[1] == name: return f
        if f[1] in free(body) - set(params): raise ValueError("a variable would be captured")
        return (k, f[1], sub_pred(f[2], name, params, body))
    return (k,) + tuple(sub_pred(x, name, params, body) for x in f[1:])


def ren(f, m):
    """Put terms/names for free names."""
    k = f[0]
    if k == "nm": return m.get(f[1], f)
    if k == "ap": return ("ap", m[f[1]][1] if f[1] in m else f[1], tuple(ren(a, m) for a in f[2]))
    if k in ("all", "ex"):
        m2 = {a: b for a, b in m.items() if a != f[1]}
        if any(f[1] in free(b) for a, b in m2.items() if a in free(f[2])): raise ValueError("captured")
        return (k, f[1], ren(f[2], m2))
    return (k,) + tuple(ren(a, m) for a in f[1:])


def alpha(f, m=None, c=None):
    """Bound names numbered in order: equality of alpha(f) and alpha(g) is equality up to bound letters."""
    m = m or {}; c = c if c is not None else [0]
    k = f[0]
    if k == "nm": return ("nm", m.get(f[1], f[1]))
    if k == "ap": return ("ap", m.get(f[1], f[1]), tuple(alpha(a, m, c) for a in f[2]))
    if k in ("all", "ex"):
        c[0] += 1; v = ("#P" if f[1][0].isupper() else "#i") + str(c[0])   # the two sorts of variables stay apart
        return (k, v, alpha(f[2], {**m, f[1]: v}, c))
    return (k,) + tuple(alpha(a, m, c) for a in f[1:])


def same(f, g):
    P = lambda s: parse(s) if isinstance(s, str) else s
    return alpha(P(f)) == alpha(P(g))


def bind(f, order, q="all"):
    """Bind the free names of f in the given order (outermost first): the step 'Bindung freier Variablen'."""
    for v in reversed(order): f = (q, v, f)
    return f
