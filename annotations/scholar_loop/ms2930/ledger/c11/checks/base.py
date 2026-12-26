"""Common tools: registry of claims, the five-valued table of p. 41, a Hilbert proof checker, Hertz sentences, class models."""
import sys, os, itertools
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from logic import *
REG = []


def claim(page, place, kind, says, formal, repair="-", ink="-", status=None, earlier="-", note="-"):
    def deco(fn):
        REG.append(dict(page=page, place=place, kind=kind, says=says, formal=formal, repair=repair, ink=ink,
                        status=status, earlier=earlier, note=note, fn=fn))
        return fn
    return deco


# ---- the valuation of p. 41
def tables(vals, neg=None):
    imp = {(x, y): ("w" if x == y or x == "f" else y) for x in vals for y in vals}

    def land(x, y):
        if x == y or y == "w": return x
        if x == "w": return y
        return "f"

    def lor(x, y):
        if x == y or y == "f": return x
        if x == "f": return y
        return "w"
    T = {"imp": imp, "and": {(x, y): land(x, y) for x in vals for y in vals},
         "or": {(x, y): lor(x, y) for x in vals for y in vals}}
    if neg: T["not"] = neg
    return T


V5, V4 = "wfabc", "wfab"
NEG = dict(w="f", f="w", a="b", b="c", c="a")
AX_I = ["A -> (B -> A)", "(A -> (A -> B)) -> (A -> B)", "(A -> (B -> C)) -> (B -> (A -> C))", "(B -> C) -> ((A -> B) -> (A -> C))"]
AX_II = ["A & B -> A", "A & B -> B"]
II3 = "(A -> B) -> ((A -> C) -> (A -> B & C))"
AX_III = ["A -> A | B", "B -> A | B"]
III3 = "(B -> A) -> ((C -> A) -> (B | C -> A))"
AX_IV = ["(A <-> B) -> (A -> B)", "(A <-> B) -> (B -> A)", "(A -> B) -> ((B -> A) -> (A <-> B))"]
AX_V = ["(A -> B) -> (~B -> ~A)", "A -> ~~A", "~~A -> A"]
AX_V_ALT = ["(A -> B) -> (~B -> ~A)", "(A -> ~A) -> ~A", "~~A -> A"]
DIST = ["A & (B | C) -> (A & B) | (A & C)", "(A | B) & (A | C) -> A | (B & C)",
        "(A & B) | (A & C) -> A & (B | C)", "A | (B & C) -> (A | B) & (A | C)"]


def tv(s, T, **v): return matrix_value(s, v, T)


def rules_ok(T, vals):
    """detachment and the two schemata of p. 40 lead from the value w to the value w"""
    i, k, o = T["imp"], T["and"], T["or"]
    for x, y, z in itertools.product(vals, repeat=3):
        if x == "w" and i[x, y] == "w" and y != "w": return False
        if i[x, y] == "w" == i[x, z] and i[x, k[y, z]] != "w": return False
        if i[y, x] == "w" == i[z, x] and i[o[y, z], x] != "w": return False
    return True


# ---- Hilbert proofs: a list of formulas with reasons, built by functions, then checked line by line
def F(s, **m): return subst(s, m)
def imp(a, b): return ("imp", a, b)


class Proof:
    """add() accepts a line only if it is an instance of an axiom, a detachment, or an application of a schema to PROVED lines."""
    def __init__(self, axioms, rules=()):
        self.axioms, self.rules, self.lines = axioms, rules, {}

    def ax(self, schema, **m):
        assert schema in self.axioms, schema
        f = F(schema, **m); assert instance_of(f, schema) is not None
        self.lines[f] = "axiom"; return f

    def mp(self, ab, a):
        assert ab in self.lines and a in self.lines and mp(a, ab, ab[2])
        self.lines[ab[2]] = "detachment"; return ab[2]

    def rule_and(self, p, q):
        assert "and" in self.rules and p in self.lines and q in self.lines and p[0] == q[0] == "imp" and p[1] == q[1]
        f = imp(p[1], ("and", p[2], q[2])); self.lines[f] = "schema &"; return f

    def rule_or(self, p, q):
        assert "or" in self.rules and p in self.lines and q in self.lines and p[0] == q[0] == "imp" and p[2] == q[2]
        f = imp(("or", p[1], q[1]), p[2]); self.lines[f] = "schema v"; return f

    # derived from group I only
    def chain(self, p, q):          # A->B, B->C gives A->C
        return self.mp(self.mp(self.ax(AX_I[3], A=p[1], B=p[2], C=q[2]), q), p)

    def swap(self, p):              # A->(B->C) gives B->(A->C)
        return self.mp(self.ax(AX_I[2], A=p[1], B=p[2][1], C=p[2][2]), p)

    def contract(self, p):          # A->(A->B) gives A->B
        return self.mp(self.ax(AX_I[1], A=p[1], B=p[2][2]), p)

    def ident(self, a):             # A->A
        return self.contract(self.ax(AX_I[0], A=a, B=a))

    def weak(self, x, p):           # p gives x->p
        return self.mp(self.ax(AX_I[0], A=p, B=x), p)

    def dist(self, p, q):           # X->(A->B), X->A gives X->B   (from I alone)
        return self.contract(self.chain(q, self.swap(p)))


def derive(P, hyps, term):
    """Deduction theorem carried out: from the term (proved formula 'p', ('h',i), ('ap',t,u)) make a proof of
    h0->(h1->(...->value)) by the axioms I and detachment only.  Works innermost hypothesis outwards by carrying the
    whole context as nested antecedents."""
    n = len(hyps)

    def wrap(v, k=0):
        for h in reversed(hyps[k:]): v = imp(h, v)
        return v

    def val(t):
        if t[0] == "h": return hyps[t[1]]
        if t[0] == "ap":
            f = val(t[1]); assert f[0] == "imp" and f[1] == val(t[2]), "types"; return f[2]
        return t[1]

    def S(X, A, B):                 # |- (X->(A->B)) -> ((X->A)->(X->B))
        s1 = P.ax(AX_I[2], A=X, B=A, C=B)                         # ->(A->(X->B))
        s2 = P.ax(AX_I[3], A=X, B=A, C=imp(X, B))                 # (A->(X->B))->((X->A)->(X->(X->B)))
        s3 = P.ax(AX_I[1], A=X, B=B)
        s4 = P.mp(P.ax(AX_I[3], A=imp(X, A), B=imp(X, imp(X, B)), C=imp(X, B)), s3)
        return P.chain(P.chain(s1, s2), s4)

    def lift(k, f):                 # |- f gives |- h0->...->h(k-1)->f
        for h in reversed(hyps[:k]): f = P.weak(h, f)
        return f

    def app(k, pf, pa, A, B):       # |- h0..h(k-1) -> (A->B), same -> A   gives  same -> B
        if k == 0: return P.mp(pf, pa)
        X = hyps[k - 1]
        s = lift(k - 1, S(X, A, B))
        a1 = app(k - 1, s, pf, imp(X, imp(A, B)), imp(imp(X, A), imp(X, B)))
        return app(k - 1, a1, pa, imp(X, A), imp(X, B))

    def go(t):
        if t[0] == "p": return lift(n, t[1])
        if t[0] == "h":
            i = t[1]; f = P.ident(hyps[i])
            # hi -> (h(i+1) -> ... -> hi)
            tail = hyps[i]
            for h in reversed(hyps[i + 1:]):
                step = P.ax(AX_I[0], A=tail, B=h); f = P.chain(f, step); tail = imp(h, tail)
            return lift(i, f)
        a = val(t[2]); b = val(t)
        return app(n, go(t[1]), go(t[2]), a, b)
    v = go(term)
    assert v in P.lines and v == wrap(val(term))
    return v


def ap(t, *us):
    for u in us: t = ("ap", t, u)
    return t


# ---- Hertz sentences
def sent(s):
    l, r = s.replace(" ", "").split("->"); return frozenset(l), r


def cut(minors, major):
    """Syllogism: every minor X->y with y on the left of the major; the other elements of the major are accessory."""
    left, z = major; ys = [y for _, y in minors]
    if not all(y in left for y in ys): return None
    out = set(left) - set(ys)
    for X, _ in minors: out |= X
    return frozenset(out), z


def closure(X, axioms):
    X = set(X)
    while True:
        new = {z for Y, z in axioms if Y <= X} - X
        if not new: return X
        X |= new


# ---- predicates of one subject: a model is the set of kinds (rows of the truth table) that occur; exhaustive
def class_models(names, empty=False):
    kinds = [dict(zip(names, b)) for b in itertools.product((True, False), repeat=len(names))]
    for r in range(0 if empty else 1, len(kinds) + 1):
        for m in itertools.combinations(kinds, r): yield m


def ALL(s, m): return all(value(s, k) for k in m)
def SOME(s, m): return any(value(s, k) for k in m)
