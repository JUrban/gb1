"""Page reader and derivation checker for pages 59-62 (a: free variables a b c d, bound x y z; 0 -> zero, 1 -> one)."""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from logic import parse, show, follows, valid_upto, satisfiable_upto, _f
BOUND = {"x", "y", "z"}


def tok(page, row, n):
    """Token n of a row of text.md, sign for sign."""
    for line in open(os.path.join(ROOT, f"page{page:03d}", "text.md"), encoding="utf-8"):
        if line.startswith(f"r{row:02d} |"):
            p = re.split(r"(?:^| )(\d+):", line.split("|", 2)[2].rstrip("\n"))
            return dict(zip(map(int, p[1::2]), (s.strip() for s in p[2::2])))[n]
    raise KeyError((page, row, n))


def tex(s):
    """His predicate formulas -> checker's syntax tree.  A quantifier binds the shortest following formula.
    Gothic and Latin capitals of the same letter are the same name.  Raises ValueError if ill-formed."""
    s = re.sub(r"^[^$]*\$|\$[^$]*$", "", s)
    s = s.replace(r"\underline{", "{").replace(r"\overset{**}{(x)}", "(x)")
    s = re.sub(r"\\mathfrak\{([A-Z])\}", r"\1", s); s = re.sub(r"\\fr([A-Z])", r"\1", s)
    s = s.replace(r"\seq", ">").replace(r"\to", ">").replace(r"\&", "&").replace(r"\vee", "|")
    s = s.replace(r"\overline", "~").replace("0", "zero").replace("1", "one").rstrip(". ,")
    t = re.findall(r"zero|one|[A-Za-z]|[>&|~(){}<=,.]", s)
    if "".join(t) != re.sub(r"\s", "", s): raise ValueError("unread sign in " + s)
    i = [0]
    pk = lambda k=0: t[i[0] + k] if i[0] + k < len(t) else None
    def take(x=None):
        c = pk()
        if c is None or (x and c != x): raise ValueError(f"ill-formed: wanted {x}, found {c}")
        i[0] += 1; return c
    def unit():
        c = pk()
        if c == "~": take(); return ("not", unit())
        if c == "{": take(); f = imp(); take("}"); return f
        if c == "(" and pk(1) in BOUND and pk(2) == ")":
            take(); v = take(); take(); return ("all", v, unit())
        if c == "(" and pk(1) == "E":
            take(); take(); v = take(); take(")"); return ("ex", v, unit())
        if c == "(": take(); f = imp(); take(")"); return f
        c = take()
        if c[0].isupper():
            if pk() == "(":
                take(); a = [take()]
                while pk() == ",": take(); a.append(take())
                take(")"); return ("pred", c, tuple(a))
            return ("var", c)
        r = take()
        if r == "=": return ("eq", c, take())
        if r == "<": return ("pred", "Lt", (c, take()))
        raise ValueError(f"ill-formed at {c}{r}")
    def level(sub, op, name):
        f = sub()
        while pk() == op: take(); f = (name, f, sub())
        return f
    con = lambda: level(unit, "&", "and")
    dis = lambda: level(con, "|", "or")
    def imp():
        f = dis()
        if pk() == ">": take(); return ("imp", f, imp())
        return f
    f = imp()
    if pk() is not None: raise ValueError("left over: " + "".join(t[i[0]:]))
    return f


def ren(f, m):
    """Replace free occurrences of individual symbols (m: old -> new)."""
    f = _f(f); k = f[0]
    if k == "var": return f
    if k == "pred": return (k, f[1], tuple(m.get(a, a) for a in f[2]))
    if k == "eq": return (k, m.get(f[1], f[1]), m.get(f[2], f[2]))
    if k in ("all", "ex"): return (k, f[1], ren(f[2], {a: b for a, b in m.items() if a != f[1]}))
    return (k,) + tuple(ren(g, m) for g in f[1:])


def syms(f):
    f = _f(f); k = f[0]
    if k == "var": return set()
    if k == "pred": return set(f[2])
    if k == "eq": return {f[1], f[2]}
    if k in ("all", "ex"): return {f[1]} | syms(f[2])
    return set().union(*(syms(g) for g in f[1:]))


def wff(f, bound=()):
    """Formation rule of page 63: bound letters only inside their quantifier, and (x)F(x) only if x is not yet in F(a)."""
    f = _f(f); k = f[0]
    if k == "var": return True
    if k in ("pred", "eq"):
        return all(a not in BOUND or a in bound for a in (f[2] if k == "pred" else f[1:]))
    if k in ("all", "ex"):
        def binds(g): return g[0] in ("all", "ex") and (g[1] == f[1] or binds(g[2])) or \
            g[0] in ("not", "and", "or", "imp", "iff") and any(binds(h) for h in g[1:])
        return f[1] in BOUND and f[1] not in bound and not binds(f[2]) and wff(f[2], tuple(bound) + (f[1],))
    return all(wff(g, bound) for g in f[1:])


def alpha(f, g, e=()):
    f, g = _f(f), _f(g)
    if f[0] != g[0]: return False
    k = f[0]
    if k in ("all", "ex"): return alpha(f[2], g[2], ((f[1], g[1]),) + tuple(e))
    def same(a, b):
        for p, q in e:
            if a == p or b == q: return a == p and b == q
        return a == b
    if k == "var": return f == g
    if k == "pred": return f[1] == g[1] and len(f[2]) == len(g[2]) and all(map(same, f[2], g[2]))
    if k == "eq": return same(f[1], g[1]) and same(f[2], g[2])
    return all(alpha(p, q, e) for p, q in zip(f[1:], g[1:]))


def skel(f, d):
    """Propositional skeleton: everything that is not a connective becomes a letter."""
    f = _f(f)
    if f[0] in ("not", "and", "or", "imp", "iff"): return (f[0],) + tuple(skel(g, d) for g in f[1:])
    return ("var", d.setdefault(f, f"P{len(d)}"))


def tautc(prem, g):
    d = {}; return follows([skel(p, d) for p in prem], skel(g, d))


def init(f):
    """Instance of (x)A(x)->A(a) or A(a)->(Ex)A(x), up to the names of the variables.  A(r) is read off the quantified side."""
    f = _f(f)
    if f[0] != "imp": return False
    q, i = (f[1], f[2]) if f[1][0] == "all" else (f[2], f[1])
    if q[0] != ("all" if q is f[1] else "ex"): return False
    return any(ren(q[2], {q[1]: t}) == i for t in syms(i) - BOUND)


def schema(p, c, a="a", x="x"):
    """The two schemata, with the letters a and x exactly as stated, and the proviso: '' if the step is right, else why not."""
    p, c = _f(p), _f(c)
    if p[0] != "imp" or c[0] != "imp": return "no implication"
    if c[2][0] == "all" and p[1] == c[1]: q, b, side = c[2], p[2], p[1]
    elif c[1][0] == "ex" and p[2] == c[2]: q, b, side = c[1], p[1], p[2]
    else: return "not of the form of the schema"
    if q[1] != x: return f"binds {q[1]}, schema has {x}"
    if x in syms(b): return f"{x} occurs in the premise already"
    if ren(q[2], {x: a}) != b: return "body does not match"
    if a in syms(side): return f"{a} occurs in the other member"
    if a in syms(q[2]): return f"{a} left at another place"
    return ""


def bad(steps):
    """steps: (name, formula, rule, premises...).  '' if every step is right, else the first fault."""
    L = {}
    for n, f, rule, *ps in steps:
        f = _f(f); P = [L[p] for p in ps if isinstance(p, str)]; m = next((p for p in ps if isinstance(p, dict)), None)
        if not wff(f): return f"{n}: not a formula"
        ok = {"given": lambda: "", "taut": lambda: "" if tautc(P, f) else "does not follow",
              "init": lambda: "" if init(f) else "no instance of the initial formula",
              "mp": lambda: "" if P[1] == ("imp", P[0], f) else "no detachment",
              "schema": lambda: schema(P[0], f),
              "subst": lambda: "" if ren(P[0], m) == f and not BOUND & set(m) and not BOUND & set(m.values()) else "no substitution",
              "rename": lambda: "" if alpha(P[0], f) else "no renaming"}[rule]()
        if ok: return f"{n}: {ok}"
        L[n] = f
    return ""
