"""Shared pieces: value tables of pp. 41-42, proof terms for group I, syllogisms on complexes, monadic (Venn) decision."""
import os, sys, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from logic import *

# ---------- tables of p. 41 (implication, &, v) and p. 42 (negation)
def tables(vals):
    imp = {}; an = {}; o = {}
    for x in vals:
        for y in vals:
            imp[x, y] = "w" if x == y or x == "f" else y
            an[x, y] = (x if x == y else y if x == "w" else x if y == "w" else "f")
            o[x, y] = (x if x == y else y if x == "f" else x if y == "f" else "w")
    return {"imp": imp, "and": an, "or": o}
V5 = list("wfabc"); V4 = list("wfab")
T5 = tables(V5); T5["not"] = dict(w="f", f="w", a="b", b="c", c="a")
T4 = tables(V4)

I = ["A -> (B -> A)", "(A -> (A -> B)) -> (A -> B)", "(A -> (B -> C)) -> (B -> (A -> C))",
     "(B -> C) -> ((A -> B) -> (A -> C))"]
II12 = ["A & B -> A", "A & B -> B"]
II3 = "(A -> B) -> ((A -> C) -> (A -> B & C))"
III = ["A -> A | B", "B -> A | B", "(B -> A) -> ((C -> A) -> (B | C -> A))"]
IFF = "((%s) -> (%s)) & ((%s) -> (%s))"
eqv = IFF % ("A", "B", "B", "A")
IV = [f"({eqv}) -> (A -> B)", f"({eqv}) -> (B -> A)", f"(A -> B) -> ((B -> A) -> ({eqv}))"]
Vgr = ["(A -> B) -> (~B -> ~A)", "(A -> ~A) -> ~A", "A -> ~~A", "~~A -> A"]
DIST = ["A & (B | C) -> (A & B) | (A & C)", "(A | B) & (A | C) -> A | (B & C)"]

def bad(fs, T, vals):
    """the formulas that do not always take the value w"""
    return [f for f in fs if matrix_taut(f, T, {"w"}, vals)]
def mv(s, T, **v):
    v = {**{x: x for x in "wfabc"}, **v}
    return matrix_value(parse(s), v, T)
def rules_ok(T, vals):
    """detachment, and the schema A->B, A->C / A->B&C (and its dual) lead from w to w"""
    i, a, o = T["imp"], T["and"], T["or"]
    return (all(y == "w" for y in vals if i["w", y] == "w") and
            all(i[x, a[y, z]] == "w" for x in vals for y in vals for z in vals if i[x, y] == i[x, z] == "w") and
            all(i[o[y, z], x] == "w" for x in vals for y in vals for z in vals if i[y, x] == i[z, x] == "w"))

# ---------- proof terms: group I = typed lambda terms; constants = axiom schemata; RC = the schema as a rule
class Infer:
    def __init__(s): s.n = 0; s.sub = {}
    def new(s): s.n += 1; return ("var", f"?{s.n}")
    def res(s, t):
        while t[0] == "var" and t[1] in s.sub: t = s.sub[t[1]]
        return t if t[0] == "var" else (t[0],) + tuple(s.res(x) for x in t[1:])
    def unify(s, a, b):
        a, b = s.res(a), s.res(b)
        if a == b: return
        if a[0] == "var" and a[1][0] == "?":
            if a[1] in atoms(b): raise TypeError("cyclic")
            s.sub[a[1]] = b
        elif b[0] == "var" and b[1][0] == "?": s.unify(b, a)
        elif a[0] == b[0] and a[0] != "var":
            for x, y in zip(a[1:], b[1:]): s.unify(x, y)
        else: raise TypeError(f"{show(a)} against {show(b)}")
    def inst(s, schema):
        f = parse(schema); m = {n: s.new() for n in atoms(f)}
        return subst(f, m)
    def ty(s, t, env):
        k = t[0]
        if k == "v": return env[t[1]]
        if k == "ax": return s.inst(t[1])
        if k == "lam":
            a = s.new(); return ("imp", a, s.ty(t[2], {**env, t[1]: a}))
        if k == "app":
            f = s.ty(t[1], env)
            for u in t[2:]:
                r = s.new(); s.unify(f, ("imp", s.ty(u, env), r)); f = r
            return f
        if k == "RC":                       # premises without open hypotheses
            p, q, r = s.new(), s.new(), s.new()
            s.unify(s.ty(t[1], {}), ("imp", p, q)); s.unify(s.ty(t[2], {}), ("imp", p, r))
            return ("imp", p, ("and", q, r))
def proves(term, goal):
    s = Infer()
    try: s.unify(s.ty(term, {}), parse(goal)); return True
    except TypeError: return False

# ---------- sentences (complex -> element) and the syllogism
def S(t):
    l, r = t.replace(" ", "").split("->"); return frozenset(l), r
def cut(minors, major):
    """conclusion of the syllogism: the elements delivered by the minors are replaced by their antecedents"""
    K, h = major
    if any(x not in K for _, x in minors): return None
    out = set(K) - {x for _, x in minors}
    for b, _ in minors: out |= b
    return frozenset(out), h
def closure(X, ax):
    X = set(X); ch = True
    while ch:
        ch = False
        for b, h in ax:
            if b <= X and h not in X: X.add(h); ch = True
    return X
AX43 = [S(x) for x in ("abc->u", "gh->f", "cd->v", "gi->k", "df->w", "guvr->s", "kuvw->r")]
GOAL = S("abcdghi->s")
# worked proof of p. 44: (minors, major, conclusion as read)
PROOF44 = [([S("guvr->s")], S("uvwrfks->s"), S("guvwrfk->s")),
           ([S("kuvw->r")], S("guvwrfk->s"), S("guvwfk->s")),
           ([S("abc->u"), S("cd->v"), S("df->w"), S("gi->k")], S("guvwfk->s"), S("abcdfgi->s")),
           ([S("gh->f")], S("abcdfgi->s"), S("abcdghi->s"))]

# ---------- monadic sentences: a domain is a non-empty set of inhabited cells, so this is a full decision
def domains(names):
    cells = [dict(zip(names, b)) for b in itertools.product((True, False), repeat=len(names))]
    for m in range(1, 2 ** len(cells)):
        yield [c for i, c in enumerate(cells) if m >> i & 1]
def All(f, D): f = parse(f); return all(value(f, c) for c in D)
def Ex(f, D): f = parse(f); return any(value(f, c) for c in D)
SENT = {"a": lambda x, y, D: All(f"{x} -> {y}", D), "e": lambda x, y, D: All(f"{x} -> ~{y}", D),
        "i": lambda x, y, D: Ex(f"{x} & {y}", D), "o": lambda x, y, D: Ex(f"{x} & ~{y}", D)}
FIG = {1: ("MP", "SM"), 2: ("PM", "SM"), 3: ("MP", "MS"), 4: ("PM", "MS")}   # p. 46 r24-r25 as read
DOM3 = list(domains("SMP"))
def cellsent(D):
    return {(q, x + y): SENT[q](x, y, D) for q in "aeio" for x, y in itertools.permutations("SMP", 2)}
TAB3 = [(cellsent(D), all(any(c[t] for c in D) for t in "SMP")) for D in DOM3]
def mode(v, fig, existence):
    p, q = fig
    return all(t[v[2], "SP"] for t, e in TAB3 if (e or not existence) and t[v[0], p] and t[v[1], q])
LIST46 = {1: ["barbara", "celarent", "darii", "ferio"], 2: ["cesare", "camestres", "festino", "baroco"],
          3: ["darapti", "disamis", "datisi", "felapton", "bocardo", "ferison"],
          4: ["bamalip", "camenes", "dimatis", "fesapo", "fresison"]}
BRACKET = {(3, "darapti"), (3, "felapton"), (4, "bamalip"), (4, "fesapo")}
def vow(n): return "".join(c for c in n if c in "aeio")[:3]

# ---------- Lewis: -p ordinary, ~p "impossible" = true in no world open from here; reflexive models up to 3 worlds
def models(names, nmax=3):
    for n in range(1, nmax + 1):
        pairs = [(i, j) for i in range(n) for j in range(n) if i != j]
        for r in range(2 ** len(pairs)):
            R = {(i, i) for i in range(n)} | {p for k, p in enumerate(pairs) if r >> k & 1}
            for vs in itertools.product(*[range(2 ** n)] * len(names)):
                yield n, R, dict(zip(names, vs))
def lew(f, w, M):
    n, R, v = M
    if isinstance(f, str): return bool(v[f] >> w & 1)
    if f[0] == "-": return not lew(f[1], w, M)
    if f[0] == "~": return all(not lew(f[1], u, M) for u in range(n) if (w, u) in R)
    if f[0] == "&": return lew(f[1], w, M) and lew(f[2], w, M)
