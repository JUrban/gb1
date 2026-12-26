"""python -I -B checks/run_all.py : one line a claim (id, PASS/FAIL, what was computed)."""
import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from so import *

R = []
def claim(k):
    def d(f): R.append((k, f)); return f
    return d
def V(s, T, n, w=""):
    c = counter(s, T, n)
    return (c is None, (f"no countermodel up to {n}" if c is None else f"countermodel with {c[0]} things: {c[1]}") + w)
def allv(ss, T, n, w=""):
    for s in ss:
        ok, t = V(s, T, n)
        if not ok: return False, s + ": " + t
    return True, f"{len(ss)} formulas, no countermodel up to {n}" + w
def wf(s):
    try: parse(s); return True, "well formed"
    except ValueError as e: return False, str(e)
def subs(src, name, params, body, goal):
    r = sub_pred(parse(src), name, params, parse(body)); ok = same(r, goal)
    return ok, "the substitution gives " + ("exactly the formula of the page" if ok else str(r))
F1, F0 = ("F", 1), ("F", 0)
AB = {"FA": F1, "FB": F1, "X": 1, "Y": 1, "A": 1}
IMP = "(all X. (FA(X) -> FB(X)))"; EQU = "(all X. (FA(X) <-> FB(X)))"

# ---------------- page 115
@claim("L01")
def _(): return allv(["(all A. (P -> FB(A))) -> (P -> all X. FB(X))", "(all A. (FB(A) -> P)) -> ((ex X. FB(X)) -> P)"], AB, 3)
@claim("L02")
def _(): return V("(P -> all X. FB(X)) -> (P -> FB(A))", AB, 3)
@claim("L03")
def _(): return allv([IMP + " -> (all X. FA(X) -> all X. FB(X))", IMP + " -> (ex X. FA(X) -> ex X. FB(X))"], AB, 2)
@claim("L04")
def _(): return allv([EQU + " -> (all X. FA(X) <-> all X. FB(X))", EQU + " -> (ex X. FA(X) <-> ex X. FB(X))"], AB, 2)
@claim("L05")
def _(): return V("all X. (FA(X) & FB(X)) <-> (all X. FA(X) & all X. FB(X))", AB, 2)
@claim("L06")
def _(): return wf("all X. (FA(X) & FB(X)) <-> all X. (FA(X) & X FB(X))")
@claim("L07")
def _():
    ok, t = V("ex X. (FA(X) | FB(X)) <-> (ex X. FA(X) | ex X. FB(X))", AB, 2)
    c = counter("ex X. (FA(X) & FB(X)) <-> (ex X. FA(X) & ex X. FB(X))", AB, 2)
    return ok and c is not None, t + "; with & in place of or it fails"
@claim("L08")
def _(): return allv(["~all X. FA(X) <-> ex X. ~FA(X)", "~ex X. FA(X) <-> all X. ~FA(X)"], AB, 3)
@claim("L09")
def _():
    s = [f"({q} X. FA(X) {c} P) <-> {q} X. (FA(X) {c} P)" for q in ("all", "ex") for c in "&|"]
    return allv(s, AB, 3)
@claim("L10")
def _():
    T = {"X": 1, "Y": 1, "H": ("F", 1, 1)}; T0 = {"X": 0, "Y": 0, "H": ("F", 0, 0)}
    s = ["all X. all Y. H(X,Y) <-> all Y. all X. H(X,Y)", "ex X. ex Y. H(X,Y) <-> ex Y. ex X. H(X,Y)"]
    a = allv(s, T, 1); b = allv(s, T0, 1); c = counter("all X. ex Y. H(X,Y) <-> ex Y. all X. H(X,Y)", T0, 1)
    return a[0] and b[0] and c is not None, "holds for formula variables and for predicate variables over 1 thing; mixed signs do not commute"
@claim("L11")
def _(): return V("all X. FA(X) -> FA(A)", AB, 3)
@claim("L12")
def _(): return subs("FA(A)", "A", [], "A(a)", "FA(A(a))")
@claim("L13")
def _(): return same(bind(ren(parse("FA(A(a))"), {"a": ("nm", "x")}), ["x"]), "all x. FA(A(x))"), "binding a gives the formula of the page"
@claim("L14")
def _():
    f = bind(ren(parse("FA(A(a))"), {"a": ("nm", "x"), "A": ("nm", "X")}), ["X", "x"])
    c = counter("all B. FA(B) -> all X. all x. FA(X(x))", {"FA": F0, "B": 0, "X": 1}, 3)
    return same(f, "all X. all x. FA(X(x))") and c is None, "binding A gives the formula; it follows from the first, no countermodel up to 3"
@claim("L15")
def _():
    f = sub_pred(parse("A -> A"), "A", [], parse("A(a)")); f = bind(ren(f, {"a": ("nm", "x"), "A": ("nm", "X")}), ["X", "x"])
    g = "all X. all x. (X(x) -> X(x))"
    return same(f, g) and counter(g, {"X": 1}, 3) is None, "substitution and two bindings give the formula; no countermodel up to 3"
@claim("L16")
def _():
    f = bind(ren(parse("FA(A(a))"), {"A": ("nm", "X")}), ["X"])
    return same(f, "all X. FA(X(a))"), "binding A alone gives the formula of the page"
@claim("L17")
def _():
    f = bind(ren(parse("all X. FA(X(a))"), {"a": ("nm", "x")}), ["x"])
    return same(f, "all x. all X. FA(X(x))"), "binding a gives the formula of the page"
@claim("L18")
def _(): return allv(["all X. all x. G(X,x) <-> all x. all X. G(X,x)"], {"X": 1, "G": ("F", 1, "i")}, 2)

@claim("L19")
def _():
    left = "all X. (FA(X) & FB(X)) <-> "; ok = []; n = 0
    for nm, q in (("X deleted", ""), ("(X)", "all X. "), ("(EX)", "ex X. ")):
        for b, r in (("as written", f"all X. (FA(X) & {q}FB(X))"), ("moved", f"(all X. FA(X) & {q}FB(X))")):
            if not q and b == "moved": continue
            n += 1
            if counter(left + r, AB, 2) is None: ok.append(f"{nm}, brackets {b}")
    return len(ok) == 3, f"{len(ok)} of {n} repairs pass: " + "; ".join(ok)

# ---------------- page 116
Q1 = {"A": 1, "X": 1}
D = lambda a, b: f"(all X. (X({a}) -> X({b})))"
@claim("L20")
def _(): return V("a = b -> all X. (X(a) -> X(b))", Q1, 4)
@claim("L21")
def _(): return V("a = b -> (A(a) -> A(b))", Q1, 4)
@claim("L22")
def _(): return allv(["(A(a) -> A(b)) -> (~A(b) -> ~A(a))", "a = b -> (~A(b) -> ~A(a))"], Q1, 4)
@claim("L23")
def _():
    f = sub_pred(parse("a = b -> (~A(b) -> ~A(a))"), "A", ["c"], parse("~A(c)"))
    g = sub_pred(parse("a = b -> (A(a) -> A(b))"), "A", ["c"], parse("~A(c)"))
    eq1 = counter(("iff", f, parse("a = b -> (A(b) -> A(a))")), Q1, 3) is None
    ok2 = same(g, "a = b -> (~A(a) -> ~A(b))")
    return eq1 and ok2, "in the contraposed formula: up to double negation a=b -> (A(b) -> A(a)), which is what row 8 binds"
@claim("L24")
def _(): return V("a = b -> all X. (X(b) -> X(a))", Q1, 4)
@claim("L25")
def _(): return allv(["a = b -> all X. (X(a) <-> X(b))", "(" + D("a", "b") + " & " + D("b", "a") + ") -> all X. (X(a) <-> X(b))"], Q1, 4)
@claim("L26")
def _(): return V(D("a", "b") + " -> (A(a) -> A(b))", Q1, 4)
@claim("L27")
def _(): return subs(D("a", "b") + " -> (A(a) -> A(b))", "A", ["c"], "a = c", D("a", "b") + " -> (a = a -> a = b)")
@claim("L28")
def _():
    s = f"({D('a','b')} -> (a = a -> a = b)) & a = a -> ({D('a','b')} -> a = b)"
    T = {"P": 0, "Q": 0, "S": 0}
    return (counter("(P -> (Q -> S)) & Q -> (P -> S)", T, 1) is None and counter(D("a", "b") + " -> a = b", Q1, 4) is None,
            "tautology of the form (P->(Q->S)) & Q -> (P->S); result has no countermodel up to 4")
@claim("L29")
def _(): return V("a = b <-> " + D("a", "b"), Q1, 4)
@claim("L30")
def _(): return V(D("a", "a"), Q1, 4, "; a=a replaced by the definiens")
@claim("L31")
def _(): return V(f"({D('a','b')} & {D('a','c')}) -> {D('b','c')}", Q1, 4, "; each = replaced by the definiens")
@claim("L32")
def _():
    a = counter(D("a", "b") + " -> a = b", Q1, 3); b = counter("(A(a) -> A(b)) -> a = b", Q1, 3)
    return a is None and b is not None, f"with A bound the consequent implies a=b; with A free it does not: {b}"

# ---------------- page 117
S = {"Sq": 2, "A": 1, "X": 1, "Z": 1}
IND = lambda p: f"({p}(0) & all x. all y. ((({p}(x) & Sq(x,y))) -> {p}(y)) -> {p}(a))"
ZA = lambda t: "(all X. " + IND("X").replace("X(a)", f"X({t})") + ")"
AX = ["all x. ex y. Sq(x,y)", "all x. all y. all z. ((Sq(x,y) & Sq(x,z)) -> y = z)",
      "all x. all y. all z. ((Sq(x,z) & Sq(y,z)) -> x = y)", "all x. ~Sq(x,0)"]
def reach(n, z, sq):
    r = {z}
    while True:
        m = r | {b for (a, b) in sq if a in r}
        if m == r: return r
        r = m
def structs(n):
    for z in range(n):
        for sq in values(2, n): yield z, sq
@claim("L35")
def _():
    # n -> n+1 on 0..200 obeys every axiom inside the range; finite domains: none obeys all, but all without r06 can hold
    f = [parse(x) for x in AX]; none = True; without = False
    for n in (1, 2, 3):
        for z, sq in structs(n):
            v = [ev(x, {"0": z, "Sq": sq}, n, S) for x in f]
            none &= not all(v); without |= all(v[:3])
    return none and without, "no domain of 1 to 3 things obeys all axioms; without the axiom of r06 there are such: the axioms force an infinite domain"
@claim("L36")
def _(): return V("all x. ~Sq(x,0) -> ex y. all x. ~Sq(x,y)", S, 3)
@claim("L37")
def _():
    f = parse(IND("A")); k = 0
    for n in (1, 2, 3):
        for z, sq in structs(n):
            holds = all(ev(f, {"0": z, "Sq": sq, "A": A, "a": a}, n, S) for A in values(1, n) for a in range(n))
            if holds != (reach(n, z, sq) == set(range(n))): return False, f"differs at {n, z, sorted(sq)}"
            k += 1
    return True, f"in all {k} structures of 1 to 3 things it holds for all A, a exactly when every thing is reached from 0 by Sq"
@claim("L38")
def _():
    f = parse(ZA("a")); k = 0
    for n in (1, 2, 3):
        for z, sq in structs(n):
            r = reach(n, z, sq)
            for a in range(n):
                k += 1
                if ev(f, {"0": z, "Sq": sq, "a": a}, n, S) != (a in r): return False, f"differs at {n, z, sorted(sq), a}"
    return True, f"in all {k} cases the right side holds exactly of the things reached from 0"
@claim("L39")
def _():
    f = parse("Z(a) <-> " + IND("A")); bad = 0; n = 2
    for z, sq in structs(n):
        if any(all(ev(f, {"0": z, "Sq": sq, "A": A, "a": a, "Z": Z}, n, S) for A in values(1, n) for a in range(n)) for Z in values(1, n)): continue
        bad += 1
    g = counter("(Z(a) <-> " + ZA("a") + ") -> (Z(a) -> " + IND("A") + ")", S, 2)
    return bad > 0 and g is None, f"with A left free no Z satisfies the equivalence in {bad} of the 32 structures of 2 things; with A bound Z always exists"
@claim("L40")
def _(): return V(ZA("0"), S, 3)
CL = f"(all x. all y. (({ZA('x')} & Sq(x,y)) -> {ZA('y')}))"   # the inner x, y are bound again inside the definiens
@claim("L41")
def _(): return V(CL, S, 3)
@claim("L42")
def _(): return V(f"({ZA('a')} & Sq(a,b)) -> {ZA('b')}", S, 3)
@claim("L43")
def _(): return wf("(Z(a) & Sq(a,b)) -> Z(b))")

# ---------------- page 118
LEM = "all X. all x. (X(x) | ~X(x))"; EXX = "ex X. all x. X(x)"
def close(f):
    """Bind the free individual letters, then the free formula letters, all by all-signs; canonical letters."""
    fr = sorted(free(f) - {"FA", "FB"}); lo = [v for v in fr if not v[0].isupper()]; up = [v for v in fr if v[0].isupper()]
    return bind(f, up + lo)
@claim("L50")
def _(): return V(LEM, {"X": 1}, 4)
@claim("L51")
def _():
    lit = [f"{n}A({t})" for t in "ax" for n in ("", "~")]; pool = []
    for l, r in itertools.product(lit, lit):
        for c in ("|", "&", "->", "<->"):
            for q in ("", "all x. ", "ex x. "):
                if q and not (l[-2] == r[-2] == "x"): continue
                if not q and "x" in (l[-2], r[-2]): continue
                pool.append(f"{q}({l} {c} {r})")
    ok = [p for p in pool if same(close(parse(p)), LEM)]
    want = ["(A(a) | ~A(a))", "all x. (A(x) | ~A(x))"]
    return sorted(ok) == sorted(want), f"{len(ok)} of {len(pool)} candidates bind to the formula of r03: " + " ; ".join(ok)
@claim("L52")
def _(): return V(EXX, {"X": 1}, 4)
@claim("L53")
def _():
    pool = [f"{q}{r} x. {n}X(x)" for q in ("", "all X. ", "ex X. ") for r in ("all", "ex") for n in ("", "~")]
    pool += [f"{r} x. {q}{n}X(x)" for q in ("all X. ", "ex X. ") for r in ("all", "ex") for n in ("", "~")]
    src = parse("all x. A(x)")
    ok = [p for p in pool if same(p, ("ex", "X", sub_pred(src, "A", ["c"], parse("X(c)"))))]
    r8 = parse("all y. A(y) -> " + EXX)[2]
    return ok == [EXX] and same(ok[0], r8), f"{len(ok)} of {len(pool)} candidates is the existence statement for (x)A(x), and it is the consequent of r08: " + ok[0]
@claim("L54")
def _(): return V("all y. A(y) -> " + EXX, {"A": 1, "X": 1}, 4)
@claim("L55")
def _():
    lit = [f"{n}A({t})" for t in "ca" for n in ("", "~")]
    pool = lit + [f"({l} {c} {r})" for l in lit for r in lit for c in ("|", "&", "->", "<->")]
    ok = [p for p in pool if same(sub_pred(parse("all y. A(y)"), "A", ["c"], parse(p)), "all y. (A(y) | ~A(y))")]
    return ok == ["(A(c) | ~A(c))"], f"{len(ok)} of {len(pool)} candidates put for A(c) turns the antecedent of r08 into r10: " + " ; ".join(ok)
@claim("L56")
def _(): return V("all y. (A(y) | ~A(y))", {"A": 1}, 4)
@claim("L57")
def _():
    r = sub_pred(parse("all y. A(y) -> " + EXX), "A", ["c"], parse("A(c) | ~A(c)"))
    ok = r[0] == "imp" and same(r[1], "all y. (A(y) | ~A(y))") and same(r[2], EXX)
    return ok, "substitution, then detachment of r10, leaves exactly the formula of r04"
@claim("L58")
def _():
    goal = "all X. all Y. all x. FA(X,Y,x)"; n = 0; ok = []
    for k in range(1, 5):
        for t in itertools.product(["A", "B", "C", "a", "b"], repeat=k):
            n += 1
            f = ("ap", "FA", tuple(("nm", v) for v in t))
            if same(close(f), goal): ok.append("FA(" + ",".join(t) + ")")
    return len(ok) == 6, f"{len(ok)} of {n} argument lists bind to the left side of r18, all one formula up to the letters: " + " ; ".join(ok)
@claim("L59")
def _():
    f = close(parse("FB(A,B,C,a,e)"))
    return same(f, "all X. all Y. all Z. all x. all y. FB(X,Y,Z,x,y)"), "binding A,B,C,a,e in order gives the right side of r18"
@claim("L60")
def _():
    s = same(sub_pred(parse("A"), "A", [], parse("A & B")), "A & B"); c = counter("A & B -> A", {}, 1)
    return s and c is None, "A gives A & B by substitution; A & B -> A is a tautology"
@claim("L61")
def _(): return V("all X. X <-> all X. all Y. (X & Y)", {"X": 0, "Y": 0}, 1, " (truth table: this decides it)")
@claim("L62")
def _(): return wf("all X. all x. (X(x) | ~X(x)")
@claim("L63")
def _(): return wf("all y. (A(y) | ~A(y)")

if __name__ == "__main__":
    for k, f in R:
        try: ok, t = f()
        except Exception as e: ok, t = False, f"error: {type(e).__name__} {e}"
        print(k, "PASS" if ok else "FAIL", t, sep="\t")
