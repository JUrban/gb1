r"""Reads the formulas of text.md directly (LaTeX, his notation) and evaluates them over finite domains.
(x) all, (Ex) there is; a capital in the same place: second-order quantifier over ALL predicates of the domain.
A quantifier binds the next unit only.  Strength: bar and quantifiers, &, v, ->, ~ (weakest).
Trans, Eind, Umkeind, Ord, F (function), K (chain) with lowered variables are expanded by the definitions of pp. 120-125."""
import itertools, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rows(page):
    """{row: [formula, ...]} : the $...$ tokens of text.md, row by row, as they stand."""
    out = {}
    for l in open(f"{ROOT}/page{page}/text.md", encoding="utf8"):
        m = re.match(r"(r\d\d) \| . \| (.*)", l)
        if m:
            out[m.group(1)] = re.findall(r"\$([^$]*)\$", m.group(2))
    return out


TOK = re.compile(r"\\overline|\\mathfrak\s*\{\s*([A-Za-z])\s*\}|\\(seq|to|sim|vee|lor)(?![A-Za-z])|\\([&{}])|\\,|\s+"
                 r"|(Umkeind|Eind|Trans|Ord|Sq)|([A-Za-z])|(.)")
SP = {"seq": "->", "to": "->", "sim": "~", "vee": "v", "lor": "v"}


def toks(s):
    s = s.replace("''", "'"); s = re.sub(r"((?:\\fr[A-Za-z])+)", lambda m: " " + m.group(1).replace("\\fr", "") + " ", s)
    out = []
    for m in TOK.finditer(s):
        fr, op, br, name, let, ch = m.groups()
        if m.group(0) == "\\overline": out.append("bar")
        elif fr: out.append("f" + fr)
        elif op: out.append(SP[op])
        elif br: out.append({"&": "&", "{": "[", "}": "]"}[br])
        elif name or let: out.append(name or let)
        elif ch: out.append(ch)
    return out


OPS = ("Umkeind", "Eind", "Trans", "Ord", "fF", "fK")


class Bad(Exception):
    pass


def parse(s):
    t = toks(s); p = [0]
    peek = lambda k=0: t[p[0] + k] if p[0] + k < len(t) else None

    def take(x=None):
        c = peek()
        if c is None or (x and c != x): raise Bad(f"expected {x or 'more'}, found {c} at sign {p[0] + 1}")
        p[0] += 1; return c

    def bin_(op, sub, right=False):
        def f():
            a = sub()
            while peek() == op:
                take(); b = f() if right else sub(); a = (op, a, b)
                if right: break
            return a
        return f

    def quant():
        if peek() != "(": return None
        if peek(2) == ")" and re.fullmatch("[a-zA-Z]|fX", peek(1) or ""): q, v, k = "all", peek(1), 3
        elif peek(1) == "E" and peek(3) == ")": q, v, k = "ex", peek(2), 4
        else: return None
        p[0] += k; return q, v

    def args():
        take("("); a = [take()]
        while peek() == ",": take(); a.append(take())
        if any(not re.fullmatch("[a-z0-9]", x) for x in a): raise Bad(f"argument {a}")
        take(")"); return tuple(a)

    def atom():
        n = take()
        if not re.fullmatch("[A-Z]|Sq", n): raise Bad(f"no formula begins with {n}")
        return ("pred", n, args()) if peek() == "(" else ("pred", n, ())

    def prim():
        q = quant()
        if q: return q + (prim(),)
        c = peek()
        if c == "bar": take(); take("{"); f = iff(); take("}"); return ("not", f)
        if c in ("(", "["):
            take(); f = iff(); take({"(": ")", "[": "]"}[c]); return f
        if c in OPS:
            take(); ix = None
            if peek() == "_":
                take(); take("{"); ix = []
                while peek() != "}":
                    x = take(); ix += [x] if x not in ",()" else []
                take("}")
            if c == "fK":
                take("("); a = take(); take(","); b = take(); take(";"); f = atom(); take(")")
                return ("K", tuple(ix), a, b, f)
            f = atom(); return ("op", c, tuple(ix or f[2]), f)
        if re.fullmatch("[a-z0]", c or "") and peek(1) == "=": a = take(); take(); return ("eq", a, take())
        return atom()
    con = bin_("&", prim); dis = bin_("v", con); imp = bin_("->", dis, True); iff = bin_("~", imp)
    f = iff()
    if peek() is not None: raise Bad(f"sign {p[0] + 1} ({peek()}) left over")
    return f


def arity(f, X):
    if f[0] == "pred": return len(f[2]) if f[1] == X else None
    for g in f[1:]:
        if isinstance(g, tuple):
            r = arity(g, X)
            if r is not None: return r


def free(f, b=()):
    """Free signs: predicates and individual variables."""
    k = f[0]
    if k == "pred": return {x for x in (f[1],) + f[2] if x not in b}
    if k == "eq": return {x for x in f[1:] if x not in b}
    if k in ("all", "ex"): return free(f[2], b + (f[1],))
    if k == "op": return free(f[3], b + f[2])
    if k == "K": return {x for x in f[2:4] if x not in b} | free(f[4], b + f[1])
    return set().union(*(free(g, b) for g in f[1:]))


def Trans(D, r): return all(r(x, z) for x in D for y in D if r(x, y) for z in D if r(y, z))
def Eind(D, r): return all(y == z for x in D for y in D if r(x, y) for z in D if r(x, z))
def Umkeind(D, r): return Eind(D, r) and Eind(D, lambda x, y: r(y, x))
def Ord(D, r): return not any(r(x, x) for x in D) and Trans(D, r)
def fF(D, r): return Eind(D, r) and all(any(r(x, y) for y in D) for x in D)


def Chain(D, a, b, r):
    return all(b in X for X in subsets(D, 1, True) if a in X and all(v in X for u in D if u in X for v in D if r(u, v)))


def subsets(D, k, flat=False):
    T = list(D) if flat else list(itertools.product(D, repeat=k))
    return (frozenset(t for i, t in enumerate(T) if m >> i & 1) for m in range(1 << len(T)))


def src(f):
    k = f[0]
    if k == "pred": return f"(({''.join(x + ',' for x in f[2])}) in {f[1]})"
    if k == "eq": return f"({f[1]}=={f[2]})"
    if k == "not": return f"(not {src(f[1])})"
    if k in ("all", "ex"):
        dom = f"subsets(D,{arity(f[2], f[1])})" if f[1].isupper() else "D"
        return f"{'all' if k == 'all' else 'any'}({src(f[2])} for {f[1]} in {dom})"
    if k == "op": return f"{f[1]}(D,lambda {','.join(f[2])}:{src(f[3])})"
    if k == "K": return f"Chain(D,{f[2]},{f[3]},lambda {','.join(f[1])}:{src(f[4])})"
    a, b = src(f[1]), src(f[2])
    return {"&": f"({a} and {b})", "v": f"({a} or {b})", "->": f"((not {a}) or {b})", "~": f"({a}=={b})"}[k]


def comp(f, *names):
    """Python function (D, *values of the free signs)."""
    f = parse(f) if isinstance(f, str) else f
    assert free(f) <= set(names), (free(f), names)
    return eval(f"lambda D,{','.join(names) or '*_'}: {src(f)}", globals())


def rels(n, k=2): return subsets(range(n), k)


def wf(s):
    try: parse(s); return None
    except Bad as e: return str(e)
