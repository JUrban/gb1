"""Shared: formulas taken from text.md token by token, a derivation checker, and the normal-form prover for page 20."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))
from logic import parse, show, subst, mp, taut, equiv, follows, counter, instance_of, atoms, matrix_taut

def tex(s):
    """LaTeX of text.md -> checker syntax.  German X becomes gX; all brackets are plain brackets; nothing is repaired."""
    s = re.sub(r"\\(?:mathfrak\{|fr)([A-Z])\}?", r"g\1", s)
    s = re.sub(r"\\overline\{(\w+)\}", r"~\1", s)
    for a, b in ((r"\{", "("), (r"\}", ")"), ("[", "("), ("]", ")"), (r"\seq", "->"), (r"\to", "->"),
                 (r"\,", " "), (r"\&", "&"), (r"\vee", "|"), (r"\lor", "|"), (r"\sim", "<->")):
        s = s.replace(a, b)
    s = s.strip(" $,.:")
    if "\\" in s: raise ValueError(s)
    return s

def tok(page, row, n):
    """The formula that is token n of the row, as it stands in pageNNN/text.md."""
    for l in open(f"{ROOT}/page{page:03d}/text.md", encoding="utf-8"):
        if l.startswith(f"r{row:02d} |"):
            m = re.search(rf"(?:^|\s|~~){n}:\W*?\$(.*?)\$", l)
            return parse(tex(m.group(1)))
    raise KeyError((page, row, n))

P = parse
K = P("A -> (B -> A)")
Fr = P("(gA -> (gB -> gU)) -> gU")                     # page 17 r19
CC = P("C -> (D -> C)")                                # page 19 r10, abbreviation
G = P("((C -> (D -> C)) -> (gF -> gV)) -> (gU -> gV)") # page 19 r06
imp = lambda a, b: ("imp", a, b)

def dag(steps, start):
    """Check a derivation.  steps: (name, formula, 'sub', source, {var: formula}) or (name, formula, 'mp', minor, major)."""
    d = dict(start)
    for st in steps:
        n, f, how = st[:3]
        if how == "sub": ok = subst(d[st[3]], st[4]) == f
        else: ok = mp(d[st[3]], d[st[4]], f)
        if not ok: return n
        d[n] = f
    return None

def pair(FF, KK, a, b, u="gU"):
    """The derivation of page 18 with actual expressions a, b: returns the first step that fails, or None."""
    s = lambda f, **m: subst(f, m)
    i = imp
    return dag([
        ("r04", i(i(a, i(b, a)), a), "sub", "F", {u: a}), ("r05", i(a, i(b, a)), "sub", "K", {"A": a, "B": b}),
        ("r07", a, "mp", "r05", "r04"), ("r11", i(K, i(P("C"), K)), "sub", "K", {"A": K, "B": P("C")}),
        ("r09", i(P("C"), K), "mp", "K", "r11"),
        ("r15", i(a, i(b, i(a, b))), "sub", "r09", {"C": a, "B": a, "A": b}),
        ("r17", i(i(a, i(b, i(a, b))), i(a, b)), "sub", "F", {u: i(a, b)}),
        ("r18a", i(a, b), "mp", "r15", "r17"), ("r18b", b, "mp", "r07", "r18a")], {"F": FF, "K": KK})

def single(f, u="gU", v="gV"):
    """The derivation of pages 19-20 with an actual expression f for F: first failing step, or None (ends with K and f)."""
    i = imp; c, C, D, U, V, A, B = CC, P("C"), P("D"), P(u), P(v), P("A"), P("B")
    g = i(i(c, i(f, V)), i(U, V))
    return dag([
        ("19r09", i(i(i(C, i(f, C)), i(f, C)), i(U, C)), "sub", "G", {"D": f, v: C}),
        ("19r11", i(i(i(c, i(f, c)), i(f, c)), i(U, c)), "sub", "19r09", {"C": c}),
        ("19r14", i(i(c, i(f, c)), i(f, c)), "sub", "G", {v: c, u: f}),
        ("19r15", i(U, c), "mp", "19r14", "19r11"), ("19r16a", i(g, c), "sub", "19r15", {u: g}),
        ("19r16b", c, "mp", "G", "19r16a"), ("19r17", K, "sub", "19r16b", {"C": A, "D": B}),
        ("19r18", i(U, K), "sub", "19r15", {"C": A, "D": B}),
        ("19r19", i(c, i(f, i(V, f))), "sub", "19r18", {u: c, "A": f, "B": V}),
        ("20r00", i(i(c, i(f, i(V, f))), i(U, i(V, f))), "sub", "G", {v: i(V, f)}),
        ("20r01", i(U, i(V, f)), "mp", "19r19", "20r00"), ("20r03", i(c, i(c, f)), "sub", "20r01", {u: c, v: c}),
        ("20r04a", i(c, f), "mp", "19r16b", "20r03"), ("20r04", f, "mp", "19r16b", "20r04a")], {"G": g})

# ---- page 20: the list, with explicit laws of calculation, as an axiom system; a prover that builds real derivations
LIST = {"r09": "(A <-> B) -> (A -> B)", "r10": "(A <-> B) -> (B -> A)", "r13": "(A -> B) <-> (~A | B)",
        "r14": "(A <-> B) -> (~A <-> ~B)", "r15": "(A <-> B) -> ((A & C) <-> (B & C))",
        "r16": "(A <-> B) -> ((C & A) <-> (C & B))", "r17 or left": "(A <-> B) -> ((A | C) <-> (B | C))",
        "r17 or right": "(A <-> B) -> ((C | A) <-> (C | B))", "r17 imp left": "(A <-> B) -> ((A -> C) <-> (B -> C))",
        "r17 imp right": "(A <-> B) -> ((C -> A) <-> (C -> B))", "r18": "((A -> B) & (B -> A)) -> (A <-> B)",
        "r15b": "(A | ~A) | B", "r16b": "A -> (B -> A & B)"}
LAWS = {"dn": "~~A <-> A", "dm&": "~(A & B) <-> (~A | ~B)", "dm|": "~(A | B) <-> (~A & ~B)", "comm": "(A | B) <-> (B | A)",
        "assoc": "((A | B) | C) <-> (A | (B | C))", "dist": "(A | (B & C)) <-> ((A | B) & (A | C))", "idem": "(A | A) <-> A"}
AX = {k: P(v) for k, v in {**LIST, **LAWS}.items()}
CONG = {("not", 1): "r14", ("and", 1): "r15", ("and", 2): "r16", ("or", 1): "r17 or left", ("or", 2): "r17 or right",
        ("imp", 1): "r17 imp left", ("imp", 2): "r17 imp right"}

class Calc:
    """Only two ways to a theorem: an instance of an axiom (substitution), and detachment."""
    def __init__(s, without=()): s.th = set(); s.used = {}; s.without = set(without); s.n = 0
    def ax(s, name, **m):
        if name in s.without: raise LookupError(name)
        f = subst(AX[name], m); s.th.add(f); s.used[name] = s.used.get(name, 0) + 1; s.n += 1; return f
    def mp(s, a, ab):
        assert a in s.th and ab in s.th and ab[0] == "imp" and ab[1] == a, "detachment does not fit"
        s.th.add(ab[2]); s.n += 1; return ab[2]
    def both(s, x, y): return s.mp(y, s.mp(x, s.ax("r16b", A=x, B=y)))
    def sym(s, e):
        l, r = e[1], e[2]
        a = s.mp(e, s.ax("r09", A=l, B=r)); b = s.mp(e, s.ax("r10", A=l, B=r))
        return s.mp(s.both(b, a), s.ax("r18", A=r, B=l))
    def lift(s, whole, path, e):
        """from e: part ~ part', the theorem whole ~ whole'."""
        if not path: assert whole == e[1]; return e
        k = path[0]; e = s.lift(whole[k], path[1:], e); m = {"A": e[1], "B": e[2]}
        if whole[0] != "not": m["C"] = whole[3 - k]
        return s.mp(e, s.ax(CONG[whole[0], k], **m))

def find(f, path=()):
    """first place where a normal-form rule applies: (path, law, substitution)."""
    k = f[0]
    if k == "imp": return path, "r13", {"A": f[1], "B": f[2]}
    if k == "not":
        g = f[1]
        if g[0] == "not": return path, "dn", {"A": g[1]}
        if g[0] == "and": return path, "dm&", {"A": g[1], "B": g[2]}
        if g[0] == "or": return path, "dm|", {"A": g[1], "B": g[2]}
    if k == "or":
        if f[2][0] == "and": return path, "dist", {"A": f[1], "B": f[2][1], "C": f[2][2]}
        if f[1][0] == "and": return path, "comm", {"A": f[1], "B": f[2]}
    for j in range(1, len(f)):
        if isinstance(f[j], tuple):
            r = find(f[j], path + (j,))
            if r: return r
    return None

def lits(f): return lits(f[1]) + lits(f[2]) if f[0] == "or" else [f]

def prove(c, T):
    """Derive the ~-free identical formula T in the order the page suggests: chain of equivalences, normal form, back."""
    chain = []
    def step(f, path, e): w = c.lift(f, path, e); chain.append(w); return w[2]
    f = T
    while True:
        r = find(f)
        if not r: break
        f = step(f, r[0], c.ax(r[1], **r[2]))
    def front(f, path, x):               # bring the literal x to the front of the disjunction at path
        g = f
        for k in path: g = g[k]
        if g == x: return f
        if x not in lits(g[1]):
            f = step(f, path, c.ax("comm", A=g[1], B=g[2])); g = ("or", g[2], g[1])
        f = front(f, path + (1,), x); g = f
        for k in path: g = g[k]
        if g[1] == x: return f
        return step(f, path, c.ax("assoc", A=g[1][1], B=g[1][2], C=g[2]))
    def clauses(g, path):
        return clauses(g[1], path + (1,)) + clauses(g[2], path + (2,)) if g[0] == "and" else [(path, g)]
    for path, g in clauses(f, ()):
        L = lits(g); p = next((x for x in L if ("not", x) in L), None)
        if p is None: raise ValueError("a conjunct without opposite members: not identical")
        q = ("not", p); f = front(f, path, p); f = front(f, path + (2,), q); g = f
        for k in path: g = g[k]
        if g == ("or", p, q): e = c.sym(c.ax("idem", A=g))
        else: e = c.sym(c.ax("assoc", A=p, B=q, C=g[2][2]))
        f = step(f, path, e)
    def build(g):
        if g[0] == "and": return c.both(build(g[1]), build(g[2]))
        return c.ax("r15b", A=g[1][1], B=g[2])
    build(f)
    for w in reversed(chain): c.mp(w[2], c.mp(w, c.ax("r10", A=w[1], B=w[2])))
    assert T in c.th; return len(chain)

def prove_any(c, T):
    """T may contain ~: take the equivalences in it as letters, add the instances of r09, r10, r18 needed, prove, substitute."""
    names = {}
    def ab(f):
        if f[0] == "var": return f
        g = (f[0],) + tuple(ab(x) for x in f[1:])
        if g[0] == "iff": return ("var", names.setdefault(g, f"e{len(names)}"))
        return g
    t = ab(T); prem = []
    for g, n in names.items():
        e, a, b = ("var", n), g[1], g[2]
        prem += [("r09", a, b, imp(e, imp(a, b))), ("r10", a, b, imp(e, imp(b, a))), ("r18", a, b, imp(("and", imp(a, b), imp(b, a)), e))]
    for p in list(prem):
        rest = [q for q in prem if q is not p]
        if follows([q[3] for q in rest], t) if rest else taut(t): prem = rest
    phi = t
    for p in reversed(prem): phi = imp(p[3], phi)
    prove(c, phi)
    back = {n: g for g, n in names.items()}
    def full(f):
        if f[0] == "var": return full(back[f[1]]) if f[1] in back else f
        return (f[0],) + tuple(full(x) for x in f[1:])
    f = subst(phi, {n: full(("var", n)) for n in back}); c.th.add(f); c.n += 1     # one use of the substitution rule
    for nm, a, b, _ in prem: f = c.mp(c.ax(nm, A=full(a), B=full(b)), f)
    assert f == T and T in c.th
