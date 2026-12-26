"""Hilbert proofs made from typed lambda terms, then checked line by line by an independent checker."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from logic import parse, show, instance_of, mp, atoms

SCH = {"I1": "A -> (B -> A)", "I2": "(A -> (A -> B)) -> (A -> B)",
       "I3": "(A -> (B -> C)) -> (B -> (A -> C))", "I4": "(B -> C) -> ((A -> B) -> (A -> C))",
       "II1": "A & B -> A", "II2": "A & B -> B", "II3": "(A -> B) -> ((A -> C) -> (A -> B & C))",
       "III1": "A -> A | B", "III2": "B -> A | B", "III3": "(B -> A) -> ((C -> A) -> (B | C -> A))",
       "IV1": "E -> (A -> B)", "IV2": "E -> (B -> A)", "IV3": "(A -> B) -> ((B -> A) -> E)"}
I = ["I1", "I2", "I3", "I4"]
P = lambda s: parse(s) if isinstance(s, str) else s
imp = lambda a, b: ("imp", P(a), P(b))


def ax(label, f): return ("ax", label, P(f))
def v(n, t): return ("v", n, P(t))
def app(f, *a):
    for x in a:
        f = ("app", f, x)
    return f
def rule(name, prems, f): return ("rule", name, tuple(prems), P(f))


def ty(m):
    if m[0] == "app":
        t = ty(m[1]); assert t[0] == "imp" and t[1] == ty(m[2]), (show(t), show(ty(m[2])))
        return t[2]
    return m[2] if m[0] != "rule" else m[3]


def free(n, m): return m[1] == n if m[0] == "v" else m[0] == "app" and (free(n, m[1]) or free(n, m[2]))


def lam(x, m):
    """abstraction, with the four formulas of group I only"""
    n, T = x[1], x[2]; U = ty(m)
    if m == x:
        return app(ax("I2", imp(imp(T, imp(T, T)), imp(T, T))), ax("I1", imp(T, imp(T, T))))
    if not free(n, m):
        return app(ax("I1", imp(U, imp(T, U))), m)
    F, N = m[1], m[2]; Y = ty(N)
    inF, inN = free(n, F), free(n, N)
    if N == x and not inF:
        return F
    B = ax("I4", imp(imp(Y, U), imp(imp(T, Y), imp(T, U))))
    if not inF:
        return app(B, F, lam(x, N))
    if not inN:
        return app(ax("I3", imp(imp(T, imp(Y, U)), imp(Y, imp(T, U)))), lam(x, F), N)
    return app(ax("I2", imp(imp(T, imp(T, U)), imp(T, U))), lam(x, app(B, F, lam(x, N))))


def lams(xs, m):
    for x in reversed(xs):
        m = lam(x, m)
    return m


def lines(m):
    out = []; idx = {}
    def go(m):
        if m in idx: return idx[m]
        if m[0] == "app":
            j = (go(m[1]), go(m[2])); r = ("mp",) + j
        elif m[0] == "rule":
            r = ("rule", m[1]) + tuple(go(p) for p in m[2])
        else:
            r = (m[0], m[1])
        out.append((ty(m), r)); idx[m] = len(out) - 1; return idx[m]
    go(m); return out


def rule_ok(name, ps, c):
    if name == "conj":      # A->B, A->C / A->B&C
        return len(ps) == 2 and all(p[0] == "imp" for p in ps) and ps[0][1] == ps[1][1] and c == ("imp", ps[0][1], ("and", ps[0][2], ps[1][2]))
    if name == "disj":      # B->A, C->A / BvC->A
        return len(ps) == 2 and all(p[0] == "imp" for p in ps) and ps[0][2] == ps[1][2] and c == ("imp", ("or", ps[0][1], ps[1][1]), ps[0][2])
    if name == "conj2":     # A->(A'->B), A->(A'->C) / A->(A'->B&C)
        p, q = ps
        return p[1] == q[1] and p[2][1] == q[2][1] and c == ("imp", p[1], ("imp", p[2][1], ("and", p[2][2], q[2][2])))
    return False


def check(m, goal, allowed, rules=(), given=()):
    """number of lines if every line is right and the last is goal, else 0.  given: extra formulas used as they stand"""
    L = lines(m)
    for i, (f, r) in enumerate(L):
        if r[0] == "ax":
            if r[1] == "given":
                ok = any(f == P(g) or instance_of(f, P(g)) is not None for g in given)
            else:
                ok = r[1] in allowed and instance_of(f, SCH[r[1]]) is not None
        elif r[0] == "mp":
            ok = max(r[1:]) < i and L[r[1]][0] == ("imp", L[r[2]][0], f)
        elif r[0] == "rule":
            ok = r[1] in rules and max(r[2:]) < i and rule_ok(r[1], [L[j][0] for j in r[2:]], f)
        else:
            ok = False
        if not ok:
            return 0
    return len(L) if L[-1][0] == P(goal) else 0
