"""Page formulas -> syntax trees of tools/logic.py; a small proof kernel; an exact decision for one-place predicates.

read("$...$")          his notation: (a) = for all a, (Ea) = there is an a, a bar over (a) negates the quantified formula,
                       a quantifier or a bar binds the next member only, "or" binds closer than "and", then the arrow.
                       Gothic letters become fA, fB ...; 0 and 1 are names of individuals; Sol(A) is written out.
T(page, "r07.1")       the token as it stands in pageNNN/text.md;  S(page, "r04", i)  the i-th struck formula of a row.
Rules of the kernel    ax_all, ax_ex, rule_all, rule_ex (as on pages 76/77), alpha (renaming), prop (propositional
                       consequence, quantified parts taken as unanalysed), sub (term for free variable), subp (formula for letter)
decide(f)              None if valid in all domains, else a countermodel.  Exact for one-place predicates with equality: only the
                       numbers of things of each kind matter, and only up to (quantifier depth + free names).
ev(f, ...)             truth in a finite domain with a choice function for the epsilon terms.
"""
import sys, os, re, itertools
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import logic

TOK = re.compile(r"\\mathfrak\s*\{?\s*([A-Z])\s*\}?|\\([a-zA-Z]+)|(Sol)|\\([&,}{ ])|([A-Za-z01(){}=,_])|\s+|(.)")
IMP, IFF, AND, OR = "to", "rightleftarrows", "&", "vee"


def toks(tex):
    out = []
    for g, cmd, sol, esc, ch, bad in (m.groups() for m in TOK.finditer(tex.strip().strip("$"))):
        if g: out.append("f" + g)
        elif cmd in ("quad", "underline"): pass
        elif cmd: out.append(cmd)
        elif sol: out.append("Sol")
        elif esc: out += [esc] if esc == "&" else []
        elif ch: out.append(ch)
        elif bad: raise ValueError("unknown sign " + bad)
    return out


def letter(t): return bool(t) and re.fullmatch(r"f?[A-DS]", t) is not None
def isterm(t): return bool(t) and (t in ("0", "1", "varepsilon", "beta") or re.fullmatch(r"[a-dt]", t) is not None)


class R:
    def __init__(s, t): s.t = t; s.i = 0
    def p(s, k=0): return s.t[s.i + k] if s.i + k < len(s.t) else None
    def eat(s, x=None):
        c = s.p()
        if c is None or (x and c != x): raise ValueError(f"not a formula: expected {x or 'more'}, found {c}, at sign {s.i + 1}")
        s.i += 1; return c
    def iff(s):
        f = s.imp()
        while s.p() == IFF: s.eat(); f = ("iff", f, s.imp())
        return f
    def imp(s):
        f = s.con()
        if s.p() == IMP: s.eat(); return ("imp", f, s.imp())
        return f
    def con(s):
        f = s.dis()
        while s.p() == AND: s.eat(); f = ("and", f, s.dis())
        return f
    def dis(s):
        f = s.un()
        while s.p() == OR: s.eat(); f = ("or", f, s.un())
        return f
    def quant(s):
        if s.p() == "(" and s.p(1) and re.fullmatch("[a-d]", s.p(1)) and s.p(2) == ")": s.i += 3; return ("all", s.t[s.i - 2])
        if s.p() == "(" and s.p(1) == "E" and s.p(3) == ")": s.i += 4; return ("ex", s.t[s.i - 2])
    def term(s):
        c = s.eat()
        if c == "varepsilon":
            if s.p() == "_":
                s.eat(); v = s.eat(); return ("eps", v, s.un())
            n = s.eat(); return ("eps", "a", ("pred", n, ("a",)))
        if c == "beta": s.eat("("); f = s.iff(); s.eat(")"); return beta(f)
        if not isterm(c): raise ValueError(f"not a term: {c}")
        return c
    def atom(s, n):
        if s.p() == "(":
            s.eat(); a = [s.term()]
            while s.p() == ",": s.eat(); a.append(s.term())
            s.eat(")"); return ("pred", n, tuple(a))
        if isterm(s.p()): return ("pred", n, (s.term(),))
        return ("var", n)
    def un(s):
        c = s.p()
        if c == "overline":
            s.eat(); s.eat("{"); d = 1; j = s.i
            while d: d += {"{": 1, "}": -1}.get(s.t[j], 0); j += 1
            inner = s.t[s.i:j - 1]; s.i = j; bars = 1
            while inner and inner[0] == "overline" and inner[-1] == "}": inner = inner[2:-1]; bars += 1
            r = R(inner); q = r.quant()
            if q and r.p() is None: f = q + (s.un(),)
            elif len(inner) == 1 and letter(inner[0]): f = s.atom(inner[0])
            else:
                r = R(inner); f = r.iff()
                if r.p() is not None: raise ValueError("under the bar")
            for _ in range(bars): f = ("not", f)
            return f
        if c == "{": s.eat(); f = s.iff(); s.eat("}"); return f
        q = s.quant()
        if q: return q + (s.un(),)
        if c == "(": s.eat(); f = s.iff(); s.eat(")"); return f
        if c == "Sol":
            s.eat()
            if s.p() == "_":
                s.eat(); v = s.eat(); return Sol(lambda t, f=s.un(): sub(f, v, t))
            b = s.p() == "("
            if b: s.eat()
            n = s.eat()
            if b: s.eat(")")
            return Sol(lambda t: ("pred", n, (t,)))
        if letter(c): s.eat(); return s.atom(c)
        x = s.term(); o = s.eat()
        if o not in ("=", "neq"): raise ValueError("term without equation")
        f = ("eq", x, s.term()); return ("not", f) if o == "neq" else f


def beta(f): return ("eps", "a" if "a" not in free(f) else "d", sub(("and", ("imp", f, ("eq", "x", "0")), ("imp", ("not", f), ("eq", "x", "1"))), "x", "a" if "a" not in free(f) else "d"))


def Sol(F): return ("and", ("ex", "a", F("a")), ("all", "b", ("all", "c", ("imp", ("and", F("b"), F("c")), ("eq", "b", "c")))))


def read(tex):
    r = R(toks(tex)); f = r.iff()
    if r.p() is not None: raise ValueError(f"left over: {r.t[r.i:]}")
    return f


def _row(page, row):
    ls = [l.split("|", 1)[1].strip() for l in open(f"{ROOT}/page{page:03d}/text.md", encoding="utf-8") if l.startswith(row + " |")]
    if not ls: raise KeyError(row)
    return " ".join(ls)      # a row may stand on two lines of text.md


def tex(page, ref):
    row, k = ref.split("."); l = re.sub(r"~~.*?~~", "", _row(page, row))
    m = re.search(rf"(?:^|\s){k}:(\$.*?\$|\S+)", l); return m.group(1)
def T(page, ref): return read(tex(page, ref))
def S(page, row, i=0): return read(re.findall(r"~~(\$.*?\$)~~", _row(page, row))[i])


# ---- variables, substitution, renaming -------------------------------------------------------------------------------
def names(t): return free(t[2]) - {t[1]} if isinstance(t, tuple) else ({t} if t.isalpha() else set())
def free(f):
    k = f[0]
    if k == "pred": return set().union(*map(names, f[2]))
    if k == "eq": return names(f[1]) | names(f[2])
    if k in ("all", "ex"): return free(f[2]) - {f[1]}
    return set() if k == "var" else set().union(*map(free, f[1:]))
def subt(t, v, x):
    if isinstance(t, tuple): return t if t[1] == v else _bind(t, v, x)
    return x if t == v else t
def _bind(f, v, x):
    if f[1] == v or v not in free(f[2]): return f
    if f[1] in names(x): raise ValueError("clash of variables")
    return (f[0], f[1], sub(f[2], v, x))
def sub(f, v, x):
    k = f[0]
    if k == "pred": return (k, f[1], tuple(subt(t, v, x) for t in f[2]))
    if k == "eq": return (k, subt(f[1], v, x), subt(f[2], v, x))
    if k in ("all", "ex"): return _bind(f, v, x)
    return f if k == "var" else (k,) + tuple(sub(g, v, x) for g in f[1:])
def subp(f, n, v, G):
    """Formula G (with the variable v) for the one-place letter n; v None: for the statement letter n."""
    k = f[0]
    if k == "var": return G if v is None and f[1] == n else f
    if k == "pred":
        args = tuple(("eps", t[1], subp(t[2], n, v, G)) if isinstance(t, tuple) else t for t in f[2])
        return sub(G, v, args[0]) if v and f[1] == n else (k, f[1], args)
    if k == "eq": return (k,) + tuple(("eps", t[1], subp(t[2], n, v, G)) if isinstance(t, tuple) else t for t in f[1:])
    if k in ("all", "ex"):
        if f[1] in free(G) - {v}: raise ValueError("clash of variables")
        return (k, f[1], subp(f[2], n, v, G))
    return (k,) + tuple(subp(g, n, v, G) for g in f[1:])
def canon(f, b=()):
    def t(x):
        if isinstance(x, tuple): return ("eps", canon(x[2], (x[1],) + b))
        return b.index(x) if x in b else x
    k = f[0]
    if k == "pred": return (k, f[1], tuple(map(t, f[2])))
    if k == "eq": return (k, t(f[1]), t(f[2]))
    if k in ("all", "ex"): return (k, canon(f[2], (f[1],) + b))
    return f if k == "var" else (k,) + tuple(canon(g, b) for g in f[1:])
def alpha(f, g): return canon(f) == canon(g)


# ---- rules: each returns True or False for a step as it stands -------------------------------------------------------
def ax_all(f, t):
    return f[0] == "imp" and f[1][0] == "all" and alpha(sub(f[1][2], f[1][1], t), f[2])
def ax_ex(f, t):
    return f[0] == "imp" and f[2][0] == "ex" and alpha(sub(f[2][2], f[2][1], t), f[1])
def rule_all(p, c):
    return (p[0] == c[0] == "imp" and p[1] == c[1] and c[2][0] == "all" and c[2][2] == p[2] and c[2][1] not in free(p[1]))
def rule_ex(p, c):
    return (p[0] == c[0] == "imp" and p[2] == c[2] and c[1][0] == "ex" and c[1][2] == p[1] and c[1][1] not in free(p[2]))
def prop(prems, c):
    tab = {}
    def ab(f):
        if f[0] in ("not", "and", "or", "imp", "iff"): return (f[0],) + tuple(map(ab, f[1:]))
        return ("var", tab.setdefault(canon(f), f"p{len(tab)}"))
    return logic.follows([ab(p) for p in prems], ab(c))
def I(a, *r): return a if not r else ("imp", a, I(*r))
def N(a): return ("not", a)


# ---- exact decision ---------------------------------------------------------------------------------------------------
def depth(f):
    if f[0] in ("all", "ex"): return 1 + depth(f[2])
    return 0 if f[0] in ("var", "pred", "eq") else max(map(depth, f[1:]))
def decide(f, where=lambda env: True):
    preds, _ = logic._signature(f); fv = sorted(logic._signature(f)[1]); ps = sorted(preds); props = sorted(logic.atoms(f))
    props = [p for p in props if p not in preds]
    assert all(n == 1 for n in preds.values()), "one-place predicates only"
    m = depth(f) + len(fv); types = list(itertools.product((0, 1), repeat=len(ps)))
    for cnt in sorted(itertools.product(range(max(m, 1) + 1), repeat=len(types)), key=sum):
        n = sum(cnt)
        if not n: continue
        kind = [t for t, c in zip(types, cnt) for _ in range(c)]
        it = {p: {(i,) for i in range(n) if kind[i][j]} for j, p in enumerate(ps)}
        cand = [i for i in range(n) if kind[:i].count(kind[i]) < max(len(fv), 1)]
        for pv in itertools.product((False, True), repeat=len(props)):
            it.update(zip(props, pv))
            for e in itertools.product(cand, repeat=len(fv)):
                env = dict(zip(fv, e))
                if where(env) and not logic.holds(f, range(n), it, env): return n, {k: it[k] for k in ps + props}, env
    return None


# ---- finite domains with epsilon --------------------------------------------------------------------------------------
def ev(f, n, it, env, ch):
    k = f[0]
    def t(x):
        if not isinstance(x, tuple): return env[x]
        return ch(frozenset(d for d in range(n) if ev(x[2], n, it, {**env, x[1]: d}, ch)))
    if k == "var": return it[f[1]]
    if k == "pred": return tuple(map(t, f[2])) in it[f[1]]
    if k == "eq": return t(f[1]) == t(f[2])
    if k in ("all", "ex"): return (all if k == "all" else any)(ev(f[2], n, it, {**env, f[1]: d}, ch) for d in range(n))
    a = ev(f[1], n, it, env, ch)
    if k == "not": return not a
    b = ev(f[2], n, it, env, ch)
    return {"and": a and b, "or": a or b, "imp": not a or b, "iff": a == b}[k]
def choices(n):
    """All choice functions on the subsets of {0..n-1}; the empty set gets any thing."""
    subs = [frozenset(c) for r in range(n + 1) for c in itertools.combinations(range(n), r)]
    for vals in itertools.product(*[sorted(s) or range(n) for s in subs]):
        yield dict(zip(subs, vals)).__getitem__
