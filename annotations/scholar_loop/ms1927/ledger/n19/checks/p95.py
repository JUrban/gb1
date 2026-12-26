from base import *
P = "95"
A1 = "(ex a. (D(a) & S(a)))"; A2 = "(ex a. (D(a) & (S(a) -> T(a))))"


@claim(P, "r01.1", "step", "The lemma of the page before, with S and S->T put in, gives r01 once the first premiss is at hand.",
       f"{SOL} & {A1} -> (D(c) & (S(c) -> T(c)) -> D(c) & S(c) & (S(c) -> T(c)))")
def a():
    return fo(f"{SOL} & {A1} -> (D(c) & (S(c) -> T(c)) -> D(c) & S(c) & (S(c) -> T(c)))", 3)


@claim(P, "r01.1", "step", "The same formula without the uniqueness half of Sol: the step should need it.",
       f"(ex a. D(a)) & {A1} -> (r01) has a countermodel", note="PASS means that a countermodel exists; uniqueness is really used, so the method is tied to the restricted epsilon")
def a():
    c = valid_upto(f"(ex a. D(a)) & {A1} -> (D(c) & (S(c) -> T(c)) -> D(c) & S(c) & (S(c) -> T(c)))", 2)
    return ("PASS", f"countermodel with {c[0]} elements") if c else ("FAIL", "none found")


@claim(P, "r02.1", "step", "From r01 the shorter consequent.", "D & S & (S -> T) -> D & T")
def a(): return tt("D & S & (S -> T) -> D & T")


@claim(P, "r03.1", "step", "Rule for the existential sign applied to r01-r02.",
       f"{SOL} & {A1} -> (r03: (ex c. (D(c) & (S(c) -> T(c)))) -> (ex c. (D(c) & T(c))))")
def a(): return fo(f"{SOL} & {A1} -> ((ex c. (D(c) & (S(c) -> T(c)))) -> (ex c. (D(c) & T(c))))", 3)


@claim(P, "r04.5", "step", "With the second premiss one arrives at the formula of r04.", f"{SOL} & {A1} & {A2} -> (ex a. T(a))",
       note="the short form does follow")
def a(): return fo(f"{SOL} & {A1} & {A2} -> (ex a. T(a))", 3)


@claim(P, "r04.5", "other", "The formula of r04 is what the scheme puts in place of T(eps): it must be equivalent, under Sol, to T of the thing described.",
       f"{SOL} -> ((ex a. T(a)) <-> (all a. (D(a) -> T(a))))", repair=r"r04.5: $(Ea)\mathfrak{T}a$ -> $(Ea)(\mathfrak{A}a \& \mathfrak{T}a)$",
       ink="not shown 95", status="fails on the paper",
       note="abbreviation or slip of the writer: first conjunct dropped; the full form stands in r03; the program finds that the full form passes; nothing between the quantifier and T in the ink; same in r05.5")
def a(): return fo(f"{SOL} -> ((ex a. T(a)) <-> (all a. (D(a) -> T(a))))", 3)


@claim(P, "r04.5", "other", "The full form (Ea)(Da & Ta) is the right replacement.", f"{SOL} -> ((ex a. (D(a) & T(a))) <-> (all a. (D(a) -> T(a))))",
       note="this is the repaired form of the line before, not what r04 has")
def a(): return fo(f"{SOL} -> ((ex a. (D(a) & T(a))) <-> (all a. (D(a) -> T(a))))", 3)


@claim(P, "r05.5", "step", "If eps occurs only in T, not in S, the same result.", f"{SOL} & S & (ex a. (D(a) & (S -> T(a)))) -> (ex a. (D(a) & T(a))) & (ex a. T(a))",
       note="both the short and the full form follow")
def a(): return fo(f"{SOL} & S & (ex a. (D(a) & (S -> T(a)))) -> (ex a. (D(a) & T(a))) & (ex a. T(a))", 3)


@claim(P, "r06.14", "step", "If eps occurs only in S, not in T, one arrives at T itself.", f"{SOL} & {A1} & (ex a. (D(a) & (S(a) -> T))) -> T")
def a(): return fo(f"{SOL} & {A1} & (ex a. (D(a) & (S(a) -> T))) -> T", 3)


def induct(start):
    """D singles out one of 3 things; K any relation between things and the numbers 0..4.  start: the second argument of the first premiss."""
    for e in range(3):
        for bits in itertools.product((0, 1), repeat=5):       # K(e, 0..4); other things do not matter for (Ea)(Da & K)
            step = all(imp(bits[i], bits[i + 1]) for i in range(4))
            first = bits[0] if start == "0" else all(bits[1:]) if start == "a'" else None
            if first and step and not all(bits):
                return "FAIL", f"K(eps,.)={bits}"
    return "PASS", "numbers 0..4, all K"


@claim(P, "r08.1", "reading", "First premiss of the induction schema: with K(eps,0) and the step of r09 the conclusion follows; with a' in place of 0 it does not.",
       "K(e,0), K(e,a)->K(e,a') for all a give K(e,a) for all a", repair=r"r08.1: ¤ -> $\mathfrak{K}(\varepsilon, 0)$", ink="shown 78",
       status="holds with a change the ink shows", earlier="required",
       note="first: unread place read as 0. The replacement in r10 has a clean 0 (L11). Reading a' (the older letter under the blot seems to be an a with prime) makes the schema fail (L12)")
def a(): return induct("0")


@claim(P, "r10.3", "step", "r10 is the replacement of the first premiss.", f"{SOL} -> ((ex a. (D(a) & K0(a))) <-> (all a. (D(a) -> K0(a))))",
       note="K0(a) is K(a,0); the clean 0 of r10 fixes the blotted sign of r08")
def a(): return fo(f"{SOL} -> ((ex a. (D(a) & K0(a))) <-> (all a. (D(a) -> K0(a))))", 3)


@claim(P, "r08.1", "reading", "Control: a' instead of 0 as second argument of the first premiss.", "K(e,a') for all a, K(e,a)->K(e,a') give K(e,0)",
       repair=r"r08.1: $\mathfrak{K}(\varepsilon, a')$ -> $\mathfrak{K}(\varepsilon, 0)$", ink="shown 78", status="holds with a change the ink shows", earlier="required",
       note="first: this is the rejected alternative, listed so that the choice of 0 rests on a computation")
def a(): return induct("a'")


@claim(P, "r11.1", "step", "r11 is the replacement of the second premiss.", "Sol -> ((ex b. (D(b) & (K0(b) -> K1(b)))) <-> (all b. (D(b) -> (K0(b) -> K1(b)))))", note="K0(b)=K(b,a), K1(b)=K(b,a')")
def a(): return fo(f"{SOL} -> ((ex b. (D(b) & (K0(b) -> K1(b)))) <-> (all b. (D(b) -> (K0(b) -> K1(b)))))", 3)


@claim(P, "r13.1", "equivalence", "r13 is r11 with the bound variable renamed, and Bc abbreviates the bracket.", "(ex b. (D(b) & (K0(b) -> K1(b)))) <-> (ex c. (D(c) & (K0(c) -> K1(c))))")
def a(): return fo("(ex b. (D(b) & (K0(b) -> K1(b)))) <-> (ex c. (D(c) & (K0(c) -> K1(c))))", 3)


HYP = "(ex b. (D(b) & K0(b)))"; B = "(K0(c) -> K1(c))"


@claim(P, "r14.1", "other", "The antecedent of the chain is a well-formed formula.", "brackets of '(Eb)(Ab & K(b,a)' balance",
       repair=r"r14.1: $(Eb)(\mathfrak{A}b \& \mathfrak{K}(b, a) \to$ -> $(Eb)(\mathfrak{A}b \& \mathfrak{K}(b, a)) \to$", ink="not shown 90", status="fails on the paper",
       note="slip of the pen: one closing bracket before the arrow where two are needed; r18 has the same formula complete; also the unbalanced typed formula")
def a():
    s = "(Eb)(Ab & K(b,a)"
    return ("PASS", "balanced") if s.count("(") == s.count(")") else ("FAIL", "one closing bracket missing")


@claim(P, "r14-r15", "step", "First line of the chain, by the lemma with K(.,a) and B.", f"{SOL} -> ({HYP} -> (D(c) & {B} -> D(c) & K0(c) & {B}))", note="closing bracket of r14 supplied")
def a(): return fo(f"{SOL} -> ({HYP} -> (D(c) & {B} -> D(c) & K0(c) & {B}))", 3)


@claim(P, "r16.1", "step", "Second line of the chain, by propositional logic from the first.", "(D & B -> D & K0 & B) -> (D & B -> D & K1), B = (K0 -> K1)")
def a(): return tt("(D & (K -> L) -> D & K & (K -> L)) -> (D & (K -> L) -> D & L)")


@claim(P, "r17.1", "step", "Third line: the existential sign on both sides.", f"{SOL} -> ({HYP} -> ((ex c. (D(c) & {B})) -> (ex c. (D(c) & K1(c)))))")
def a(): return fo(f"{SOL} -> ({HYP} -> ((ex c. (D(c) & {B})) -> (ex c. (D(c) & K1(c)))))", 3)


@claim(P, "r18.4", "step", "With r13 one gets the replaced induction step.", f"{SOL} & (ex c. (D(c) & {B})) -> ({HYP} -> (ex b. (D(b) & K1(b))))")
def a(): return fo(f"{SOL} & (ex c. (D(c) & {B})) -> ({HYP} -> (ex b. (D(b) & K1(b))))", 3)


@claim(P, "r19.8", "step", "By the induction schema, from r10 and r18, the formula of r19 for every a.", "F(0), F(a)->F(a') for a<4 give F(a) for a<=4, F(a) = (Eb)(Db & K(b,a)), all K on 3 things x 5 numbers with D one thing",
       note="checked on the numbers 0..4; the step itself is the schema")
def a():
    for d in range(2):
        for bits in itertools.product((0, 1), repeat=10):
            F = [any(b == d and bits[5 * b + n] for b in range(2)) for n in range(5)]
            if F[0] and all(imp(F[i], F[i + 1]) for i in range(4)) and not all(F):
                return "FAIL", "-"
    return "PASS", "numbers 0..4, two things"


@claim(P, "r20-r21", "step", "The rule for the all-sign, without and with eps.", "(all a. (B -> C(a))) -> (B -> (all a. C(a)))")
def a(): return fo("(all a. (B -> C(a))) -> (B -> (all a. C(a)))", 4)


PR = "(all a. ex b. (D(b) & (B(b) -> C(b,a))))"


@claim(P, "r23.3", "step", "From the replaced premiss of r22, by the lemma.", "Sol & (ex b. (D(b) & (B(b) -> Ca(b)))) -> (D(c) -> (B(c) -> Ca(c)))", note="Ca(b) is C(b,a), a fixed")
def a(): return fo(f"{SOL} & (ex b. (D(b) & (B(b) -> Ca(b)))) -> (D(c) -> (B(c) -> Ca(c)))", 3)


@claim(P, "r24.1", "step", "Generalisation over a, allowed because a is neither in Dc nor in Bc.", "(all a. (D(c) -> (B(c) -> C(c,a)))) -> (D(c) -> (B(c) -> (all a. C(c,a))))")
def a(): return fo("(all a. (D(c) -> (B(c) -> C(c,a)))) -> (D(c) -> (B(c) -> (all a. C(c,a))))", 2)


@claim(P, "r22.12-13", "step", "The condition that B does not contain the variable a is needed.", "(all a. (B(a) -> C(a))) -> (B(a) -> (all a. C(a))) has a countermodel", note="PASS means that a countermodel exists")
def a():
    c = valid_upto("(all x. (B(x) -> C(x))) -> (B(a) -> (all x. C(x)))", 2)
    return ("PASS", f"countermodel with {c[0]} elements") if c else ("FAIL", "none")


@claim(P, "r22.3-7", "step", "The condition that the German A contains no free variable is needed.",
       "(all x. (Sol of D(.,x) & (ex b. (D(b,x) & (B(b) -> C(b,x)))))) -> (ex c. (D(c,a) & (B(c) -> (all x. C(c,x))))) has a countermodel",
       note="PASS means that a countermodel exists; this is the reason for the separate treatment on page 96 (r25-r29)")
def a():
    c = valid_upto(f"{SOLP} & (all x. ex b. (D(b,x) & (B(b) -> C(b,x)))) -> (ex c. (D(c,a) & (B(c) -> (all x. C(c,x)))))", 2)
    return ("PASS", f"countermodel with {c[0]} elements") if c else ("FAIL", "none")


@claim(P, "r25.1", "step", "The antecedent is repeated as a conjunct.", "(D -> F) -> (D -> D & F)")
def a(): return tt("(D -> F) -> (D -> D & F)")


@claim(P, "r25.3-4", "step", "With (Ec)Dc from Sol the replaced conclusion of the rule.", f"{SOL} & {PR} -> (ex c. (D(c) & (B(c) -> (all a. C(c,a)))))")
def a(): return fo(f"{SOL} & {PR} -> (ex c. (D(c) & (B(c) -> (all a. C(c,a)))))", 3)
