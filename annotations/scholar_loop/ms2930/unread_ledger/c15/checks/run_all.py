"""Checks for pages 59-62.  Run in the folder: python -I -B checks/run_all.py   (one line a claim)
Fraktur A, B, C without argument: U, V, W; with argument: A(x), B(x), C(x).  The individual constants 0 and 1 are the free
variables o and i.  A rule "from P(a) infer Q" is checked as: in every structure, if P holds for all values
of its free variables then so does Q (domains 1..n)."""
import sys, os, itertools
sys.path.insert(0, "tools")
import logic
from logic import *

OUT = []


def claim(num):
    def deco(f):
        try:
            ok, what = f()
        except Exception as e:                       # an ill-formed formula is a FAIL, reported as such
            ok, what = False, f"{type(e).__name__}: {e}"
        OUT.append((num, "PASS" if ok else "FAIL", what))
        return f
    return deco


def closure(f):
    f = parse(f) if isinstance(f, str) else f
    for v in sorted(logic._signature(f)[1]):
        f = ("all", v, f)
    return f


def rule(prem, concl, n=3, keep=()):
    """None if concl holds for all values wherever all prem do; keep: free variables that are constants."""
    f = parse(concl)
    for p in prem:
        g = parse(p)
        for v in sorted(logic._signature(g)[1]):
            if v not in keep:
                g = ("all", v, g)
        f = ("imp", g, f)
    return valid_upto(f, n)


def val(s, n=3):
    c = valid_upto(s, n)
    return c is None, f"no countermodel up to {n}" if c is None else f"countermodel with {c[0]} elements: {c[2]}"


def rul(prem, concl, n=3, keep=()):
    c = rule(prem, concl, n, keep)
    return c is None, f"no countermodel to the step up to {n}" if c is None else f"step refuted with {c[0]} elements"


def rename(f, old, new):
    """Rename the bound variable old to new throughout f, refusing every collision."""
    if f[0] in ("all", "ex"):
        if f[1] == old:
            def names(g):
                if g[0] == "pred": return set(g[2])
                if g[0] == "eq": return set(g[1:])
                if g[0] in ("all", "ex"): return {g[1]} | names(g[2])
                return set().union(*[names(x) for x in g[1:] if isinstance(x, tuple)])
            if new in names(f[2]):
                raise ValueError(f"collision {old}->{new}")
            return (f[0], new, put(f[2], old, new))
        return (f[0], f[1], rename(f[2], old, new))
    if f[0] in ("pred", "eq", "var"):
        return f
    return (f[0],) + tuple(rename(x, old, new) for x in f[1:])


def put(f, old, new):
    """Replace the free variable old by new."""
    r = lambda a: new if a == old else a
    if f[0] == "pred": return ("pred", f[1], tuple(r(a) for a in f[2]))
    if f[0] == "eq": return ("eq", r(f[1]), r(f[2]))
    if f[0] == "var": return f
    if f[0] in ("all", "ex"): return f if f[1] == old else (f[0], f[1], put(f[2], old, new))
    return (f[0],) + tuple(put(x, old, new) for x in f[1:])


# ---------------------------------------------------------------- page 59
@claim("L01")
def _():
    c = rule(["A(a)"], "all x. A(x)")
    return c is None, "rule A(a) / (x)A(x): " + ("no countermodel up to 3" if c is None else "refuted")


@claim("L02")
def _():
    a = taut("P -> (T | ~T -> P)")                                   # prefix the tautology
    b = rule(["T | ~T -> A(a)"], "T | ~T -> all x. A(x)") is None    # the schema with antecedent
    c = follows(["T | ~T -> Q", "T | ~T"], "Q")                      # drop it again
    return a and b and c, f"prefixing {a}, schema {b}, dropping {c}"


@claim("L03")
def _():
    ok = True
    for k in range(1, 6):
        left = sorted((n, 1) for n in range(1, k + 1))
        for m in range(2, 101): left += [(n, m) for n in range(1, k + 1)]
        right = [(n, m) for m in range(1, 101) for n in range(1, k + 1)]
        ok &= sorted(left) == sorted(right) and len(right) == 100 * k
    return ok, "same terms on both sides, 100k of them, k = 1..5"


@claim("L04")
def _():
    diff = []
    for N in range(1, 5):
        s = lambda e: sum(e(n, m) for n in range(1, N + 1) for m in range(1, N + 1))
        diff.append((s(lambda n, m: (n + 2 * m) ** n), s(lambda n, m: (n + 2 * m) ** m)))
    return any(a != b for a, b in diff), "values for the ranges 1..N, N = 1..4: " + str(diff)


R = ["all x. all y. (A(x) | B(x,y))", "all x. all y. (A(x) | B(y,x))", "all x. all y. (A(x) | B(y,y))"]


@claim("L05")
def _():
    d = [valid_upto(f"({p}) <-> ({q})", 2) is not None for p, q in itertools.combinations(R, 2)]
    lit = [valid_upto(f"({p}) <-> all x. (A(x) | B(x,x))", 2) is not None for p in R]
    return all(d), f"pairs told apart on 2 elements: {d}; each differs from the literal reading: {lit}"


# ---------------------------------------------------------------- page 60
@claim("L06")
def _():
    # First version kept a wrong test for "a occurs" (it also matched the a of "all") and let (x)(x<x) through.
    cand = [(s, t) for s in "ax" for t in "ax" if {s, t} == {"a", "x"}]        # a predicate with two subjects, x and a
    good = [f"all x. L({s},{t})" for s, t in cand if valid_upto(f"(all x. L({s},{t})) <-> all x. L(x,a)", 2) is not None]
    return good == ["all x. L(a,x)"], f"candidates with x and a in the two places that differ from (x)(x<a): {good}"


@claim("L07")
def _():
    F = [f"{q} x. {r} y. L({s})" for q in ("all", "ex") for r in ("all", "ex") for s in ("x,y", "y,x") if q != r]
    d = all(valid_upto(f"({p}) <-> ({q})", 3) is not None for p, q in itertools.combinations(F, 2))
    # over the numbers each number has a greater one; initial segment check
    nat = all(any(x < y for y in range(0, 60)) for x in range(0, 59))
    return d and nat, f"{len(F)} mixed combinations, pairwise different: {d}; for each x < 59 there is a greater y: {nat}"


@claim("L08")
def _(): return val("A(a) -> ex x. A(x)")


@claim("L09")
def _():
    cand = {"(Ex)B(x) -> A": "(ex x. B(x)) -> U", "(x)B(x) -> A": "(all x. B(x)) -> U",
            "A -> (Ex)B(x)": "U -> ex x. B(x)", "A -> (x)B(x)": "U -> all x. B(x)"}
    sound = [k for k, v in cand.items() if rule(["B(a) -> U"], v) is None]
    weaker = valid_upto("((ex x. B(x)) -> U) -> ((all x. B(x)) -> U)", 3) is None
    use = [k for k in sound if k.startswith("(Ex)")]                  # row 12 applies the schema and writes (Ex)
    return use == ["(Ex)B(x) -> A"], f"sound: {sound}; second follows from first: {weaker}; with the use in r12 left: {use}"


@claim("L10")
def _():
    good = rule(["B(a) -> U"], "(ex x. B(x)) -> U") is None
    inA = rule(["B(a) -> D(a)"], "(ex x. B(x)) -> D(a)", 2) is not None
    inB = rule(["E(a,a) -> U"], "(ex x. E(x,a)) -> U", 2) is not None
    return good and inA and inB, f"condition kept: sound {good}; a also in the succedent: refuted {inA}; a also elsewhere in the antecedent: refuted {inB}"


@claim("L11")
def _(): return val("a = b -> b = a")


@claim("L12")
def _():
    c = valid_upto("(ex x. x = b) -> b = a", 2)
    shape = put(parse("x = b"), "x", "a") == parse("a = b")
    return c is not None and shape, f"has the shape of the schema: {shape}; false in a domain of {c[0]} elements, b, a = {c[2]}"


def r12sub(a, b):
    return show(put(put(parse("(ex x. x = b) -> b = a"), "a", a), "b", b))


@claim("L13")
def _():
    got = r12sub(a="o", b="i"); want = show(parse("(ex x. x = o) -> o = i"))
    alt = r12sub(a="i", b="o")
    return got == want, f"1 for b, 0 for a gives {got}; the page has {want}; 0 for b, 1 for a gives {alt}"


@claim("L14")
def _():
    c = put(parse("c = o"), "c", "x") == parse("x = o")
    return c and valid_upto("c = o -> ex x. x = o", 3) is None, "instance of A(a) -> (Ex)A(x) with x = 0 for A(x); no countermodel up to 3"


@claim("L15")
def _():
    return put(parse("c = o -> ex x. x = o"), "c", "o") == parse("o = o -> ex x. x = o"), "0 put for the free variable of r17 gives r18.4 sign for sign"


@claim("L16")
def _():
    a = valid_upto("o = o -> ~(ex x. x = o)", 2); b = valid_upto("~(ex x. x = o)", 2)
    good = mp("o = o", "o = o -> ex x. x = o", "ex x. x = o")
    return a is None, f"with the bar as negation the conclusion is false in every domain ({a[0]} element is enough); without it, detachment: {good}"


@claim("L17")
def _():
    ok = mp("ex x. x = o", "(ex x. x = o) -> o = i", "o = i")
    return ok and 0 != 1, f"detachment from r19 (without bar) and r15: {ok}; 0 = 1 is false of the numbers"


@claim("L18")
def _():
    ok = [valid_upto(f"{v} = o -> ex x. x = o", 3) is None and put(parse(f"{v} = o"), v, "x") == parse("x = o") for v in "ca"]
    return all(ok), f"letter c: {ok[0]}; letter a: {ok[1]}: the calculation does not choose"


# ---------------------------------------------------------------- page 61
@claim("L19")
def _(): return rul(["all x. (A(x) -> B(x))", "all x. (B(x) -> C(x))"], "(A(a) -> B(a)) & (B(a) -> C(a))")


@claim("L20")
def _(): return follows(["P -> Q", "Q -> R"], "P -> R"), "tautology"


@claim("L21")
def _(): return rul(["A(a) -> C(a)"], "all x. (A(x) -> C(x))")


@claim("L22")
def _(): return rul(["all x. (A(x) -> B(x))"], "A(a) -> B(a)")


@claim("L23")
def _(): return follows(["P -> Q"], "P & R -> Q & R"), "tautology"


@claim("L24")
def _():
    i = put(parse("B(x) & C(x)"), "x", "a") == parse("B(a) & C(a)")
    return valid_upto("B(a) & C(a) -> ex x. (B(x) & C(x))", 3) is None and i, "B(x) & C(x) put for A(x) in the axiom; no countermodel up to 3"


@claim("L25")
def _(): return follows(["P & R -> Q & R", "Q & R -> S"], "P & R -> S"), "tautology (chain of r13.2 and r14)"


@claim("L26")
def _():
    s = r"(Ex)(\mathfrak{A}(x) \& \mathfrak{C}(x)) \to (Ex)(\mathfrak{B}(x) \& \mathfrak{C} x))"
    return s.count("(") == s.count(")"), f"opening brackets {s.count('(')}, closing {s.count(')')}: not a formula as it stands"


@claim("L27")
def _(): return rul(["A(a) & C(a) -> ex x. (B(x) & C(x))"], "(ex x. (A(x) & C(x))) -> ex x. (B(x) & C(x))")


@claim("L28")
def _():
    a = mp("ex x. (A(x) & C(x))", "(ex x. (A(x) & C(x))) -> ex x. (B(x) & C(x))", "ex x. (B(x) & C(x))")
    b = rule(["all x. (A(x) -> B(x))", "ex x. (A(x) & C(x))"], "ex x. (B(x) & C(x))") is None
    alt = rule(["all x. (A(x) -> B(x))", "ex x. (A(x) & B(x))"], "ex x. (B(x) & C(x))", 2) is None
    return a and b, f"detachment from r11 and r16: {a}; whole inference up to 3: {b}; with B instead of C in the corrected letter of r11: {alt}"


@claim("L29")
def _(): return val("(all x. (A(x) -> B(x))) & (all x. (B(x) -> C(x))) -> all x. (A(x) -> C(x))")


@claim("L30")
def _(): return val("(all x. (A(x) -> B(x))) & (ex x. (A(x) & C(x))) -> ex x. (B(x) & C(x))")


# ---------------------------------------------------------------- page 62
H = "(all x. all y. A(x,y)) -> "


@claim("L31")
def _(): return val(H + "all y. A(a,y)", 3)


@claim("L32")
def _(): return val("(all y. A(a,y)) -> A(a,b)", 3)


@claim("L33")
def _(): return follows(["P -> Q", "Q -> R"], "P -> R") and valid_upto(H + "A(a,b)", 3) is None, "chain; result has no countermodel up to 3"


@claim("L34")
def _(): return rul([H + "A(a,b)"], H + "all x. A(x,b)")


@claim("L35")
def _():
    f = put(parse(H + "all x. A(x,b)"), "b", "a")
    return f == parse(H + "all x. A(x,a)"), "a put for b gives r07 sign for sign"


@claim("L36")
def _():
    return rename(parse("all x. A(x,a)"), "x", "y") == parse("all y. A(y,a)"), "x renamed y, no collision"


@claim("L37")
def _(): return rul([H + "all y. A(y,a)"], H + "all x. all y. A(y,x)")


@claim("L38")
def _():
    f = parse("all x. all y. A(y,x)"); seq = [show(f)]
    for o, n in (("x", "z"), ("y", "x"), ("z", "y")):
        f = rename(f, o, n); seq.append(show(f))
    try:
        rename(parse("all x. all y. A(y,x)"), "x", "y"); direct = "goes"
    except ValueError as e:
        direct = str(e)
    return f == parse("all y. all x. A(x,y)"), " / ".join(seq) + "; x to y at once: " + direct


@claim("L39")
def _(): return val(H + "all y. all x. A(x,y)", 3)


@claim("L40")
def _():
    s = put(parse("U -> B(c)"), "c", "a") == parse("U -> B(a)")
    r = rule(["U -> B(a)"], "U -> all x. B(x)") is None
    n = rename(parse("U -> all x. B(x)"), "x", "y") == parse("U -> all y. B(y)")
    return s and r and n, f"a put for c {s}, schema {r}, x renamed y {n}"


@claim("L41")
def _():
    cand = ["all x. B(x)", "ex x. B(x)", "U -> all x. B(x)", "U -> ex x. B(x)", "all x. (U -> B(x))"]
    ok = [c for c in cand if show(rename(parse(c), "x", "y")) in (show(parse("all y. B(y)")), show(parse("U -> all y. B(y)")))]
    return ok == ["all x. B(x)", "U -> all x. B(x)"], f"renaming inside it x to y gives r17 for: {ok}"


@claim("L42")
def _():
    s = put(parse("B(c) -> U"), "c", "a") == parse("B(a) -> U")
    r = rule(["B(a) -> U"], "(ex x. B(x)) -> U") is None
    n = rename(parse("(ex x. B(x)) -> U"), "x", "y") == parse("(ex y. B(y)) -> U")
    return s and r and n, f"a put for c {s}, schema {r}, x renamed y {n}"


if __name__ == "__main__":
    for l in OUT:
        print("\t".join(l))
