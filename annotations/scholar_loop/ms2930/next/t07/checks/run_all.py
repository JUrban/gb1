"""Checks for page 97, r17.2.  Own exact decision for closed one-place formulas: a structure counts only through
the non-empty set of kinds of things in it (a kind = the set of letters true of the thing)."""
import os, sys, itertools
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, R + "/tools")
from logic import parse, _signature, atoms
N = 0; BAD = 0
def K(ok, text):
    global N, BAD; N += 1; BAD += not ok; print(f"K{N:02d} {'PASS' if ok else 'FAIL'} {text}")

def comp(f, L, pr):
    k = f[0]
    if k == "var": i = pr.index(f[1]); return lambda T, e, p: p[i]
    if k == "pred": i = L.index(f[1]); a = f[2][0]; return lambda T, e, p: bool(e[a] >> i & 1)
    if k == "not": g = comp(f[1], L, pr); return lambda T, e, p: not g(T, e, p)
    if k in ("all", "ex"):
        x = f[1]; g = comp(f[2], L, pr); q = all if k == "all" else any
        return lambda T, e, p: q(g(T, {**e, x: t}, p) for t in T)
    g = comp(f[1], L, pr); h = comp(f[2], L, pr)
    return {"and": lambda T, e, p: g(T, e, p) and h(T, e, p), "or": lambda T, e, p: g(T, e, p) or h(T, e, p),
            "imp": lambda T, e, p: not g(T, e, p) or h(T, e, p), "iff": lambda T, e, p: g(T, e, p) == h(T, e, p)}[k]
def valid(s, things=None):
    """exact; with things=n: only structures of at most n kinds, which for one-place letters is: on n things"""
    f = parse(s); pr, fr = _signature(f); assert not fr and all(a == 1 for a in pr.values())
    L = sorted(pr); P = sorted(atoms(f)); g = comp(f, L, P); Q = range(2 ** len(L))
    return all(g(T, {}, p) for n in range(1, min(things or 99, len(Q)) + 1) for T in itertools.combinations(Q, n)
               for p in itertools.product((False, True), repeat=len(P)))
eq = lambda a, b: valid(f"({a}) <-> ({b})")
J = lambda op, xs: "(" + f" {op} ".join(xs) + ")"

# calibration
K(valid("(all x. A(x)) -> ex x. A(x)") and not valid("(ex x. A(x)) -> all x. A(x)") and not valid("all x. ex y. (A(x) | ~A(y)) & A(y)"), "the decision program tells known valid from known invalid formulas")
# sense 1: the member of r14-r16, itself a disjunction of units
K(eq("(all x. A(x)) | p", "all x. (A(x) | p)"), "step a: an all-unit is drawn forward over v")
K(eq("(ex x. A(x)) | ex x. B(x)", "ex x. (A(x) | B(x))"), "step b: two existence units unite over v")
K(eq("p | ex v. A(v)", "ex v. (p | A(v))"), "step c: the existence sign is drawn forward over v")
K(eq("~all x. A(x)", "ex x. ~A(x)") and eq("~ex x. A(x)", "all x. ~A(x)"), "step d: a barred unit is a unit of the other kind")
K(eq("p", "p & (p | ~p)") and eq("all x. A(x)", "all x. ex v. A(x)") and eq("ex v. A(v)", "all x. ex v. A(v)"), "step e: a missing all- or existence sign may be put in idle")
ok = True; X = "xyz"
for m in range(4):
    for k in range(4 - m):
        if m + k == 0: continue
        A = [f"A{i}" for i in range(m)]; C = [f"C{i}" for i in range(k)]
        l = J("|", [f"(all x. {a}(x))" for a in A] + [f"(ex v. {c}(v))" for c in C])
        r = "".join(f"all {X[i]}. " for i in range(max(m, 1))) + "ex v. " + J("|", [f"{a}({X[i]})" for i, a in enumerate(A)] + [f"{c}(v)" for c in C])
        ok &= eq(l, r)
K(ok, "disjunction of m all-units and k existence units ~ r20, every m+k = 1, 2, 3, decided")
# sense 2: a member of the disjunctive form, a conjunction of units
bad = "(ex v. C(v)) & ex v. ~C(v)"
K(not eq(bad, "ex v. (C(v) & ~C(v))"), "for a conjunction of units the uniting of existence signs is wrong")
K(eq(f"(all x. A(x)) & (all y. B(y)) & {bad}", "all x. all y. ex v. (A(x) & B(y) & (C(x) <-> ~C(v)))"), "yet the ledger's own example (L44) does have the form r20, with another matrix")
def G(k):
    xs = [f"x{i}" for i in range(1, k)]
    H = [J("|", [f"C{i}({x})" for x in xs]) if xs else None for i in range(k)]
    cl = []
    for i in range(k):
        pre = [H[j] for j in range(i)] + ([f"~{H[i]}"] if xs else [])
        cl.append(f"({J('&', pre)} -> C{i}(v))" if pre else f"C{i}(v)")
    return "".join(f"all {x}. " for x in xs), J("&", cl)
ok = True
for k in (1, 2, 3):
    pre, g = G(k); ok &= eq(J("&", [f"(ex v. C{i}(v))" for i in range(k)]), pre + "ex v. " + g)
K(ok, "k existence units joined by &: ~ (x1)..(x_{k-1})(Ev)G with the matrix of answer.md, k = 1, 2, 3, decided")
pre, g = G(2)
K(eq("(all y. A(y)) & (ex v. C0(v)) & ex v. C1(v)", f"all y. {pre} ex v. (A(y) & {g})"), "an all-unit joined by & goes in as well")
# k = 4 through hit sets: kinds are subsets of {C0..C3}
import numpy as np
first = lambda h: next((i for i in range(4) if not h >> i & 1), None)
bits = np.arange(1, 65536); has = [bits >> t & 1 == 1 for t in range(16)]
good = np.ones(65535, bool); right = np.ones(65535, bool); some = []
for i in range(4):
    s = np.zeros(65535, bool)
    for t in range(16):
        if t >> i & 1: s |= has[t]
    some.append(s); good &= s
for c in itertools.combinations_with_replacement(range(16), 3):
    i = first(c[0] | c[1] | c[2])
    if i is not None: right &= ~(has[c[0]] & has[c[1]] & has[c[2]]) | some[i]
K(bool((good == right).all()), "the same for k = 4: all 65535 sets of kinds")
# what decides
K(valid("(all x. A(x)) | ~all x. A(x)") and not valid("all x. A(x)") and not valid("~all x. A(x)"), "a valid disjunction with no valid member: validity cannot be asked of the members of a disjunction")
K(eq("(all x. ex v. (A(x) | B(v))) | all x. ex v. (B(x) & C(v))", "all x. all y. ex v. ((A(x) | B(v)) | (B(y) & C(v)))"), "r20-formulas joined by v give an r20-formula")
# the example of page 98 follows sense 1
a = "((all x. (M(x) -> P(x))) & ex x. (S(x) & M(x))) -> ex x. (S(x) & P(x))"
b = "(ex x. (M(x) & ~P(x))) | (all x. (~S(x) | ~M(x))) | ex x. (S(x) & P(x))"
c = "all x. ex y. (~S(x) | ~M(x) | (M(y) & ~P(y)) | (S(y) & P(y)))"
K(eq(a, b) and eq(b, c) and valid(c) and valid(c, 1), "page 98 (darii): the formula, its disjunction of three units, and (x)(Ey){..} are equivalent and valid; valid on one thing")
print(f"{N - BAD} of {N} pass"); sys.exit(BAD > 0)
