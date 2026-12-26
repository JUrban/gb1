"""Reader of the page formulas (text.md, token by token), decision of one-place formulas, and a checker of single
inference steps with the rules in force on p. 72 (whole.md pp. 63-71)."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import logic
from logic import valid_upto, holds, show

TOK = re.compile(r"\\overline|\\sim|\\to|\\vee|\\&|\\mathfrak\{([A-Z])\}|\(E([xyz])\)|\(([xyz])\)|([A-Z])|([a-z])|([(){},])|\s+|\.")


def rd(tex):
    """LaTeX of text.md -> formula tree.  A quantifier or bar binds the next unit only; & before v before -> before ~;
    a chain of arrows without brackets is grouped to the right.  A bar over a quantifier alone negates all that follows it."""
    t = []; i = 0
    while i < len(tex):
        m = TOK.match(tex, i)
        if not m: raise ValueError(tex[i:i + 15])
        i = m.end(); s = m.group(0)
        if not s.strip() or s == ".": continue
        if m.group(1) or m.group(4): t.append(("P", m.group(1) or m.group(4)))
        elif m.group(2): t.append(("ex", m.group(2)))
        elif m.group(3): t.append(("all", m.group(3)))          # after a letter this is an argument, see args()
        else: t.append((s, None))
    p = [0]
    pk = lambda: t[p[0]][0] if p[0] < len(t) else None

    def nx(w=None):
        x = t[p[0]]
        if w and x[0] != w: raise ValueError(f"{w} expected, {x} found in {tex}")
        p[0] += 1; return x

    def args():
        if pk() == "all": return (nx()[1],)                      # A(x)
        if pk() in "abcxyz" if pk() and len(pk()) == 1 else False: return (nx()[0],)   # A a
        if pk() == "(" and p[0] + 1 < len(t) and t[p[0] + 1][0] in tuple("abcxyz"):
            nx(); a = [nx()[0]]
            while pk() == ",": nx(); a.append(nx()[0])
            nx(")"); return tuple(a)
        return None

    def at(name):
        a = args(); return ("pred", name, a) if a else ("var", name)

    def un():
        k = pk()
        if k in ("all", "ex"): q = nx(); return (q[0], q[1], un())
        if k == "P": return at(nx()[1])
        if k == "(": nx(); f = iff(); nx(")"); return f
        if k == "\\overline":
            nx(); nx("{")
            if pk() in ("all", "ex") and t[p[0] + 1][0] == "}":
                q = nx(); nx("}"); return ("not", (q[0], q[1], un()))
            f = iff(); nx("}")
            bars, g = 0, f
            while g[0] == "not": bars += 1; g = g[1]
            if g[0] == "var":                                     # bars over the letter, argument after them
                a = args()
                if a:
                    f = ("pred", g[1], a)
                    for _ in range(bars): f = ("not", f)
            return ("not", f)
        raise ValueError(f"{k} at {p[0]} in {tex}")

    def bin_(sub, sign, op):
        def go():
            f = sub()
            while pk() == sign: nx(); f = (op, f, sub())
            return f
        return go
    con = bin_(un, "\\&", "and"); dis = bin_(con, "\\vee", "or")

    def imp():
        f = dis()
        if pk() == "\\to": nx(); return ("imp", f, imp())
        return f
    iff = bin_(imp, "\\sim", "iff")
    f = iff()
    if p[0] != len(t): raise ValueError(f"rest unread in {tex}")
    return f


_T = {}


def tex(page, tok):
    """The LaTeX of token rNN.k of a page as it stands in text.md."""
    if page not in _T:
        _T[page] = {}
        for l in open(f"{ROOT}/page{page:03d}/text.md", encoding="utf8"):
            m = re.match(r"(r\d\d) \| [TM] \| (.*)", l)
            if m:
                for k, w in re.findall(r"(\d+):(\$[^$]*\$)", m.group(2)): _T[page][f"{m.group(1)}.{k}"] = w.strip("$")
    return _T[page][tok]


def F(page, tok, left=""):
    """Formula of a token; `left` = the left side understood where the row begins with an arrow or with ~."""
    return rd(left + " " + tex(page, tok))


def canon(f, b=()):
    k = f[0]
    if k == "var": return f
    if k == "pred": return ("pred", f[1], tuple(f"#{len(b) - 1 - max(i for i, v in enumerate(b) if v == a)}" if a in b else a for a in f[2]))
    if k in ("all", "ex"): return (k, canon(f[2], b + (f[1],)))
    return (k,) + tuple(canon(x, b) for x in f[1:])


same = lambda f, g: canon(f) == canon(g)


def free(f, b=()):
    if f[0] == "var": return set()
    if f[0] == "pred": return {a for a in f[2] if a not in b}
    if f[0] in ("all", "ex"): return free(f[2], b + (f[1],))
    return set().union(*[free(x, b) for x in f[1:]])


def inst(f, x, a):
    """f with a for the free x."""
    if f[0] == "var": return f
    if f[0] == "pred": return ("pred", f[1], tuple(a if v == x else v for v in f[2]))
    if f[0] in ("all", "ex"):
        if f[1] == x: return f
        assert f[1] != a, "capture"
        return (f[0], f[1], inst(f[2], x, a))
    return (f[0],) + tuple(inst(g, x, a) for g in f[1:])


def sub(f, m):
    """Substitution for formula variables: m = {"A": ("t", formula in t)} for A(.), {"B": formula} for B."""
    if f[0] == "var": return m.get(f[1], f) if not (f[1] in m and isinstance(m[f[1]][1], tuple) and m[f[1]][0] == "t") else f
    if f[0] == "pred":
        if f[1] in m and m[f[1]][0] == "t": return inst(m[f[1]][1], "t", f[2][0])
        return f
    if f[0] in ("all", "ex"):
        for v in m.values(): assert f[1] not in free(v[1] if v[0] == "t" else v), "capture"
        return (f[0], f[1], sub(f[2], m))
    return (f[0],) + tuple(sub(g, m) for g in f[1:])


def pc(prem, c):
    """c follows from the premises by the propositional calculus, quantified formulas and A(a) taken as units."""
    names = {}

    def ab(f):
        if f[0] in ("var", "pred", "all", "ex"): return ("var", names.setdefault(canon(f), f"p{len(names)}"))
        return (f[0],) + tuple(ab(x) for x in f[1:])
    return logic.follows([ab(p) for p in prem], ab(c))


def ax_all(c):
    """(x)M(x) -> M(t)"""
    return c[0] == "imp" and c[1][0] == "all" and any(same(inst(c[1][2], c[1][1], t), c[2]) for t in free(c[2]) | {"a"})


def ax_ex(c):
    return c[0] == "imp" and c[2][0] == "ex" and any(same(inst(c[2][2], c[2][1], t), c[1]) for t in free(c[1]) | {"a"})


def r_all(p, c, a):
    """from F1 -> (F2 -> ... M(a)) to F1 -> (F2 -> ... (x)M(x)); a not in the F and not left in (x)M(x) (p. 67: several antecedents)"""
    while c[0] == "imp" and p[0] == "imp" and same(c[1], p[1]):
        if a in free(c[1]): return False
        c, p = c[2], p[2]
    return c[0] == "all" and a not in free(c) and same(inst(c[2], c[1], a), p)


def r_ex(p, c, a):
    """from M(a) -> D to (Ex)M(x) -> D"""
    return (c[0] == p[0] == "imp" and c[1][0] == "ex" and a not in free(c) and same(c[2], p[2])
            and same(inst(c[1][2], c[1][1], a), p[1]))


def r_both(p, c, a):
    """(x) or (Ex) before both sides of an implication (p. 69) or an equivalence (p. 70)"""
    return (c[0] == p[0] and c[0] in ("imp", "iff") and c[1][0] == c[2][0] and c[1][0] in ("all", "ex") and a not in free(c)
            and same(inst(c[1][2], c[1][1], a), p[1]) and same(inst(c[2][2], c[2][1], a), p[2]))


def monadic(f):
    if f[0] == "pred": return {f[1]} if len(f[2]) == 1 else {None}
    if f[0] == "var": return set()
    if f[0] in ("all", "ex"): return monadic(f[2])
    return set().union(*[monadic(x) for x in f[1:]])


def decide(f, cap=2):
    """(valid?, words).  One-place letters only: domains of 1..2^k elements decide (k letters).  Otherwise evidence up to cap."""
    k = monadic(f); n = cap if None in k else 2 ** len(k)
    m = valid_upto(f, n)
    if m: return False, f"countermodel with {m[0]} element(s): {m[1]} {m[2] or ''}".replace("'", "")
    return True, (f"no countermodel up to {n}" if None in k else f"valid (decided by domains up to {n})")


def dual(f):
    """p. 69: sides of the implication exchanged, (x) with (Ex), & with v.  None for a nested implication or a bar."""
    sw = {"all": "ex", "ex": "all", "and": "or", "or": "and"}

    def d(g):
        if g[0] in ("var", "pred"): return g
        if g[0] not in sw: raise ValueError
        return (sw[g[0]], g[1], d(g[2])) if g[0] in ("all", "ex") else (sw[g[0]], d(g[1]), d(g[2]))
    try: return ("imp", d(f[2]), d(f[1])) if f[0] == "imp" else None
    except ValueError: return None


def mutants(f):
    """All formulas that differ in one sign: quantifier, & or v, -> or ~, one bar more or less."""
    sw = {"all": "ex", "ex": "all", "and": "or", "or": "and", "imp": "iff", "iff": "imp"}
    if f[0] == "not": yield f[1]
    else: yield ("not", f)
    if f[0] in sw: yield (sw[f[0]],) + f[1:]
    for i, g in enumerate(f):
        if i and isinstance(g, tuple) and f[0] != "pred":
            for h in mutants(g): yield f[:i] + (h,) + f[i + 1:]


def sensitivity(f, steps):
    """How many one-sign variants of f the same step would accept, and how many variants there are.  A variant that is
    accepted although it has a countermodel would convict the step checker: this stops the run."""
    ms = list(mutants(f)); s = 0
    for m in ms:
        try: ok = all(t for _, t in steps(m))
        except (AssertionError, IndexError, KeyError, TypeError, AttributeError): ok = False
        if ok:
            assert valid_upto(m, 2) is None, "unsound step: " + show(m)
            s += 1
    return s, len(ms)
