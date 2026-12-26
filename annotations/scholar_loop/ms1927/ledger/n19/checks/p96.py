from base import *
P = "96"


@claim(P, "r03.1", "axiom", "Instance of the axiom of equality with eps(u) and eps(v).", "u = v -> (P(f(u)) -> P(f(v))) for every function f and set P on 3 things")
def a():
    for f in itertools.product(range(3), repeat=3):
        for p in itertools.product((0, 1), repeat=3):
            for u in range(3):
                for v in range(3):
                    if not imp(u == v, imp(p[f[u]], p[f[v]])): return "FAIL", "-"
    return "PASS", "all f, P on 3 things"


@claim(P, "r04.4", "provable", "The replacement of r03 is provable from Sol.", f"{SOLP} -> (ex a. ex b. (D(a,u) & D(b,v) & (u = v -> (P(a) -> P(b)))))",
       note="the page gives the lemmas r05-r10 and leaves the last step (existence of a and of b) to the hearer")
def a(): return fo(f"{SOLP} -> (ex a. ex b. (D(a,u) & D(b,v) & (u = v -> (P(a) -> P(b)))))", 3)


@claim(P, "r05.1", "step", "Equality applied to the German A.", "D(b,v) & u = v -> D(b,u)")
def a(): return fo("D(b,v) & u = v -> D(b,u)", 3)


@claim(P, "r06-r07", "step", "Hence both with u.", "D(a,u) & D(b,v) & u = v -> D(a,u) & D(b,u)")
def a(): return fo("D(a,u) & D(b,v) & u = v -> D(a,u) & D(b,u)", 3)


@claim(P, "r09.1", "step", "Uniqueness half of Sol.", f"{SOLP} -> (D(a,u) & D(b,u) -> a = b)")
def a(): return fo(f"{SOLP} -> (D(a,u) & D(b,u) -> a = b)", 3)


@claim(P, "r10.1", "step", "Equality again.", "a = b -> (P(a) -> P(b))")
def a(): return fo("a = b -> (P(a) -> P(b))", 4)


@claim(P, "r12-r13", "step", "Putting a term k for u in the replaced formula gives the replacement of the formula with k.", "string substitution u := k in r12.5 equals r13.1",
       note="after bringing the two ways of writing the argument (with and without brackets) to one form")
def a():
    s = "(Ea)(D(a,u)&Ba)"; t = "(Ea)(Da,k&Ba)".replace("Da,k", "D(a,k)")
    return ("PASS", "same string") if s.replace("u", "k") == t else ("FAIL", s)


for tok in ("r12.1", "r13.1"):
    @claim(P, tok, "reading", "The term put for u is written k; German or Latin letter was left open.", "the substitution of the line above with either letter",
           repair=f"{tok}: Latin k -> German k", ink="unclear 55", status="not checkable", earlier="allowed",
           note="first: no calculation depends on the script of the letter; the ink was looked at once and does not decide")
    def a(): return "not checkable", "the substitution goes through with either letter"


R17 = "(ex a. ex b. (Du(a) & Dw(b) & (Ku(a) -> Kw(b))))"; SS = f"{SOLU} & {SOLW}"
R20 = "(ex a. (Du(a) & (ex b. (Dw(b) & (Ku(a) -> Kw(b))))))"
R22 = "(Du(c) -> (ex b. (Dw(b) & (Ku(c) -> Kw(b)))))"
R23 = "(Du(c) -> (ex b. (Ku(c) -> Kw(b) & Dw(b))))"
R24 = "(Du(c) & Ku(c) -> (ex b. (Kw(b) & Dw(b))))"
M = "Du(a), Ku(a) are D(a,u), K(a,u); Dw, Kw the same with u'"


@claim(P, "r17.1", "equivalence", "r17 is the replacement of the induction step r15: equivalent, under Sol, to the statement about the two things described.",
       f"{SS} -> ({R17} <-> (all a. all b. (Du(a) & Dw(b) -> (Ku(a) -> Kw(b)))))", note=M)
def a(): return fo(f"{SS} -> ({R17} <-> (all a. all b. (Du(a) & Dw(b) -> (Ku(a) -> Kw(b)))))", 3)


@claim(P, "r18.1", "step", "The transfer formula with a parameter, from uniqueness.", f"{SOLP} -> (D(a,u) & P(a,u) -> (D(c,u) -> P(c,u)))")
def a(): return fo(f"{SOLU} -> (Du(a) & Pu(a) -> (Du(c) -> Pu(c)))", 3)


@claim(P, "r20.4-5", "step", "From (1), taken as r17, the second existential sign is drawn inwards.", f"{R17} <-> {R20}", note="supports the reading that (1) is r17")
def a(): return fo(f"{R17} <-> {R20}", 3)


@claim(P, "r22.3-4", "step", "From r20 by (2), taken as r18.", f"{SOLU} & {R20} -> {R22}", note="supports the reading that (2) is r18")
def a(): return fo(f"{SOLU} & {R20} -> {R22}", 3)


@claim(P, "r23.1", "step", "Propositional change behind the existential sign.", f"{R22} -> {R23}", note="only this direction holds; the page claims no more")
def a(): return fo(f"{R22} -> {R23}", 3)


@claim(P, "r24.1", "step", "The antecedents are joined.", f"{R23} -> {R24}", note="the implication is drawn out of the existential sign; b is not in K(c,u)")
def a(): return fo(f"{R23} -> {R24}", 3)


@claim(P, "r19.4", "provable", "The framed formula aimed at follows from r17 and Sol.", f"{SS} & {R17} -> (Du(a) & Ku(a) -> (ex b. (Dw(b) & Kw(b))))", note="it is r24 with the conjuncts exchanged and a for c")
def a(): return fo(f"{SS} & {R17} -> (Du(a) & Ku(a) -> (ex b. (Dw(b) & Kw(b))))", 3)


@claim(P, "r14-r19", "step", "The induction with eps(u) is replaced by one whose formula has the existential sign (step not written on the page).",
       "G(u) = (Ea)(D(a,u) & K(a,u)): G(0) and r19 for u<3 give G(u) for u<=3; all functions and all K on 2 things x 4 numbers", note="the conclusion is not on the page; it is routine")
def a():
    for f in itertools.product(range(2), repeat=4):
        for k in itertools.product((0, 1), repeat=8):
            K = lambda x, u: k[2 * u + x]
            G = [any(f[u] == x and K(x, u) for x in range(2)) for u in range(4)]
            step = all(imp(f[u] == x and K(x, u), any(f[u + 1] == y and K(y, u + 1) for y in range(2))) for u in range(3) for x in range(2))
            if G[0] and step and not all(G): return "FAIL", "-"
    return "PASS", "numbers 0..3, two things"


# all-sign with parameter: u is fixed, so Du(a) for D(a,u); D(b,v) keeps its v
SA = f"{SOLU} & {SOLP}"
LIT = "((ex a. ex b. Du(a)) & D(b,v) & (B(a) -> C(a,b,v)))"
FIRST = "(ex a. ex b. (Du(a) & D(b,v) & (B(a) -> C(a,b,v))))"
MEAN = "(all a. all b. (Du(a) & D(b,v) -> (B(a) -> C(a,b,v))))"
AIM = "(ex a. (Du(a) & (B(a) -> (all v. ex b. (D(b,v) & C(a,b,v))))))"


@claim(P, "r26.4", "equivalence", "The first formula of r26 is the replacement of the premiss of the rule in r25.", f"{SA} -> ({LIT} <-> {MEAN})",
       repair=r"r26.4: $(Ea)(Eb) \mathfrak{A} (a,u) \& \dots \& (\mathfrak{B} a \to \mathfrak{C} a,b,v)$ -> $(Ea)(Eb)(\mathfrak{A} (a,u) \& \dots \& (\mathfrak{B} a \to \mathfrak{C} a,b,v))$",
       ink="not shown 90", status="fails on the paper",
       note="taken sign for sign the existential signs govern only the first conjunct; slip of the pen: the bracket pair is not written, r04 and r17 have it; with the bracket the next line passes")
def a(): return fo(f"{SA} -> ({LIT} <-> {MEAN})", 2)


@claim(P, "r26.4", "equivalence", "The same with the bracket after (Eb) supplied.", f"{SA} -> ({FIRST} <-> {MEAN})", note="corrected formalisation of the line before; Du(a) is D(a,u)")
def a(): return fo(f"{SA} -> ({FIRST} <-> {MEAN})", 2)


@claim(P, "r26.8, r28.1", "equivalence", "The second formula of r26 is the replacement of the conclusion of the rule.",
       f"{SA} -> ({AIM} <-> (all a. (Du(a) -> (B(a) -> (all v. all b. (D(b,v) -> C(a,b,v)))))))")
def a(): return fo(f"{SA} -> ({AIM} <-> (all a. (Du(a) -> (B(a) -> (all v. all b. (D(b,v) -> C(a,b,v)))))))", 2)


def r27(x): return f"{SA} & (all v. {FIRST}) -> (ex a. (Du(a) & (B(a) -> (ex b. (D(b,v) & C(a,b,{x}))))))"


@claim(P, "r27.6", "reading", "From the first formula of r26 one gets the formula of r27, as it stands with c as last letter.", r27("c"),
       repair=r"r27.6: $\mathfrak{C} a,b,c$ -> $\mathfrak{C} a,b,v$", ink="unclear 65", status="open", earlier="required",
       note="first: c or v was left open. c fails, v passes (next line); a, b and u in the last place are no candidates: r28 and r26 have v there. The ink is a thick filled hook with an arm up to a dot, a correction; it can be v written over c, but does not show v plainly")
def a(): return fo(r27("c"), 2)


@claim(P, "r27.6", "reading", "The same with v as last letter.", r27("v"), repair=r"r27.6: $\mathfrak{C} a,b,c$ -> $\mathfrak{C} a,b,v$", ink="unclear 65", status="open",
       earlier="required", note="first: the only reading of the two under which the step holds")
def a(): return fo(r27("v"), 2)


@claim(P, "r29.1", "step", "The transfer formula in the form with the conjunct repeated.", f"{SOLU} -> ((ex a. (Du(a) & P(a))) -> (Du(c) -> Du(c) & P(c)))")
def a(): return fo(f"{SOLU} -> ((ex a. (Du(a) & P(a))) -> (Du(c) -> Du(c) & P(c)))", 3)


@claim(P, "r29.5", "step", "Existence half of Sol.", f"{SOLP} -> (ex c. D(c,u))")
def a(): return fo(f"{SOLP} -> (ex c. D(c,u))", 3)


@claim(P, "r26-r29", "provable", "From the first formula of r26 (for every v) the second is reached.", f"{SA} & (all v. {FIRST}) -> {AIM}",
       note="the page gives r27 and r29; generalisation over v in between is left out")
def a(): return fo(f"{SA} & (all v. {FIRST}) -> {AIM}", 2)
