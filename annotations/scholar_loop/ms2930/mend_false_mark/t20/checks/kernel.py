"""Derivations as lists of steps over the formulas of units/c28/checks/so.py; check() accepts a step only by the rules of
pages 064 (I, II, III) and 114; lift() is the induction of answer.md as a program."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "units/c28/checks"))
from so import F, tok, close, inst, free, counter, atoms, pv, _kind, tr
import itertools
CONST = {"0", ("Sq", 2)}                       # proper names: neither substituted nor bound
fv = lambda f: free(f) - CONST
imp = lambda a, b: ("imp", a, b)
conj = lambda a, b: ("and", a, b)
class No(Exception): pass
def need(c, why):
    if not c: raise No(why)
def taut(f):
    S = set(); atoms(f, S); S = sorted(S, key=str); need(len(S) <= 12, "too many atoms")
    return all(pv(f, dict(zip(S, b))) for b in itertools.product((True, False), repeat=len(S)))
def bind(f, q, v): n, k = _kind(v); need((n if k is None else v) not in CONST, "a proper name"); return (q, k, close(f, n, k))

def conclude(rule, a, D):
    """the formula the step yields from the earlier formulas D; raises No if the rule does not allow it"""
    if rule == "prem": return a[0]
    if rule == "taut": need(taut(a[0]), "not identical"); return a[0]
    if rule == "ax": need(a[0] in AX, "no basic formula"); return AX[a[0]]
    if rule == "mp": p, q = D[a[0]], D[a[1]]; need(q[0] == "imp" and q[1] == p, "Schlussschema"); return q[2]
    if rule == "sub":                           # variable v by a variable/name, or by (parameters, formula)
        i, v, t = a; return inst(bind(D[i], "all", v), t)
    i, v = a; f = D[i]; need(f[0] == "imp", "no implication"); _, l, r = f
    if rule == "all": need(v not in fv(l), "variable in the antecedent"); return imp(l, bind(r, "all", v))
    if rule == "ex": need(v not in fv(r), "variable in the consequent"); return imp(bind(l, "ex", v), r)
    n, k = v; t = (tuple(f"p{j}" for j in range(k)), ("pred", n, tuple(f"p{j}" for j in range(k))))   # a bare formula variable
    if rule == "allinv": need(r[:2] == ("all", k), "no (X)"); return imp(l, inst(r, t))
    if rule == "exinv": need(l[:2] == ("ex", k), "no (EX)"); return imp(inst(l, t), r)
    raise No(rule)
AX = {"all": F("$(x)A(x) \\seq A(a)$"), "ex": F("$A(a) \\seq (Ex)A(x)$"),
      "refl": F("$a=a$"), "leib": F("$a=b \\seq (A(a) \\seq A(b))$")}

class Der:
    def __init__(s): s.steps = []; s.D = []
    def add(s, rule, *a): f = conclude(rule, a, s.D); s.steps.append((rule, a, f)); s.D.append(f); return len(s.D) - 1
    def by(s, f, *idx):
        """f from lines idx by the propositional calculus: one identical formula and detachments"""
        g = f
        for i in reversed(idx): g = imp(s.D[i], g)
        k = s.add("taut", g)
        for i in idx: k = s.add("mp", i, k)
        return k
    def last(s): return s.D[-1]
    def gen(s, i, *vs):
        """binding without antecedent (page 067), from the schema"""
        for v in vs:
            t = ("pred", "Q0", ()); T = imp(t, t); j = s.by(imp(T, s.D[i]), i); j = s.add("all", j, v)
            i = s.by(s.D[j][2], j)
        return i
    def drop(s, i, t):
        """from (x)F(x) to F(a), from (X)F(X) to F(A)"""
        f = s.D[i]
        if f[1] is None:                        # put F for A in (x)A(x) -> A(a)
            j = s.add("ax", "all"); z = "c9"; j = s.add("sub", j, "a", z)
            j = s.add("sub", j, ("A", 1), (("p",), inst(f, "p"))); j = s.add("sub", j, z, t)
            return s.add("mp", i, j)
        T = imp(("pred", "Q0", ()), ("pred", "Q0", ())); j = s.by(imp(T, f), i); j = s.add("allinv", j, t)
        return s.by(s.D[j][2], j)
def check(steps):
    """re-check from nothing; returns (last formula, set of premises used)"""
    D, prem = [], set()
    for rule, a, f in steps:
        for i in (a[:2] if rule == "mp" else a[:1] if rule in ("sub", "all", "ex", "allinv", "exinv") else ()):
            need(isinstance(i, int) and 0 <= i < len(D), "no earlier line")
        need(conclude(rule, a, D) == f, "wrong line"); D.append(f)
        if rule == "prem": prem.add(f)
    return D[-1], prem

def lift(steps, P, force=False):
    """from a derivation of G out of P: a derivation of P -> G without premise.  force: do not ask P to be closed"""
    need(force or not fv(P), "premise not closed"); E = Der(); m = []; I = lambda g: imp(P, g)
    for rule, a, f in steps:
        if rule == "prem": need(a[0] == P, "another premise"); j = E.add("taut", I(P))
        elif rule in ("taut", "ax"): i = E.add(rule, *a); j = E.by(I(f), i)
        elif rule == "mp": j = E.by(I(f), m[a[0]], m[a[1]])
        elif rule == "sub": j = E.add("sub", m[a[0]], *a[1:])
        else:
            i, v = a; _, l, r = steps[i][2]
            if rule in ("all", "allinv"): j = E.by(imp(conj(P, l), r), m[i])
            else: j = E.by(imp(l, imp(P, r)), m[i])
            j = E.add(rule, j, v); j = E.by(I(f), j)
        if E.D[j] != I(f): raise No(f"{rule}: P -> G not reached")
        m.append(j)
    return E

def closure(f, vs):
    for v in vs: f = bind(f, "all", v)
    return f
def equivalence(A, va, B, vb, d1, d2):
    """d1: B out of A, d2: A out of B (functions Der, line of premise -> line).  Returns the derivation of clA ~ clB."""
    out = Der(); ends = []
    for X, vx, Y, vy, d in ((A, va, B, vb, d1), (B, vb, A, va, d2)):
        need(set(vx) == fv(X) and set(vy) == fv(Y), "prefix does not match the free variables")
        E = Der(); P = closure(X, vx); i = E.add("prem", P)
        for v in reversed(vx): i = E.drop(i, v)
        need(E.D[i] == X, "dropping"); i = d(E, i); need(E.D[i] == Y, "not the other formula"); E.gen(i, *vy)
        f, pr = check(E.steps); need(f == closure(Y, vy) and pr <= {P}, "closed derivation")
        L = lift(E.steps, P); f, pr = check(L.steps); need(f == imp(P, closure(Y, vy)) and not pr, "lifted derivation")
        off = len(out.D)
        for rule, a, _ in L.steps:
            a = (a[0]+off, a[1]+off) if rule == "mp" else a if rule in ("taut", "ax") else (a[0]+off,) + a[1:]
            out.add(rule, *a)
        ends.append(len(out.D) - 1)
    out.by(("iff", closure(A, va), closure(B, vb)), *ends); f, pr = check(out.steps); need(not pr, "premise left"); return out
def back(eq, A, va, B, vb):
    """from the equivalence of the closures: B out of A"""
    E = Der()
    for rule, a, _ in eq.steps: E.add(rule, *a)
    e = len(E.D) - 1; i = E.add("prem", A); i = E.gen(i, *va); i = E.by(closure(B, vb), i, e)
    for v in reversed(vb): i = E.drop(i, v)
    return check(E.steps) == (B, {A})
