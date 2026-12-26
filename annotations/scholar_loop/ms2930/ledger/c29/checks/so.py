"""Second-stage formulas over finite domains: the syntax of tools/logic.py, in which `all X.` / `ex Y.` with a capital
letter binds a formula variable (its number of places is read off its use).  A finite check is exact for that domain.
A formula is compiled to Python; the first n with the value False is a refutation of validity."""
import sys, os, itertools
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, "tools"))
from logic import parse, taut, equiv, show

def ar(f, name):
    if f[0] == "pred" and f[1] == name: return len(f[2])
    if f[0] == "var": return 0 if f[1] == name else None
    if f[0] in ("pred", "eq"): return None
    for g in (f[2:] if f[0] in ("all", "ex") else f[1:]):
        if f[0] in ("all", "ex") and f[1] == name: return None
        a = ar(g, name)
        if a is not None: return a
    return None

def free(f, b=()):
    "free letters: {name: places, or 'i' for a free individual variable}"
    k = f[0]
    if k == "var": return {} if f[1] in b else {f[1]: 0}
    if k == "pred":
        d = {} if f[1] in b else {f[1]: len(f[2])}
        d.update({a: "i" for a in f[2] if a not in b}); return d
    if k == "eq": return {a: "i" for a in f[1:] if a not in b}
    if k in ("all", "ex"): return free(f[2], b + (f[1],))
    d = {}
    for g in f[1:]: d.update(free(g, b))
    return d

def comp(f):
    k = f[0]
    if k == "var": return f"(() in {f[1]})"
    if k == "pred": return f"(({','.join(f[2])},) in {f[1]})"
    if k == "eq": return f"({f[1]}=={f[2]})"
    if k == "not": return f"(not {comp(f[1])})"
    if k == "and": return f"({comp(f[1])} and {comp(f[2])})"
    if k == "or": return f"({comp(f[1])} or {comp(f[2])})"
    if k == "imp": return f"((not {comp(f[1])}) or {comp(f[2])})"
    if k == "iff": return f"({comp(f[1])}=={comp(f[2])})"
    q = "all" if k == "all" else "any"
    dom = "D" if f[1][0].islower() else f"P[{ar(f[2], f[1]) or 0}]"
    return f"{q}({comp(f[2])} for {f[1]} in {dom})"

def subsets(n, k):
    t = list(itertools.product(range(n), repeat=k))
    return [frozenset(x for x, b in zip(t, bs) if b) for bs in itertools.product((0, 1), repeat=len(t))]

_P = {}
def rels(n):
    if n not in _P: _P[n] = {k: subsets(n, k) for k in (0, 1, 2) if n ** k <= 16}
    return _P[n]

def fn(s):
    "value(n, letters) of a formula; free letters are arguments"
    f = parse(s) if isinstance(s, str) else s
    names = sorted(free(f))
    g = eval(f"lambda D,P,{','.join(names) or '_=0'}: {comp(f)}")
    return names, free(f), g

def counter(s, n, start=1):
    "first structure with start..n things in which s is false (free letters arbitrary), or None"
    names, fr, g = fn(s)
    for k in range(start, n + 1):
        P = rels(k); D = range(k)
        for vals in itertools.product(*[D if fr[x] == "i" else P[fr[x]] for x in names]):
            if not g(D, P, *vals): return k, {x: v if isinstance(v, int) else sorted(v) for x, v in zip(names, vals)}
    return None

def model(s, n, start=1): return counter(("not", parse(s) if isinstance(s, str) else s), n, start)
def spectrum(s, n): return [model(s, k, k) is not None for k in range(1, n + 1)]

# syntax: substitution for a formula variable, binding, chain inference
def put(f, name, args, body):
    k = f[0]
    if k == "var": return body if f[1] == name else f
    if k == "pred": return ren(body, dict(zip(args, f[2]))) if f[1] == name and len(f[2]) == len(args) else f
    if k == "eq": return f
    if k in ("all", "ex"): return f if f[1] == name else (k, f[1], put(f[2], name, args, body))
    return (k,) + tuple(put(g, name, args, body) for g in f[1:])

def ren(f, m):
    k = f[0]
    if k == "var": return (k, m.get(f[1], f[1]))
    if k == "pred": return (k, m.get(f[1], f[1]), type(f[2])(m.get(a, a) for a in f[2]))
    if k == "eq": return (k,) + tuple(m.get(a, a) for a in f[1:])
    if k in ("all", "ex"):
        m = {a: b for a, b in m.items() if a != f[1]}; return (k, f[1], ren(f[2], m))
    return (k,) + tuple(ren(g, m) for g in f[1:])

def chain(ab, bc, ac):
    ab, bc, ac = map(parse, (ab, bc, ac))
    return ab[0] == bc[0] == ac[0] == "imp" and ab[2] == bc[1] and ac == ("imp", ab[1], bc[2])

def bind(prem, concl, pairs):
    "from a -> b(A..) to a -> all X.. b(X..); pairs [(A,X),..] outermost first; A must not occur in a"
    p, c = parse(prem), parse(concl)
    if p[1] != c[1] or any(A in free(p[1]) for A, _ in pairs): return False
    body = ren(p[2], dict(pairs))
    for _, X in reversed(pairs): body = ("all", X, body)
    return body == c[2]

def brackets(tex):
    "'' if the round, square and curly brackets of a formula of text.md match, otherwise what is wrong"
    import re
    t = tex.replace(r"\{", "<").replace(r"\}", ">"); t = re.sub(r"\\[A-Za-z]+|[{}]", " ", t); st = []
    pair = {")": "(", "]": "[", ">": "<"}
    for ch in t:
        if ch in "([<": st.append(ch)
        elif ch in pair:
            if not st: return f"{ch} closes nothing"
            o = st.pop()
            if o != pair[ch]: return f"{ch} meets {o}"
    return "unclosed " + "".join(st) if st else ""
