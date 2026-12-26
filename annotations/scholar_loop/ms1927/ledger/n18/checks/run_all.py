"""Ledger of pages 91-94.  L: a claim of the pages; S: a repair tried by the program (not a claim of the page).  Run from the reader's folder: python -I -B checks/run_all.py"""
import os, sys, random, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import logic
from logic import *
C = []


def claim(n, what):
    def d(f):
        C.append((n, what, f)); return f
    return d


conj = lambda xs: "(" * (len(xs) - 1) + xs[0] + "".join(f" & {x})" for x in xs[1:])     # ((x1 & x2) & x3)
disj = lambda xs: "(" * (len(xs) - 1) + xs[0] + "".join(f" | {x})" for x in xs[1:])
nm = lambda p, k: [f"{p}{i}" for i in range(1, k + 1)]


def pinst(f, m):
    """substitute a formula with one gap for a one-place predicate: m = {"A": "S(_v)"} (_v written VV)"""
    f = logic._f(f)

    def ren(g, v):
        if g[0] == "pred":
            return ("pred", g[1], tuple(v if a == "VV" else a for a in g[2]))
        return (g[0],) + tuple(ren(x, v) for x in g[1:])
    if f[0] == "pred":
        return ren(parse(m[f[1]]), f[2][0]) if f[1] in m else f
    if f[0] in ("var", "eq"):
        return f
    if f[0] in ("all", "ex"):
        return (f[0], f[1], pinst(f[2], m))
    return (f[0],) + tuple(pinst(x, m) for x in f[1:])


# ---------------------------------------------------------------- page 91
def curried(k):
    b = nm("B", k)
    s = f"(A -> {conj(b)})"
    for x in reversed(b):
        s = f"((A -> {x}) -> {s})"
    return s


@claim("L01", "struck curried formula, n=1..6: tautology")
def _():
    return all(taut(curried(k)) for k in range(1, 7))


@claim("L02", "closing brackets of the struck formula, count for n=4..8, and the case n=3 written out")
def _():
    s = "(A->B1)->((A->B2)->((A->B3)->(A->B1&B2&B3)))"
    # on the page: opened and still open at the end of r02: before (A->B2), before (...), before (A->Bn): the dots stand for n-3 more
    # r03 closes one for (A->B1&...), then three, then dots, then one
    for n in range(4, 9):
        opened = 1 + (n - 3) + 1                      # '((A->B2)' , the dotted ones, '((A->Bn)'
        closed = 3 + (n - 5) + 1 if n >= 5 else 3     # ')))' after the conjunction bracket, dots, ')'
        if opened != closed:
            return False
    return taut(s)


@claim("L03", "all-rule: premise valid -> conclusion valid; (all a.(A->Ba)) -> (A -> all a.Ba) no countermodel up to 4")
def _():
    return valid_upto("(all a. (A -> B(a))) -> (A -> all a. B(a))", 4) is None


@claim("L04", "there-is-rule: no countermodel up to 4")
def _():
    return valid_upto("(all a. (B(a) -> A)) -> ((ex a. B(a)) -> A)", 4) is None


@claim("L05", "(a)Aa -> Ab no countermodel up to 4")
def _():
    return valid_upto("(all a. A(a)) -> A(b)", 4) is None


@claim("L06", "Ab -> (Ea)Aa no countermodel up to 4")
def _():
    return valid_upto("A(b) -> ex a. A(a)", 4) is None


@claim("L07", "the two German forms are the axioms with A:=K, b:=functional")
def _():
    a = pinst("(all a. A(a)) -> A(fb)", {"A": "K(VV)"}) == parse("(all a. K(a)) -> K(fb)")
    return a and pinst("A(fb) -> ex a. A(a)", {"A": "K(VV)"}) == parse("K(fb) -> ex a. K(a)")


def expand(f, L):
    """replace every quantifier by the conjunction / disjunction over the terms L"""
    f = logic._f(f)

    def go(f, env):
        k = f[0]
        if k == "pred":
            return ("var", f[1] + "_" + "_".join(env.get(a, a) for a in f[2]))
        if k in ("all", "ex"):
            xs = [go(f[2], {**env, f[1]: t}) for t in L]
            g = xs[0]
            for x in xs[1:]:
                g = ("and" if k == "all" else "or", g, x)
            return g
        if k == "var":
            return f
        return (k,) + tuple(go(x, env) for x in f[1:])
    return go(f, {})


KS = ["K(a)", "ex c. K(a,c)", "all c. K(a,c)", "(all c. K(a,c)) -> ex d. K(d,a)", "ex c. (K(a,c) & all d. M(d))"]


def axioms_expand(L, terms):
    for K in KS:
        for t in terms:
            inst = lambda x: ("all", "zz", None) and logic.parse(K) if x is None else ren_free(parse(K), "a", x)
            k = parse(K); kt = ren_free(k, "a", t)
            for f in (("imp", ("all", "a", k), kt), ("imp", kt, ("ex", "a", k))):
                if not taut(show(expand(f, L))):
                    return (K, t)
    return None


def ren_free(f, x, t):
    if f[0] == "pred":
        return ("pred", f[1], tuple(t if a == x else a for a in f[2]))
    if f[0] in ("all", "ex"):
        return f if f[1] == x else (f[0], f[1], ren_free(f[2], x, t))
    if f[0] == "var":
        return f
    return (f[0],) + tuple(ren_free(g, x, t) for g in f[1:])


@claim("L08", "expanded axiom formulas, k=1..3, every b_nu, K also with inner quantifiers: tautologies")
def _():
    return all(axioms_expand(nm("b", k), nm("b", k)) is None for k in (1, 2, 3))


@claim("L09", "every expanded formula is an instance of a pure propositional formula: B1&..&Bk -> B_nu, B_nu -> B1 v..v Bk, k=1..5")
def _():
    for k in range(1, 6):
        K, B = [f"K{i}" for i in range(1, k + 1)], nm("B", k)
        for i in range(k):
            for f in (lambda x: f"{conj(x)} -> {x[i]}", lambda x: f"{x[i]} -> {disj(x)}"):
                if not (taut(f(B)) and instance_of(f(K), f(B))):
                    return False
    return True


@claim("L10", "the replacement goes through -> (so detachment and the form of induction are kept) and leaves a formula without quantifiers alone")
def _():
    F, G, L = "all c. K(a,c)", "ex c. M(c,a)", ["b1", "b2", "b3"]
    keep = expand(f"({F}) -> ({G})", L) == ("imp", expand(F, L), expand(G, L)) and mp(show(expand(F, L)), show(expand(f"({F}) -> ({G})", L)), show(expand(G, L)))
    K = lambda t: ren_free(parse(F), "a", t)
    shift = expand(ren_free(parse(F), "a", "t"), L) == eval(repr(expand(F, L)).replace("K_a_", "K_t_"))
    num = parse("P(z1) -> ~Q(z2)")
    return keep and shift and taut(show(("iff", expand(num, L), expand(num, []))))


# a small complete proof, x' = successor.  The formulas as Python functions of the lists over which quantifiers run
def toy(Lx, La):
    """F1 (x)(x=0) -> a'=0 (axiom, a free)  F2 (x)(x=0) -> (a)(a'=0) (rule)  F3 (a)(a'=0) -> 0'=0 (axiom)
    F4 (x)(x=0) -> 0'=0   F5 not 0'=0   F6 not (x)(x=0)   F7 0=0 -> (not (x)(x=0) -> 0=0)   end 0=0.
    Returns the truth of F1 for every a in La, and of F2..F7 after the expansion."""
    X = all(x == 0 for x in Lx); A = all(a + 1 == 0 for a in La)
    imp = lambda p, q: (not p) or q
    return [imp(X, a + 1 == 0) for a in La], [imp(X, A), imp(A, 0 + 1 == 0), imp(X, False), True, not X, True, True]


@claim("L11", "next round: starting formulas above the obstacle stay right after expansion over the end-piece list {0} (toy proof of 0=0)")
def _():
    # valid as a proof with real quantifiers: F1, F3 are axiom instances; F2 by the rule; see the lines on the axioms and rules
    F1, rest = toy([0], [0])
    return all(F1) and all(rest)


@claim("S06", "same proof: with one list {0..n} the first formula is a propositional identity for every a in the list, for some n<=12")
def _():
    f = lambda n, a: f"{conj([f'K{i}' for i in range(n + 1)])} -> K{a + 1}"
    return any(all(taut(f(n, a)) for a in range(n + 1)) for n in range(13))


@claim("S01", "same proof, one list {0..n} for all quantifiers, n<=30: some n makes all starting formulas right")
def _():
    return any(all(toy(range(n + 1), range(n + 1))[0]) for n in range(31))


# ---------------------------------------------------------------- page 92
COLL = "(A -> B) -> ((A -> C) -> (A -> B & C))"


@claim("L12", "(A->B)->((A->C)->(A->B&C)) tautology")
def _():
    return taut(COLL)


def collect(k):
    """derive F -> ((B1&B2)&..)&Bk from F->B1, .., F->Bk by instances of COLL and detachment only"""
    have = "F -> B1"
    for i in range(2, k + 1):
        left = show(parse(have)[2]); new = f"F -> ({left}) & B{i}"
        inst = subst(COLL, {"A": "F", "B": left, "C": f"B{i}"})
        step = show(inst[2])
        if not (instance_of(show(inst), COLL) and mp(have, show(inst), step) and mp(f"F -> B{i}", step, new)):
            return None
        have = new
    return have


@claim("L13", "k formulas collected by k-1 uses of the elementary formula and detachment, k=1..7; result bracketed to the left")
def _():
    return all(parse(collect(k)) == parse(f"F -> {conj(nm('B', k))}") for k in range(1, 8))


@claim("L14", "(A&B)&C equivalent to A&(B&C), and the bracketing of the collected formula for k=3 is the one laid down")
def _():
    return equiv("(A & B) & C", "A & (B & C)") and parse(collect(3)) == parse("F -> (B1 & B2) & B3")


def goes_back(k, n):
    return follows([f"F -> B{i}" for i in range(1, n + 1)], f"F -> {conj(nm('B', k))}")


@claim("L15", "premises F->B1..F->Bn give F->B1&..&Bk for every k,n<=5 (n as read, not tied to k)")
def _():
    return all(goes_back(k, n) for k in range(1, 6) for n in range(1, 6))


@claim("S03", "repair n:=k: premises F->B1..F->Bk give F->B1&..&Bk, k<=5; n<k never does")
def _():
    return all(goes_back(k, k) for k in range(1, 6)) and not any(goes_back(k, n) for k in range(1, 6) for n in range(1, k))


@claim("L16", "dual: B1->F, .., Bk->F give B1v..vBk->F, by (B->A)->((C->A)->(BvC->A)) and detachment, k=1..6")
def _():
    D = "(B -> A) -> ((C -> A) -> (B | C -> A))"
    if not taut(D):
        return False
    have = "B1 -> F"
    for i in range(2, 7):
        left = show(parse(have)[1]); new = f"({left}) | B{i} -> F"
        inst = subst(D, {"A": "F", "B": left, "C": f"B{i}"}); step = show(inst[2])
        if not (mp(have, show(inst), step) and mp(f"B{i} -> F", step, new)):
            return False
        have = new
    return True


def rtree(r, d):
    if d == 0 or r.random() < .15:
        return ("ax",)
    k = r.choice(["mp", "mp", "q", "ind"])
    return (k, rtree(r, d - 1)) if k == "q" else (k, rtree(r, d - 1), rtree(r, d - 1))


def depth(t):
    return 1 + max([depth(x) for x in t[1:]] or [0])


def above(t, kinds):
    """the parts of the proof above the lowest obstacles"""
    if t[0] in kinds:
        return list(t[1:])
    return [y for x in t[1:] for y in above(x, kinds)]


def rounds(kinds, seed):
    r = random.Random(seed); drops = []
    for _ in range(400):
        front = [rtree(r, r.randint(1, 8))]
        while front:
            old = max(map(depth, front))
            new = [y for t in front for y in above(t, kinds) ]   # copies have equal length: one stands for all
            drops.append(old - max(map(depth, new), default=0)); front = new
    return min(drops)


@claim("L17", "thread length: random proof trees, obstacles = quantifier rules: smallest drop per round")
def _():
    return rounds({"q"}, 1) >= 1


@claim("L18", "same with quantifier rules and induction as obstacles: smallest drop per round is exactly 1")
def _():
    return rounds({"q", "ind"}, 2) == 1


@claim("L19", "reading b1..bk (functionals): with k functionals and k numerals the expanded axioms pass; one functional more than numerals fails")
def _():
    ok = all(axioms_expand(nm("z", k), nm("z", k)) is None for k in (1, 2, 3))
    return ok and all(axioms_expand(nm("z", k), [f"z{k + 1}"]) is not None for k in (1, 2, 3))


# ---------------------------------------------------------------- page 93
SOL = "((ex a. A(a)) & all b. all c. (A(b) & A(c) -> b = c))"


@claim("L20", "Sol A gives A(eps): the thing singled out has A, all structures up to 6 things")
def _():
    for n in range(1, 7):
        for bits in itertools.product((0, 1), repeat=n):
            A = {(i,) for i in range(n) if bits[i]}
            if holds(SOL, range(n), {"A": A}, {}) and (len(A) != 1 or not holds("A(e)", range(n), {"A": A}, {"e": min(A)[0]})):
                return False
    return True


def nest():
    """2 things: Sol_b B(a,b) for every a, Sol_a A(a, eps_b B(a,b)); is Sol_a A(a,c) then true for every c?"""
    n = 2; D = range(n); sat = gen = 0
    for f in itertools.product(D, repeat=n):
        for bits in itertools.product((0, 1), repeat=n * n):
            A = {(i, j) for i in D for j in D if bits[i * n + j]}
            if sum((a, f[a]) in A for a in D) == 1:
                sat += 1; gen += all(sum((a, c) in A for a in D) == 1 for c in D)
    return sat, gen


@claim("L21", "nested term: the two named conditions suffice while Sol_a A(a,c) fails for some c (models with 2 things)")
def _():
    sat, gen = nest(); return 0 < gen < sat


divs = lambda n, lo=1: {d for d in range(lo, n + 1) if n % d == 0}
N = 120


def least(s):
    return min(s) if s else None


def Bdiv(a):  # eps_b B(a,b): least divisor other than 1
    return least(divs(a) - {1})


@claim("L22", "Sol_b B(a,b): every a from 1 to 120 has exactly one least divisor other than 1")
def _():
    return all(Bdiv(a) is not None for a in range(1, N + 1))


@claim("S04", "same for a from 2 to 120")
def _():
    return all(Bdiv(a) is not None for a in range(2, N + 1))


def common(a, c):
    return least((divs(a) & divs(c)) - {1})


@claim("L23", "the second eps cannot be introduced: some a,c in 2..120 have no common divisor other than 1")
def _():
    return any(common(a, c) is None for a in range(2, N) for c in range(2, N))


@claim("L24", "the nested eps can: a and its least divisor have a least common divisor other than 1, a=2..120")
def _():
    return all(common(a, Bdiv(a)) == Bdiv(a) for a in range(2, N + 1))


@claim("L25", "bound index a taken to the letter as the number divided: exactly one a in 2..120 is the least common divisor of itself and its least divisor")
def _():
    return sum(common(a, Bdiv(a)) == a for a in range(2, N + 1)) == 1


# ---------------------------------------------------------------- page 94
def ev(f, n):
    return valid_upto(f, n) is None


EAB = "(ex a. (A(a) & B(a)))"


@claim("L26", "Sol A and a valid B(a) give (Ea)(Aa & Ba); no countermodel up to 4")
def _():
    return ev(f"{SOL} & (all a. B(a)) -> {EAB}", 4)


@claim("L27", "B = A: (Ea)Aa -> (Ea)(Aa & Aa), no countermodel up to 6")
def _():
    return ev("(ex a. A(a)) -> ex a. (A(a) & A(a))", 6)


@claim("L28", "an axiom instance with eps stays one with a variable for eps: the axioms with b:=eps and b:=a")
def _():
    g = lambda t: [pinst(f"(all x. A(x)) -> A({t})", {"A": "K(VV,p)"}), pinst(f"A({t}) -> ex x. A(x)", {"A": "K(VV,p)"}),
                   parse(f"{t} = {t}")]
    return all(ren_eps(x) == y for x, y in zip(g("eps"), g("a"))) and all(ev(show(y), 2) for y in g("a"))


def ren_eps(f):
    if isinstance(f, tuple):
        return tuple(ren_eps(x) for x in f)
    return "a" if f == "eps" else f


T1 = "B(a) -> (A(a) -> A(a) & B(a))"


@claim("L29", "Ba -> (Aa -> Aa & Ba) is a tautology and an instance of Q -> (P -> P & Q)")
def _():
    return taut("Q -> (P -> P & Q)") and instance_of(T1, "Q -> (P -> P & Q)") is not None


@claim("L30", "detachment: Ba, r09 / Aa -> Aa & Ba")
def _():
    return mp("B(a)", T1, "A(a) -> A(a) & B(a)")


@claim("L31", "(Ea)Aa -> (Ea)(Aa&Ba): from r11 for all a, no countermodel up to 4; and by the steps of page 78")
def _():
    # page 78: Bb -> (Ea)Ba (axiom), hence Ab -> (Ea)Ba (chain), hence by the rule
    chain = taut("(P -> Q) -> ((Q -> R) -> (P -> R))")
    return chain and ev("(all a. (A(a) -> A(a) & B(a))) -> ((ex a. A(a)) -> ex a. (A(a) & B(a)))", 4)


@claim("L32", "Sol A -> (Ea)(Aa&Ba): from (Ea)Aa -> ... because Sol A is (Ea)Aa & uniqueness")
def _():
    return follows(["X -> Y"], "X & U -> Y") and ev(f"(all a. B(a)) -> ({SOL} -> {EAB})", 4)


@claim("L33", "S eps, S eps -> T eps / T eps is a detachment")
def _():
    return mp("S(e)", "S(e) -> T(e)", "T(e)")


P1, P2 = "(ex a. (A(a) & S(a)))", "(ex a. (A(a) & (S(a) -> T(a))))"


@claim("L34", "r16, r17 have the form (Ea)(Aa & Ba) for B:=S and B:=S->T, and with Sol A they say S(eps), S(eps)->T(eps) (up to 3 things)")
def _():
    form = pinst(EAB, {"B": "S(VV)"}) == parse(P1) and pinst(EAB, {"B": "S(VV) -> T(VV)"}) == parse(P2)
    w = f"{SOL} -> all e. (A(e) -> (({P1} <-> S(e)) & ({P2} <-> (S(e) -> T(e)))))"
    return form and ev(w, 3)


@claim("L35", "r19 from Sol A: no countermodel up to 4")
def _():
    return ev(f"{SOL} -> (A(b) & A(c) -> (F(b) -> F(c)))", 4)


@claim("L36", "r19 needs uniqueness: it fails without any premise on A, and with r16, r17 alone")
def _():
    f = "(A(b) & A(c) -> (F(b) -> F(c)))"
    return not ev(f, 2) and not ev(f"(ex a. A(a)) -> {f}", 2) and not ev(f"{P1} & {P2} -> {f}", 2)


R19 = "A(b) & A(c) -> (F(b) -> F(c))"
R21 = "A(b) & F(b) -> (A(c) -> F(c))"
R22 = "(ex b. (A(b) & F(b))) -> (A(c) -> F(c))"
R23 = "(ex b. (A(b) & F(b))) -> (A(c) & G(c) -> F(c) & G(c))"
R24 = "(ex b. (A(b) & F(b))) -> (A(c) & G(c) -> (A(c) & F(c)) & G(c))"


@claim("L37", "r21 is a propositional rearrangement of r19 (equivalent)")
def _():
    s = lambda f: f.replace("(b)", "1").replace("(c)", "2")
    return equiv(s(R19), s(R21))


@claim("L38", "r22 from r21 by the there-is-rule: b is not free on the right; no countermodel up to 3")
def _():
    r = parse(R21)[2]
    return "b" not in logic._signature(r)[1] and parse(R22) == ("imp", ("ex", "b", parse(R21)[1]), r) and ev(f"(all b. ({R21})) -> ({R22})", 3)


@claim("L39", "r23 from r22, propositional (left side one letter)")
def _():
    return follows(["E -> (P -> F)"], "E -> (P & G -> F & G)")


@claim("L40", "r24 from r23, propositional")
def _():
    return follows(["E -> (P & G -> F & G)"], "E -> (P & G -> (P & F) & G)")


@claim("L41", "chain reading: each arrow of r23, r24 leads from the line before, not from (Eb)(..)")
def _():
    a, b, c = "(P -> F)", "(P & G -> F & G)", "(P & G -> (P & F) & G)"
    return taut(f"{a} -> {b}") and taut(f"{b} -> {c}")


@claim("L42", "r26: put S for A, S->T for B in r24; antecedent is r16 with b for a; detachment gives the first line of page 95")
def _():
    f = pinst(R24, {"F": "S(VV)", "G": "S(VV) -> T(VV)"})
    ante = parse("ex b. (A(b) & S(b))")
    ren = ev(f"{P1} <-> ({show(ante)})", 3)
    return ren and mp(show(ante), show(f), "A(c) & (S(c) -> T(c)) -> (A(c) & S(c)) & (S(c) -> T(c))")


@claim("L43", "whole of inference 1: Sol A, r16, r17 give (Ea)(Aa & Ta); no countermodel up to 4")
def _():
    f = "(ex a. (A(a) & T(a)))"
    # 4 things: predicates A,S,T: 2^12 structures
    return ev(f"{SOL} & {P1} & {P2} -> {f}", 4)


@claim("L44", "the same without uniqueness fails (so Sol A is needed)")
def _():
    return not ev(f"(ex a. A(a)) & {P1} & {P2} -> ex a. (A(a) & T(a))", 2)


@claim("L45", "a formula with no eps is recovered: (Ea)(Aa & T) -> T, up to 5 things")
def _():
    return ev("(ex a. (A(a) & T)) -> T", 5)


@claim("L46", "both readings of the letter after B: B at c := Sc->Tc, and B (constant in b) := Sc->Tc give the same instance of r24")
def _():
    f = pinst(R24, {"F": "S(VV)", "G": "S(VV) -> T(VV)"})
    return f == pinst(R24, {"F": "S(VV)", "G": "S(c) -> T(c)"})


@claim("L47", "struck Ab -> Ab & Bb is r11 with b for a")
def _():
    return ren_free(parse("A(a) -> A(a) & B(a)"), "a", "b") == parse("A(b) -> A(b) & B(b)")


@claim("S05", "with 'different from 0' for 'different from 1': Sol_b holds for all a, and the second eps is still not allowed")
def _():
    every = all(least(divs(a)) is not None for a in range(1, N + 1))
    return every and any(not (divs(a) & divs(c)) for a in range(1, N) for c in range(1, N))


@claim("S02", "one list for each quantifier in the toy proof: (x) over {0'}, (a) over {0}: all starting formulas right")
def _():
    F1, rest = toy([1], [0]); return all(F1) and all(rest)


if __name__ == "__main__":
    for n, w, f in C:
        try:
            r = "PASS" if f() else "FAIL"
        except Exception as e:
            r = "ERROR " + repr(e)[:80]
        print(f"{n}\t{r}\t{w}")
