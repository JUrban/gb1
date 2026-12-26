"""Every claim of pages 63, 65, 66, 67.  python -I -B checks/run_all.py prints  Lnn <TAB> PASS|FAIL <TAB> what was computed.
Implication '->', all x. / ex x. ; D stands for a German letter without argument where B(..) stands beside it."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(ROOT, "tools"), HERE]
import logic
from logic import *
import candidates

V = lambda s, n=3: valid_upto(s, n) is None          # no countermodel up to n
free = lambda f: logic._signature(parse(f) if isinstance(f, str) else f)[1]


def swap(f, m):
    """Put names for names everywhere, bound or free (m: name -> name), simultaneously."""
    g = lambda v: m.get(v, v)
    k = f[0]
    if k == "pred": return ("pred", f[1], tuple(g(a) for a in f[2]))
    if k == "eq": return ("eq", g(f[1]), g(f[2]))
    if k in ("all", "ex"): return (k, g(f[1]), swap(f[2], m))
    if k == "var": return f
    return (f[0],) + tuple(swap(x, m) for x in f[1:])


def bound(f):
    if f[0] in ("all", "ex"): return {f[1]} | bound(f[2])
    if f[0] in ("pred", "eq", "var"): return set()
    return set().union(*[bound(x) for x in f[1:]])


def well_formed(f):
    """His formation rule: x, y, z only bound, a, b, c only free, no quantifier over a letter already used inside."""
    def clash(g):
        if g[0] in ("all", "ex"): return g[1] in bound(g[2]) or clash(g[2])
        if g[0] in ("pred", "eq", "var"): return False
        return any(clash(x) for x in g[1:])
    return not (free(f) & set("xyz")) and not (bound(f) & set("abc")) and not clash(f)


def schema_all(f, v="a", q="x"):
    """D -> B(v)  gives  D -> all q. B(q), if v is not in D and q not in B(v); otherwise None."""
    d, b = f[1], f[2]
    if v in free(d) or q in bound(b) or q in free(b): return None
    return ("imp", d, ("all", q, swap(b, {v: q})))


# the instance on which the procedure of page 66 is run: a stands also in D and in B(b), x is bound in B(b), y is absent
START = parse("P(a) -> all x. (P(a) | S(b,x))")
STAR = swap(swap(START, {"a": "c"}), {"b": "a"})
STARSTAR = ("imp", STAR[1], swap(STAR[2], {"x": "y", "y": "x"}))
END66 = schema_all(STARSTAR)

C = {}
def claim(n):
    def deco(f): C[n] = f; return f
    return deco


@claim(1)
def _(): return V("(all x. A(x)) -> A(a)") and V("A(a) -> ex x. A(x)"), "both formulas: no countermodel up to 3"

@claim(2)
def _():
    concl = None       # as transcribed nothing stands under the line
    c = [s for s in ("A", "B", "~A", "~B") if follows(["A", "A -> B"], s) and not follows(["A"], s)]
    return concl is not None and concl in c, f"no conclusion under the line as transcribed; conclusions got only by using both premises: {c}"

@claim(3)
def _():
    up = parse("D -> B(x)"); ink = parse("D -> B(a)")
    return "a" in free(up) and well_formed(up), f"upper formula with B(x): a does not occur, x free, well formed {well_formed(up)}; with B(a): {'a' in free(ink) and well_formed(ink)}"

@claim(4)
def _():
    return V("(all a. (D -> B(a))) -> (D -> all x. B(x))") and V("(all a. (B(a) -> D)) -> ((ex x. B(x)) -> D)"), "both schemata sound, no countermodel up to 3"

@claim(5)
def _():
    r = taut("P -> P") and not V("B(a) -> all x. B(x)") and not V("(ex x. B(x)) -> B(a)")
    return r, "a in the other member: from B(a) -> B(a) both schemata give refutable formulas (2 elements)"

@claim(6)
def _():
    ok = well_formed(parse("all x. P(x)")) and well_formed(parse("ex x. P(x)"))
    return ok and not well_formed(parse("all x. all x. R(x,x)")), "P(a) gives formulas; from all x. R(x,a) the letter x clashes"

@claim(7)
def _():
    t = "".join(open(f"{ROOT}/page{p}/text.md", encoding="utf-8").read() for p in ("063", "065", "066", "067"))
    s = {k: len(re.findall(r, t)) for k, r in (("->", r"\\seq|\\to(?![a-z])"), ("&", r"\\&"), ("v", r"\\lor|\\vee"), ("bar", r"\\overline"), ("~", r"\\sim"), ("|", r"\\vert"))}
    return {k for k, n in s.items() if n} == {"->", "&", "v", "bar", "~"}, f"connectives used on the four pages: {s}"

@claim(8)
def _():
    L = [("A & A", "A"), ("A | A", "A"), ("A & B", "B & A"), ("A | B", "B | A"), ("A & (B & C)", "(A & B) & C"), ("A | (B | C)", "(A | B) | C"),
         ("A & (B | C)", "(A & B) | (A & C)"), ("A | (B & C)", "(A | B) & (A | C)")]
    return all(equiv(*x) for x in L), "idempotent, commutative, associative, distributive laws"

@claim(9)
def _(): return equiv("~(A & B)", "~A | ~B") and equiv("~(A | B)", "~A & ~B") and equiv("~~A", "A"), "De Morgan twice, double negation"

@claim(10)
def _(): return equiv("A -> (B -> C)", "B -> (A -> C)") and equiv("A -> (B -> C)", "(A & B) -> C"), "exchange; import and export"

@claim(11)
def _(): return equiv("A -> (A -> B)", "A -> B"), "truth table"

@claim(12)
def _(): return equiv("A -> (B & C)", "(A -> B) & (A -> C)"), "truth table"

@claim(13)
def _(): return equiv("A -> (B | C)", "(A -> B) | (A -> C)"), "truth table"

@claim(14)
def _():
    n, o = candidates.p65_r10()
    return equiv("(A | B) -> C", "(A -> C) & (B -> C)") and "(A | B) -> C" in o, f"{n} forms tried, {len(o)} pass: {o}"

@claim(15)
def _(): return equiv("A -> B", "~A | B"), "truth table"

@claim(16)
def _():
    n, o = candidates.p65_r13()
    return "(A -> B) & (B -> A)" in o, f"{n} forms tried, {len(o)} pass, 2 of them a conjunction of two implications"

@claim(17)
def _():
    try: r = equiv("A <-> B", "(~A | B) & (~B | A")
    except ValueError: r = None
    return bool(r), f"as transcribed: closing bracket missing, no formula; with it equivalent: {equiv('A <-> B', '(~A | B) & (~B | A)')}"

@claim(18)
def _(): return equiv("A <-> B", "(A & B) | (~A & ~B)"), "truth table"

@claim(19)
def _(): return equiv("A <-> B", "B <-> A"), "truth table"

@claim(20)
def _(): return equiv("A <-> ~B", "~(A <-> B)") and equiv("A <-> ~B", "~A <-> B"), "truth tables"

@claim(21)
def _(): return equiv("A -> B", "~B -> ~A"), "truth table"

@claim(22)
def _():
    return equiv("B & (A | ~A)", "B") and equiv("B | (A & ~A)", "B") and not equiv("B | (A | ~A)", "B") and not equiv("B & (A & ~A)", "B"), "both pass; with the two parts exchanged both fail"

@claim(23)
def _(): return follows(["A"], "B -> A") and follows(["A"], "A | B"), "A yields B -> A and A | B"

@claim(24)
def _(): return all(follows(["A -> B"], s) for s in ("(A & C) -> (B & C)", "(A | C) -> (B | C)", "(C -> A) -> (C -> B)")), "three rules follow from A -> B"

@claim(25)
def _():
    return follows(["A & B"], "A") and follows(["A -> (B & C)"], "A -> B") and not follows(["(A & B) -> C"], "A -> C"), "whole formula and consequent: yes; antecedent: no"

@claim(26)
def _():
    return all(follows(list("ABCDE"[:n]), " & ".join("ABCDE"[:n])) for n in range(2, 6)), "2 to 5 premises"

@claim(28)
def _(): return follows(["A -> B", "B -> C"], "A -> C"), "truth table"

@claim(29)
def _(): return follows(["A <-> B", "B <-> C"], "A <-> C"), "truth table"

@claim(30)
def _(): return follows(["A <-> B", "A <-> C"], "B <-> C"), "order of the ink: first two give the third"

@claim(31)
def _():
    n, o = candidates.p66_r12()
    return "(all x. A(x)) -> A(a)" in o, f"{n} forms tried, {len(o)} pass: {o}; only the first is the formula of page 63"

@claim(32)
def _(): return swap(parse("(all x. A(x)) -> A(a)"), {"a": "b"}) == parse("(all x. A(x)) -> A(b)"), "b for a, sign for sign"

@claim(33)
def _():
    got = swap(parse("(all x. A(x)) -> A(b)"), {"x": "y"})
    return got == parse("(all y. A(y)) -> A(c)"), f"renaming x to y gives {show(got)}, not A(c); with A(b): {got == parse('(all y. A(y)) -> A(b)')}"

@claim(34)
def _(): return V("(all b. (D -> B(b))) -> (D -> all y. B(y))"), "schema with b and y sound up to 3; the start of the procedure"

@claim(35)
def _():
    return STAR == parse("P(c) -> all x. (P(c) | S(a,x))") and "a" not in free(STAR[1]), f"{show(START)} becomes {show(STAR)}; a is not in the antecedent"

@claim(36)
def _():
    c = {"A*": STAR[1], "B*(a)": STAR[2], "B**(a)": STARSTAR[2]}
    ok = [k for k, f in c.items() if "x" in bound(f) and "a" in free(f)]
    return ok == ["B*(a)"] and schema_all(STAR) is None and END66 is not None, f"expressions where x must give way before the schema applies: {ok}"

@claim(37)
def _():
    return END66 == parse("P(c) -> all x. all y. (P(c) | S(x,y))") and V(show(END66), 2), f"schema gives {show(END66)}"

@claim(38)
def _():
    return "x" in bound(STARSTAR[2]), f"after the exchange x in the formula: {'x' in bound(STARSTAR[2])}; before it: {'x' in bound(STAR[2])}"

@claim(39)
def _():
    g = swap(swap(END66, {"c": "a"}), {"x": "y", "y": "x"})
    return g == ("imp", START[1], ("all", "y", swap(START[2], {"b": "y"}))), f"a for c, x and y exchanged: {show(g)}"

@claim(40)
def _(): return schema_all(STAR) is None, "x is still bound in B*(a): schema not applicable"

@claim(41)
def _():
    return V("(all a. (D -> (E -> B(a)))) -> (D -> (E -> all x. B(x)))"), "two antecedents, no countermodel up to 3"

@claim(42)
def _(): return V("(all a. B(a)) -> all x. B(x)") and V("(all a. ((D | ~D) -> B(a))) -> all x. B(x)"), "no antecedent; also through an identical antecedent"

@claim(43)
def _():
    pre = "(all y. ex x. R(y,x)) -> ex x. R(a,x)"
    r1 = V(pre, 2) and not V("all x. ((all y. ex x. R(y,x)) -> ex x. R(x,x))", 2)
    r2 = V("R(a,a) | ~R(a,a)", 2) and not V("all x. (R(x,a) | ~R(a,a))", 2)
    return r1 and r2, "x in B(a), or a outside the argument place: valid premise, refutable conclusion (2 elements)"

@claim(44)
def _(): return V("(all b. B(b)) -> all y. B(y)"), "no countermodel up to 3"

@claim(45)
def _():
    ax = parse("(all x. A(x)) -> A(a)")
    r = mp(ax[1], ax, ax[2]) and swap(ax, {"x": "y"}) == parse("(all y. A(y)) -> A(a)") and V("(all x. R(x,a)) -> R(a,a)")
    return r, "detachment from the first formula; holds also with a elsewhere in the formula"

@claim(46)
def _(): return V("A(a) -> ex x. A(x)") and V("R(a,a) -> ex x. R(x,a)"), "also with a left standing elsewhere, no countermodel up to 3"

@claim(47)
def _(): return not V("(all x. R(x,a)) -> ex x. all x. R(x,x)", 2), "x bound in A(a): countermodel with 2 elements"

@claim(48)
def _():
    return V("(D -> A(a)) -> (D -> ex x. A(x))") and follows(["B -> P", "P -> Q"], "B -> Q") and V("(R(a,a) -> R(a,a)) -> (R(a,a) -> ex x. R(x,a))"), "chain with A(a) -> ex x. A(x); no condition on a needed"

@claim(49)
def _():
    return V("(all a. (A(a) -> D)) -> ((ex x. A(x)) -> D)") and not V("(A(a) -> A(a)) -> ((ex x. A(x)) -> A(a))"), "sound with a at the argument place only; refutable when a is also in B"

@claim(50)
def _(): return taut("P -> P") and V("A(a) -> A(a)"), "identical formula"

@claim(51)
def _(): return V("A(a) -> ex x. A(x)") and V("(all x. A(x)) -> A(a)"), "no countermodel up to 3"

@claim(52)
def _(): return not V("(ex x. A(x)) -> A(a)") and not V("A(a) -> all x. A(x)"), "countermodels with 2 elements for both; both hold with 1 element"


if __name__ == "__main__":
    for n in sorted(C):
        ok, what = C[n]()
        print(f"L{n:02d}\t{'PASS' if ok else 'FAIL'}\t{what}")
