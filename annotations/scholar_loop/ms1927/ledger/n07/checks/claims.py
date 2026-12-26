"""Claims of pages 43-47 as functions; each returns (True/False, what was computed). 1 is written `one`, < is Lt."""
import os, sys, itertools
from fractions import Fraction as Fr
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from logic import parse, holds, valid_upto, satisfiable_upto, taut, follows, equiv, _signature, instance_of
import sympy as sp

def free(s): return _signature(parse(s))[1]
def subsets(d): return [set((x,) for x, b in zip(d, bs) if b) for bs in itertools.product((0, 1), repeat=len(d))]
def LT(d): return {(a, b) for a in d for b in d if a < b}
def SUC(d): return {(a, b) for a in d for b in d if b == a + 1}

TR = "(Lt(x,y) & Lt(y,z)) -> Lt(x,z)"
TRC = "all x. all y. all z. (Lt(x,y) & Lt(y,z) -> Lt(x,z))"
S1 = "all x. ex y. S(x,y)"
S2 = "ex x. all y. ~S(y,x)"
IND = "P(one) & (all x. all y. (P(x) & Seq(x,y) -> P(y))) -> (all x. P(x))"
COEXT = "all x. ((P(x) -> Q(x)) & (Q(x) -> P(x)))"
ONE = "ex x. (P(x) & (all y. (P(y) -> x = y)))"
TWO = "ex x. ex y. (~(x = y) & P(x) & P(y) & (all z. (P(z) -> x = z | y = z)))"
EXI, UNI = "ex x. A(x)", "all x. all y. (A(x) & A(y) -> x = y)"
PY = "ex x. (A(x,y) & ~B(x,y))"

def L01():
    c = valid_upto("(all x. (E(x) <-> F(x))) -> ((ex x. E(x)) <-> (ex x. F(x)))", 4)
    return c is None, "valid on 1-4 elements; two one-place predicates, no =, so 4 elements decide it: proved"
def L02():
    # contexts built from E(x), G(x) by &, ~, quantifiers; and one context that mentions the predicate itself
    ctx = ["all x. X(x)", "~(ex x. (X(x) & G(x)))", "ex x. all y. (X(x) -> X(y) & G(y))", "all x. (X(x) | ~G(x))"]
    ok = all(valid_upto("(all x. (E(x) <-> F(x))) -> ((%s) <-> (%s))" % (c.replace("X", "E"), c.replace("X", "F")), 4,
                        20_000_000) is None for c in ctx)
    return ok, "4 further contexts with quantifiers and a second predicate G: invariant on 1-4 elements"
def _chain():
    t = sp.symbols("t"); X, Y = sp.Function("X")(t), sp.Function("Y")(t); x, y = sp.symbols("x y"); return t, X, Y, x, y
def L03():
    t, X, Y, x, y = _chain()
    ok = True
    for g in (x**3*y**2 + 5*x*y, sp.sin(x)*sp.exp(y) + x/y, sp.log(1 + x**2)*y**4):
        l = sp.diff(g.subs({x: X, y: Y}), t)
        r = sp.diff(g, x).subs({x: X, y: Y})*sp.diff(X, t) + sp.diff(g, y).subs({x: X, y: Y})*sp.diff(Y, t)
        ok &= sp.simplify(l - r) == 0
    return ok, "chain rule: difference 0 for three functions f and arbitrary x(t), y(t)"
def L04():
    t, X, Y, x, y = _chain(); s = sp.symbols("s"); g = x**3*y**2 + 5*x*y
    p, q = sp.sin(t) + 2, t**2 + 1; phi = s**3 + s         # change of parameter t = phi(s)
    def both(p, q, v):
        a = sp.diff(g.subs({x: p, y: q}), v)
        b = sp.diff(g, x).subs({x: p, y: q})*sp.diff(p, v) + sp.diff(g, y).subs({x: p, y: q})*sp.diff(q, v)
        return sp.simplify(a - b) == 0, a
    o1, a1 = both(p, q, t); o2, a2 = both(p.subs(t, phi), q.subs(t, phi), s)
    ok = o1 and o2 and sp.simplify(a2 - a1.subs(t, phi)*sp.diff(phi, s)) == 0
    # comparing coefficients of the linear form: dt cancels, r11 times 1/dt is r10
    dt, dx, dy = sp.symbols("dt dx dy", nonzero=True); fx, fy = sp.symbols("fx fy")
    ok &= sp.simplify((fx*dx + fy*dy)/dt - (fx*(dx/dt) + fy*(dy/dt))) == 0
    return ok, "same form for t and for s with t=s^3+s; r11 divided by dt is r10"
def L05():
    e = [Fr(0), Fr(1, 2), Fr(3, 4), Fr(7, 8)]
    ok = all(e[n] == 1 - Fr(1, 2**n) for n in range(4)) and all(e[n+1]-e[n] == (1-e[n])/2 for n in range(3))
    ends = [1 - Fr(1, 2**n) for n in range(200)]
    return ok and all(a < b < 1 for a, b in zip(ends, ends[1:])), "ends 1-1/2^n, each part halves the rest, disjoint; 200 parts stay below 1"
def L06():
    return taut("A & (A -> B) -> B") and follows(["A", "A -> B"], "B"), "truth table"
def L07():
    return follows(["B", "B -> C"], "C") and not follows(["B -> C"], "C"), "valid with the B of r05 as other premiss, not without it"
def L08():
    def chain(n):          # premisses A0, A0->A1 ... ; returns derived lines by detachment only
        prem = ["A0"] + [f"A{i} -> A{i+1}" for i in range(n)]; have = {"A0"}; steps = 0
        for p in prem[1:]:
            a, b = p.split(" -> ")
            if a in have: have.add(b); steps += 1
        return prem, f"A{n}" in have, steps
    ok = all(chain(n)[1] and chain(n)[2] == n and follows(chain(n)[0], f"A{n}") for n in range(1, 9))
    return ok, "chains of 1-8 links are correct, link n+1 always joins on (step n to n+1 is one detachment)"
def L09():
    r = [holds("A & B", [], {"A": a, "B": b}, {}) == (a and b) for a in (0, 1) for b in (0, 1)]
    return all(r), "4 rows"
def L10():
    r = [holds("A | B", [], {"A": a, "B": b}, {}) == (a + b >= 1) for a in (0, 1) for b in (0, 1)]
    return all(r) and holds("A | B", [], {"A": 1, "B": 1}, {}), "4 rows, true when both hold"
def L11():
    c = valid_upto("(all x. (A(x) -> B(x))) & A(u) -> B(u)", 4)
    return c is None and taut("(A -> B) <-> ~(A & ~B)"), "from A->B for all x and A(u) follows B(u): valid on 1-4 (decides); only row A true B false excluded"
def L12():
    f3 = lambda x, y, z: x < y < z or z < y < x
    return free("Lt(x,y)") == {"x", "y"} and free("Zw(x,y,z)") == {"x", "y", "z"} and f3(1, 2, 3) and not f3(1, 3, 2), "2 and 3 places, 'between' needs 3"
def L13():
    return free("St(x)") == {"x"} and _signature(("pred", "St", ()))[1] == set(), "one free place, none after the constant is put in"
def L14():
    a = parse("ex x. all y. ~Lt(y,x)"); A = list(range(1, 7))
    even_ok = holds("ex x. (Lt(u,x) & Lt(x,v))", [1, 2, 3], {"Lt": LT([1, 2, 3])}, {"u": 1, "v": 3})
    odd = holds("ex x. (Lt(u,x) & Lt(x,v))", [1, 3], {"Lt": LT([1, 3])}, {"u": 1, "v": 3})
    return even_ok and not odd, "one formula, same constants: true in {1,2,3}, false in {1,3}; without a domain no truth value"
def L15():
    d = list(range(1, 13)); I = {"Lt": LT(d)}
    ok = all(holds(TR, d, I, dict(x=a, y=b, z=c)) for a in d for b in d for c in d)
    return ok, "all 1728 triples from 1-12 (for all numbers by b=a+m, c=b+n)"
def L16():
    c = valid_upto(TR, 3); d = [1, 2, 3, 4]; I = {"Lt": LT(d)}
    ok = all(holds(TR, d, I, dict(x=a, y=b, z=2)) for a in d for b in d)
    return c is not None and free(TR) == {"x", "y", "z"} and ok, f"free: x,y,z; not a law of logic (counter-relation on {c[0]} elements), so the domain matters; partial insertion z=2 still correct"
def L17():
    c = valid_upto("(" + TRC + ") -> (" + TR + ")", 3); d = list(range(1, 9)); I = {"Lt": LT(d)}
    ok = c is None and free(TRC) == set() and holds(TRC, d, I, {})
    # the converse: r10 holds for every x,y,z exactly when r14 holds, in every relation on 1-3 elements
    for n in (1, 2, 3):
        D = list(range(n)); T = list(itertools.product(D, D))
        for bits in itertools.product((0, 1), repeat=len(T)):
            I = {"Lt": {t for t, b in zip(T, bits) if b}}
            ok &= holds(TRC, D, I, {}) == all(holds(TR, D, I, dict(x=a, y=b, z=c)) for a in D for b in D for c in D)
    return ok, "r14 holds iff r10 holds for all values: every relation on 1-3 elements; no free variable; true on 1-8"
def L18():
    d = [1, 2, 3, 4]; I = {"Lt": LT(d)}
    other = holds("all x. all y. all z. (Lt(x,y) & (Lt(y,z) -> Lt(x,z)))", d, I, {})
    return holds(TRC, d, I, {}) and not other, "& before -> true for numbers; the other bracketing false"
def L19():
    defin = valid_upto("(ex x. A(x)) <-> ~(all x. ~A(x))", 2) is None     # first formalisation: Ex dispensable
    # corrected: a leading (x)... before a quantifier-free formula is inherited by subdomains, (Ex)A(x) is not
    big, small = holds(EXI, [0, 1], {"A": {(1,)}}, {}), holds(EXI, [0], {"A": set()}, {})
    kept = all(holds("all x. all y. (A(x) -> A(y))", D, {"A": {p for p in P if p[0] in D}}, {}) or
               not holds("all x. all y. (A(x) -> A(y))", [0, 1, 2], {"A": P}, {}) for P in subsets([0, 1, 2]) for D in ([0], [1], [0, 1], [1, 2]))
    return defin and big and not small and kept, "first form ('not expressible by the earlier signs at all') FAILS: Ex = not-all-not; with (x) only in front of the formula: not expressible, PASS"
def L20():
    d = [1, 2, 3]; I = {"A": LT(d)}
    val = [y for y in d if holds("ex x. A(x,y)", d, I, {"y": y})]
    return free("ex x. A(x,y)") == {"y"} and val == [2, 3], "free: y only; with A = less: true of 2 and 3, i.e. something stands to y in A"
def L21():
    N = 60; ok = all(any(y == x + 1 for y in range(1, N + 2)) for x in range(1, N + 1)); bad = all(any(x == y + 1 for y in range(1, N + 2)) for x in range(1, N + 1))
    return ok and not bad, "numbers 1-60 with S(x,y): y=x+1, true; with the arguments exchanged false at x=1"
def L22():
    N = 60; w = [x for x in range(1, N) if all(x != y + 1 for y in range(1, N))]
    con = satisfiable_upto("(all x. ex y. S(x,y)) & (ex x. all y. ~S(x,y))", 3)
    return w == [1] and con is None, "witness exactly 1; without the exchange of x and y the second formula contradicts the first"
def L23():
    m = satisfiable_upto("(%s) & (%s)" % (S1, S2), 4)
    return m is not None and m[0] == 2, "the two formulas are consistent but have a model with 2 elements: they are only part of the axioms"
def L24():
    full = " & ".join("(%s)" % f for f in (S1, "all x. all y. all z. (S(x,y) & S(x,z) -> y = z)", S2,
            "all x. all y. all z. (S(x,z) & S(y,z) -> x = y)", "all x. all y. ((all z. ~S(z,x)) & (all z. ~S(z,y)) -> x = y)"))
    d = list(range(1, 6)); s = SUC(d)
    ok = satisfiable_upto(full, 4) is None
    ok &= all(holds(f, d, {"S": s}, {}) for f in ("all x. all y. all z. (S(x,y) & S(x,z) -> y = z)", "all x. all y. all z. (S(x,z) & S(y,z) -> x = y)",
                                                 "all x. all y. ((all z. ~S(z,x)) & (all z. ~S(z,y)) -> x = y)"))
    return ok, "with the uniqueness parts written by S and =: no model with 1-4 elements, uniqueness parts true on 1-5"
def L25():
    d = [1, 2, 3]; v = [y for y in d if holds(PY, d, {"A": LT(d), "B": {(1, 2)}}, {"y": y})]
    return free(PY) == {"y"} and v == [3], "free: y only; example gives a proper property of y"
def L26():
    ok = all(holds(IND, d, {"P": P, "Seq": SUC(d)}, {"one": 1}) for n in range(1, 9) for d in [list(range(1, n + 1))] for P in subsets(d))
    c = valid_upto(IND, 3)
    return ok and c is not None and free(IND) == {"one"}, f"every P on the segments 1..n, n to 8; not a law of logic (counterexample on {c[0]} elements), so a real axiom"
def L27():
    ok = all(holds(COEXT, d, {"P": P, "Q": Q}, {}) == (P == Q) for n in range(1, 5) for d in [list(range(n))] for P in subsets(d) for Q in subsets(d))
    return ok, "true exactly when P and Q have the same extension, all pairs on 1-4 elements"
def L28():
    ok = all(holds(ONE, d, {"P": P}, {}) == (len(P) == 1) for n in range(1, 7) for d in [list(range(n))] for P in subsets(d))
    return ok, "true exactly when P has one thing, all P on 1-6 elements"
def L29():
    ok = all(holds(TWO, d, {"P": P}, {}) == (len(P) == 2) for n in range(1, 6) for d in [list(range(n))] for P in subsets(d))
    return ok, "a formula of the same kind says 'exactly two' (all P on 1-5 elements): the exercise is solvable"
def L30():
    a = ONE.replace("P(", "A(")
    ok = valid_upto("(%s) & (%s) <-> (%s)" % (EXI, UNI, a), 6) is None
    ind = satisfiable_upto("(%s) & ~(%s)" % (EXI, UNI), 2) and satisfiable_upto("~(%s) & (%s)" % (EXI, UNI), 2)
    return ok and bool(ind), "both together = exactly one (same as the one-ness formula, 1-6 elements); neither alone suffices"
def L31():
    N = range(1, 40)
    ok = all([x for x in range(1, 42) if x == y + 1] == [y + 1] for y in N)
    oth = [x for x in range(1, 42) if 1 == x + 1]
    return ok and oth == [], "the only x with Seq(y,x) is y+1 (1-39); Seq(x,y) would give y-1 and nothing at 1"
def L32():
    y, x = 5, 5
    return [v for v in range(1, 9) if v == y + 1] == [6] and [v for v in range(1, 9) if x == v + 1] == [4], "eps(Seq) could be y+1 or x-1: 6 against 4 at 5; the index decides"
def L33():
    return all(any(x + z == y for z in range(1, 30)) == (x < y) for x in range(1, 25) for y in range(1, 25)), "with numbers from 1 it is x<y (24x24); with 0 it would be x<=y"
def L34():
    try: parse("R(x,y"); return True, "parsed"
    except ValueError: return False, "not a formula: broken off before the third argument and the bracket"
def L35():
    # n basic one-place predicates, formation by & v - and quantified closed formulas: finitely many up to equivalence
    cnt = []
    for n in (1, 2):
        types = list(itertools.product((0, 1), repeat=n)); have = {tuple(t[i] for t in types) for i in range(n)}
        while True:
            new = have | {tuple(1 - a for a in p) for p in have} | {tuple(a & b for a, b in zip(p, q)) for p in have for q in have}
            if new == have: break
            have = new
        cnt.append(len(have))
    # one relation is enough: "y has n predecessors in a row", n = 0..5, written with (Ex) and Seq
    d = list(range(1, 9)); ext = set()
    for n in range(6):
        g = "y0 = y0" if n == 0 else "".join(f"ex y{i}. (Seq(y{i},y{i-1}) & " for i in range(1, n + 1)) + f"y{n} = y{n}" + ")" * n
        ext.add(tuple(holds(g, d, {"Seq": SUC(d)}, {"y0": v}) for v in d))
    return cnt == [4, 16] and len(ext) == 6, "from 1, 2 properties by & v not: only 4, 16 inequivalent ones; from the relation Seq with (Ex): unboundedly many"
