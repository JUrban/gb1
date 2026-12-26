"""Small proof objects for Hilbert-style derivations (axiom instances, detachment, the page's schemata),
with bracket abstraction by group I alone, and an independent checker.  Formulas are parse trees of logic.py."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from logic import *

AX = {  # groups of whole.md page 22 (I 4 in the form of the row that is derivable: composition)
 "I1": "A -> (B -> A)", "I2": "(A -> (A -> B)) -> (A -> B)", "I3": "(A -> (B -> C)) -> (B -> (A -> C))",
 "I4": "(B -> C) -> ((A -> B) -> (A -> C))",
 "II1": "A & B -> A", "II2": "A & B -> B", "II3": "(A -> B) -> ((A -> C) -> (A -> B & C))",
 "III1": "A -> A | B", "III2": "B -> A | B", "III3": "(B -> A) -> ((C -> A) -> (B | C -> A))",
 "IV1": "(A <-> B) -> (A -> B)", "IV2": "(A <-> B) -> (B -> A)", "IV3": "(A -> B) -> ((B -> A) -> (A <-> B))"}
AX = {k: parse(v) for k, v in AX.items()}
P = parse
def imp(*f):
    r = f[-1]
    for x in reversed(f[:-1]): r = ("imp", x, r)
    return r
def ax(n, **m): return ("ax", n, subst(AX[n], m))
def hyp(f): return ("hyp", None, P(f) if isinstance(f, str) else f)
def app(p, *qs):
    for q in qs:
        f = p[2]
        if f[0] != "imp" or f[1] != q[2]: raise ValueError(f"cannot detach {show(q[2])} from {show(f)}")
        p = ("mp", (p, q), f[2])
    return p
def rule(name, p, q): 
    a, b = p[2], q[2]
    if name == "conj": c = imp(a[1], ("and", a[2], b[2]))
    if name == "disj": c = imp(("or", a[1], b[1]), a[2])
    if name == "conj2": c = imp(a[1], a[2][1], ("and", a[2][2], b[2][2]))
    return ("rule", (name, p, q), c)
def free(p):
    if p[0] == "hyp": return {p[2]}
    if p[0] == "mp": return free(p[1][0]) | free(p[1][1])
    if p[0] == "rule": return free(p[1][1]) | free(p[1][2])
    return set()
def lam(h, p):
    h = h[2]; Y = p[2]
    if p[0] == "hyp" and Y == h:
        return app(ax("I2", A=h, B=h), ax("I1", A=h, B=h))
    if h not in free(p): return app(ax("I1", A=Y, B=h), p)
    if p[0] != "mp": raise ValueError("a schema may not be applied under a hypothesis")
    M, N = p[1]; X = N[2]; inM, inN = h in free(M), h in free(N)
    if not inM: return app(ax("I4", A=h, B=X, C=Y), M, lam(("hyp", None, h), N))
    CP = app(ax("I3", A=h, B=X, C=Y), lam(("hyp", None, h), M))      # X -> (h -> Y)
    if not inN: return app(CP, N)
    return app(ax("I2", A=h, B=Y), app(ax("I4", A=h, B=X, C=imp(h, Y)), CP, lam(("hyp", None, h), N)))
def check(p, allowed, goal):
    """True if p is a closed proof of goal from the allowed axioms, schemata and named formulas (dict or names)."""
    used = {}
    def go(p):
        k, d, f = p
        if k == "ax":
            if d not in allowed: raise ValueError(f"{d} not allowed")
            if instance_of(f, AX[d]) is None: raise ValueError("not an instance")
            used[d] = used.get(d, 0) + 1; return
        if k == "mp":
            go(d[0]); go(d[1])
            if not mp(d[1][2], d[0][2], f): raise ValueError("detachment")
            used["mp"] = used.get("mp", 0) + 1; return
        if k == "rule":
            n, a, b = d
            if n not in allowed or free(a) or free(b): raise ValueError("schema")
            go(a); go(b); a, b = a[2], b[2]
            ok = {"conj": lambda: a[1] == b[1] and f == imp(a[1], ("and", a[2], b[2])),
                  "disj": lambda: a[2] == b[2] and f == imp(("or", a[1], b[1]), a[2]),
                  "conj2": lambda: a[1] == b[1] and a[2][1] == b[2][1] and f == imp(a[1], a[2][1], ("and", a[2][2], b[2][2]))}[n]()
            if not ok: raise ValueError("schema form")
            used[n] = used.get(n, 0) + 1; return
        raise ValueError("open hypothesis")
    go(p)
    if p[2] != P(goal): raise ValueError(f"proves {show(p[2])}")
    return used
def lams(hs, p):
    for h in reversed(hs): p = lam(h, p)
    return p

def disj_target():                       # B v C -> {(B -> A) -> ((C -> A) -> A)} by the schema
    b, c, f, g = map(hyp, ("B", "C", "B -> A", "C -> A"))
    return rule("disj", lams([b, f, g], app(f, b)), lams([c, f, g], app(g, c)))
def III3_from_schema():
    f, g, d = map(hyp, ("B -> A", "C -> A", "B | C"))
    return lams([f, g, d], app(disj_target(), d, f, g))
def pair_formula(a="A", b="B"):          # A -> (B -> A & B) by the two-premiss schema
    a, b = hyp(a), hyp(b)
    return rule("conj2", ax("I1", A=a[2], B=b[2]), lams([a, b], b))
def II3_from_pair(J):
    f, g, a = map(hyp, ("A -> B", "A -> C", "A"))
    return lams([f, g, a], app(J, app(f, a), app(g, a)))
def pair_by_II3(M, N):
    X, Y = M[2], N[2]; h = ("hyp", None, X)
    return app(ax("II3", A=X, B=X, C=Y), lam(h, h), app(ax("I1", A=Y, B=X), N), M)
def dist1():
    x, q, r = map(hyp, ("p & (q | r)", "q", "r")); p_ = app(ax("II1", A="p", B="q | r"), x)
    G = P("p & q | p & r")
    l = lam(q, app(ax("III1", A="p & q", B="p & r"), pair_by_II3(p_, q)))
    s = lam(r, app(ax("III2", A="p & q", B="p & r"), pair_by_II3(p_, r)))
    return lam(x, app(ax("III3", A=G, B="q", C="r"), l, s, app(ax("II2", A="p", B="q | r"), x)))
def dist2():
    x, q, r = map(hyp, ("(p | q) & (p | r)", "q", "r")); G = P("p | q & r")
    inl = ax("III1", A="p", B="q & r")
    s = lam(r, app(ax("III2", A="p", B="q & r"), pair_by_II3(q, r)))
    inner = lam(q, app(ax("III3", A=G, B="p", C="r"), inl, s, app(ax("II2", A="p | q", B="p | r"), x)))
    return lam(x, app(ax("III3", A=G, B="p", C="q"), inl, inner, app(ax("II1", A="p | q", B="p | r"), x)))
def II3_with_IV():
    """with group IV the one-premiss schema of p. 40 does give II 3): E = (B <-> (B -> C)) does the work of B & C"""
    E = P("B <-> (B -> C)"); e = ("hyp", None, E); b, c = hyp("B"), hyp("C"); BC = P("B -> C")
    e_bc = app(ax("I2", A="B", B="C"), app(ax("IV1", A="B", B=BC), e))
    e_b = app(ax("IV2", A="B", B=BC), e, e_bc)
    r = rule("conj", lam(e, e_b), lam(e, app(e_bc, e_b)))
    mk = app(ax("IV3", A="B", B=BC), app(ax("I1", A=BC, B="B"), app(ax("I1", A="C", B="B"), c)), app(ax("I1", A="B", B=BC), b))
    return II3_from_pair(lams([b, c], app(r, mk)))
