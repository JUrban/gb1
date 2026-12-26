"""Second-order predicate calculus for these pages: a parser for the formulas exactly as text.md has them, truth in
finite domains (formula variables run over ALL predicates of the domain), and a small proof checker.

Inner form (bound variables are numbers counted from the innermost sign, so alphabetic variants are equal):
('pred',name,args) ('eq',a,b) ('not',f) ('and'|'or'|'imp'|'iff',f,g) ('all'|'ex',kind,f); kind None = thing, n = n-place predicate."""
import itertools, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def tok(page, place):
    """The token as text.md has it, e.g. tok(117,'r16.3')."""
    r, k = place.split("."); k = int(k)
    for l in open(f"{ROOT}/page{page}/text.md", encoding="utf8"):
        if l.startswith(r + " | ") and "| –" not in l:
            m = re.search(rf"(?:^|\s){k}:(.*?)(?=\s{k+1}:|$)", l.split(" | ", 2)[2].rstrip("\n"))
            return m.group(1)
    raise KeyError(place)

class Bad(Exception): pass
LEX = re.compile(r"\\overline\s*\{|\\mathfrak\s*\{\s*([A-Z])\s*\}|\\fr([A-Z])|\\(seq|to|lor|sim|&)|Sq|([A-Za-z0-9])|([()\[\]{}=&,])")
def lex(s):
    m = re.search(r"\$(.*)\$", s, re.S)          # what stands outside the dollar signs is punctuation of the sentence
    s = m.group(1) if m else s
    s = s.replace("$", " ").replace("\\,", " ").replace("\\quad", " ").strip().rstrip(".;, ")
    out, i = [], 0
    while i < len(s):
        if s[i].isspace(): i += 1; continue
        m = LEX.match(s, i)
        if not m: raise Bad(f"sign {s[i:i+8]!r}")
        t = m.group(0)
        if t.startswith("\\overline"): t = "BAR"
        elif m.group(1) or m.group(2): t = "f" + (m.group(1) or m.group(2))
        elif m.group(3): t = {"seq": "->", "to": "->", "lor": "v", "sim": "~", "&": "&"}[m.group(3)]
        out.append(t); i = m.end()
    return out
up = lambda t: t is not None and len(t) == 1 and t.isupper()
low = lambda t: t is not None and len(t) == 1 and (t.islower() or t.isdigit())
def P(n, *a): return ("pred", n, tuple(a))

def named(s, metas={}):
    t = lex(s); p = [0]
    pk = lambda k=0: t[p[0]+k] if p[0]+k < len(t) else None
    def take(x=None):
        y = pk()
        if y is None or (x and x != y): raise Bad(f"expected {x or 'a sign'}, found {y or 'the end'}")
        p[0] += 1; return y
    def iff():
        f = imp()
        while pk() == "~": take(); f = ("iff", f, imp())
        return f
    def imp():
        f = dis()
        if pk() == "->": take(); return ("imp", f, imp())
        return f
    def dis():
        f = con()
        while pk() == "v": take(); f = ("or", f, con())
        return f
    def con():
        f = un()
        while pk() == "&": take(); f = ("and", f, un())
        return f
    def un():
        a = pk()
        if a == "BAR": take(); f = iff(); take("}"); return ("not", f)
        if a == "(" and pk(1) == "E" and pk(3) == ")": take(); take(); v = take(); take(); return ("ex", v, un())
        if a == "(" and (up(pk(1)) or low(pk(1))) and pk(2) == ")": take(); v = take(); take(); return ("all", v, un())
        if a == "(": take(); f = iff(); take(")"); return f
        if a == "[": take(); f = iff(); take("]"); return f
        return atom()
    def args():
        take("("); r = []
        while True:
            if pk(1) in (",", ")") and (up(pk()) or low(pk())): r.append(take())
            else: r.append(iff())
            if take() == ")": return r
            if t[p[0]-1] != ",": raise Bad("a comma or ) missing")
    def atom():
        a = take()
        if low(a): take("="); b = take(); return ("eq", a, b)
        if a == "Sq" or up(a): return P(a, *args()) if pk() == "(" else P(a)
        if len(a) == 2 and a[0] == "f":
            if pk() != "(": raise Bad(f"no argument bracket after Fraktur {a[1]}")
            r = args()
            if a[1] not in metas: raise Bad(f"nothing given for Fraktur {a[1]}")
            return metas[a[1]](*r)
        raise Bad(f"unexpected {a}")
    f = iff()
    if pk() is not None: raise Bad(f"left over: {' '.join(t[p[0]:])[:30]}")
    return f

def arity(f, v):
    if f[0] == "pred": return len(f[2]) if f[1] == v else None
    if f[0] == "eq": return None
    if f[0] in ("all", "ex"): return None if f[1] == v else arity(f[2], v)
    r = {arity(g, v) for g in f[1:]} - {None}
    if len(r) > 1: raise Bad(f"{v} with different numbers of arguments")
    return r.pop() if r else None
def tr(f, afn, pfn, d=0):
    k = f[0]
    if k == "pred":
        a = tuple(afn(x, d) for x in f[2]); return pfn(f[1], a, d)
    if k == "eq": return ("eq", afn(f[1], d), afn(f[2], d))
    if k in ("all", "ex"): return (k, f[1], tr(f[2], afn, pfn, d+1))
    return (k,) + tuple(tr(g, afn, pfn, d) for g in f[1:])
keepA = lambda a, d: a
keepP = lambda n, a, d: ("pred", n, a)
def close(f, v, kind):
    if kind is None: return tr(f, lambda a, d: d if a == v else a, keepP)
    return tr(f, keepA, lambda n, a, d: ("pred", d if n == v and len(a) == kind else n, a))
def core(f):
    k = f[0]
    if k in ("pred", "eq"): return f
    if k in ("all", "ex"):
        kind = None if low(f[1]) else (arity(f[2], f[1]) or 0)
        return (k, kind, close(core(f[2]), f[1], kind))
    return (k,) + tuple(core(g) for g in f[1:])
def F(s, metas={}): return core(named(s, metas))
def apply(lam, args, d):
    ps, body = lam; m = dict(zip(ps, args))
    return tr(body, lambda a, k: (m[a] + k if isinstance(m[a], int) else m[a]) if a in m else a, keepP)
def inst(q, t):
    """body of the quantified formula q with t (a name, or (parameters, formula)) for its variable"""
    if q[1] is None: return tr(q[2], lambda a, d: t if a == d and isinstance(a, int) else a, keepP)
    assert len(t[0]) == q[1]
    return tr(q[2], keepA, lambda n, a, d: apply(t, a, d) if isinstance(n, int) and n == d else ("pred", n, a))
def free(f):
    S = set()
    tr(f, lambda a, d: (S.add(a) if isinstance(a, str) else None, a)[1],
       lambda n, a, d: (S.add((n, len(a))) if isinstance(n, str) else None, ("pred", n, a))[1])
    return S

# ---- truth in finite domains
def preds(n, ar):
    T = list(itertools.product(range(n), repeat=ar))
    for bits in itertools.product((0, 1), repeat=len(T)): yield frozenset(t for t, b in zip(T, bits) if b)
def ev(f, n, I, st=()):
    k = f[0]; g = lambda a: st[-1-a] if isinstance(a, int) else I[a]
    if k == "pred": return tuple(g(a) for a in f[2]) in (st[-1-f[1]] if isinstance(f[1], int) else I[(f[1], len(f[2]))])
    if k == "eq": return g(f[1]) == g(f[2])
    if k == "not": return not ev(f[1], n, I, st)
    if k == "and": return ev(f[1], n, I, st) and ev(f[2], n, I, st)
    if k == "or": return ev(f[1], n, I, st) or ev(f[2], n, I, st)
    if k == "imp": return not ev(f[1], n, I, st) or ev(f[2], n, I, st)
    if k == "iff": return ev(f[1], n, I, st) == ev(f[2], n, I, st)
    dom = range(n) if f[1] is None else preds(n, f[1])
    return (all if k == "all" else any)(ev(f[2], n, I, st + (d,)) for d in dom)
def interps(names, n):
    names = sorted(names, key=str)
    for v in itertools.product(*[range(n) if isinstance(x, str) else preds(n, x[1]) for x in names]): yield dict(zip(names, v))
def counter(f, N):
    for n in range(1, N+1):
        for I in interps(free(f), n):
            if not ev(f, n, I): return n, I
def satis(f, N): return counter(("not", f), N)

# ---- proofs: a Thm can only be made by the rules below
class Thm:
    def __init__(s, f, _k=None):
        assert _k == "rule"; s.f = f
def _T(f): return Thm(f, "rule")
def assume(f): return _T(f)                 # an axiom of the page or a premise of a deductive equality; the claim names it
def atoms(f, S):
    if f[0] in ("not", "and", "or", "imp", "iff"):
        for g in f[1:]: atoms(g, S)
    else: S.add(f)
def pv(f, v):
    k = f[0]
    if k == "not": return not pv(f[1], v)
    if k == "and": return pv(f[1], v) and pv(f[2], v)
    if k == "or": return pv(f[1], v) or pv(f[2], v)
    if k == "imp": return not pv(f[1], v) or pv(f[2], v)
    if k == "iff": return pv(f[1], v) == pv(f[2], v)
    return v[f]
def prop(f, *th):
    """f follows from the theorems th by the propositional calculus (truth table)"""
    S = set(); atoms(f, S); [atoms(t.f, S) for t in th]; S = sorted(S, key=str)
    assert len(S) <= 14
    for b in itertools.product((True, False), repeat=len(S)):
        v = dict(zip(S, b))
        if all(pv(t.f, v) for t in th) and not pv(f, v): raise Bad("no propositional consequence")
    return _T(f)
def allE(q, t): assert q[0] == "all"; return _T(("imp", q, inst(q, t)))       # (X)F(X) -> F(t): his rule read backwards + substitution
def exI(q, t): assert q[0] == "ex"; return _T(("imp", inst(q, t), q))
def _kind(v): return (v, None) if isinstance(v, str) else v
def _isfree(v, f):
    n, k = _kind(v); return (n if k is None else (n, k)) in free(f)
def gen(th, v):
    """from P -> F(v), v not in P, to P -> (v)F(v)"""
    n, k = _kind(v); assert th.f[0] == "imp"
    if _isfree(v, th.f[1]): raise Bad("variable stands in the antecedent")
    return _T(("imp", th.f[1], ("all", k, close(th.f[2], n, k))))
def genc(th, v): n, k = _kind(v); return _T(("all", k, close(th.f, n, k)))
def exgen(th, v):
    n, k = _kind(v); assert th.f[0] == "imp"
    if _isfree(v, th.f[2]): raise Bad("variable stands in the consequent")
    return _T(("imp", ("ex", k, close(th.f[1], n, k)), th.f[2]))
def subst(th, v, t): return _T(inst(genc(th, v).f, t))
def mp(a, ab): assert ab.f[0] == "imp" and ab.f[1] == a.f; return _T(ab.f[2])
