from base import *
P = "97"


@claim(P, "r03.1", "provable", "If some k up to b has A, there is a least number with A.", "for all A, b: (Ek)(Ak & k<=b) -> (Ea)(Aa & (c)(c<a -> not Ac))")
def a(): return num(lambda A: all(imp(any(k in A and k <= b for k in R), any(least(A, x) for x in R)) for b in R))


@claim(P, "r01-r03", "step", "It is proved by induction on b: start and step.",
       "V(b) = for all A r03 holds; V(0); from V(b): some k<=b', and either some k<=b has A (V(b)) or b' itself is least",
       note="the page only names the induction; the step was supplied by the program's case distinction and holds in both cases")
def a():
    def t(A):
        if 0 in A and not least(A, 0): return False
        for b in range(N - 1):
            if any(k in A and k <= b + 1 for k in R) and not any(k in A and k <= b for k in R) and not least(A, b + 1): return False
        return True
    return num(t)


@claim(P, "r04.3", "step", "From r03 with k := b.", "Ab & b<=b -> (Ek)(Ak & k<=b), hence Ab -> (Ea)(least a)")
def a(): return num(lambda A: all(imp(b in A, any(k in A and k <= b for k in R) and any(least(A, x) for x in R)) for b in R))


@claim(P, "r06.3", "step", "Rule for the existential sign, and then the existential sign is put in front of the implication.",
       "((all b. (P(b) -> (ex a. D(a)))) -> ((ex b. P(b)) -> (ex a. D(a)))) & (((ex b. P(b)) -> (ex a. D(a))) -> (ex a. ((ex b. P(b)) -> D(a))))")
def a(): return fo("((all b. (P(b) -> (ex a. D(a)))) -> ((ex b. P(b)) -> (ex a. D(a)))) & (((ex b. P(b)) -> (ex a. D(a))) -> (ex a. ((ex b. P(b)) -> D(a))))", 4)


@claim(P, "r07.3", "provable", "There is at most one least number with A.", "least(A,a) & least(A,b) -> a = b for all A, a, b", note="uses that of two different numbers one is smaller (proved on page 116)")
def a(): return num(lambda A: all(imp(least(A, x) and least(A, y), x == y) for x in R for y in R))


@claim(P, "r08.1", "provable", "There is a number that is the least with A if some number has A, and 0 otherwise.", "for all A there is a with (E -> least a) & (not E -> a=0)")
def a(): return num(lambda A: any(KA(A, x) for x in R))


@claim(P, "r09.5-7", "step", "The proof by the two cases, using r06 and nothing about the numbers but 0.",
       "((ex b. P(b)) -> (ex a. D(a))) & (ex z. Z(z)) -> (ex a. (((ex b. P(b)) -> D(a)) & (~(ex b. P(b)) -> Z(a))))", note="Z(a) is a=0")
def a(): return fo("((ex b. P(b)) -> (ex a. D(a))) & (ex z. Z(z)) -> (ex a. (((ex b. P(b)) -> D(a)) & (~(ex b. P(b)) -> Z(a))))", 3)


@claim(P, "r10.6", "equivalence", "The formula abbreviated in r10 is the one behind the existential sign in r08.", "((E -> F) & (~E -> Z)) <-> (((E -> F) & ~E) -> Z)",
       repair=r"r10.6: $\dots \& \overline{(Eb)} Ab \to a=0$ -> $\dots \& (\overline{(Eb)} Ab \to a=0)$", ink="not shown 92", status="fails on the paper",
       note="read by his own rule that the arrow separates more than &; slip of the pen: the bracket pair round the second member is missing, r08 has it; the row ends right after the 0")
def a(): return tt("((E -> F) & (~E -> Z)) <-> (((E -> F) & ~E) -> Z)")


@claim(P, "r11.6", "provable", "Existence for the abbreviated formula (brackets as in r08).", "for all A: (Ea) K_A a")
def a(): return num(lambda A: any(KA(A, x) for x in R))


@claim(P, "r12.5", "provable", "Uniqueness for the abbreviated formula, by the same two cases.", "K_A a & K_A b -> a = b for all A, a, b")
def a(): return num(lambda A: all(imp(KA(A, x) and KA(A, y), x == y) for x in R for y in R))


@claim(P, "r13.2", "reading", "Existence and uniqueness together are the condition named in r13, which the rule for the restricted epsilon asks for.", "for all A exactly one a has K_A a",
       repair=r"r13.2: $\mathfrak{Vol} \mathfrak{K} _A$ -> $\mathfrak{Sol} \mathfrak{K} _A$", ink="shown 93", status="holds with a change the ink shows", earlier="required",
       note="first: V to S. What is computed is that K_A satisfies Sol; the sign V is defined nowhere in the lecture. First letter like the German S of page 95: hook at the top right")
def a(): return num(lambda A: sum(KA(A, x) for x in R) == 1)


@claim(P, "r14.1", "step", "The epsilon formula for kappa.", "K_A(kappa A) for all A")
def a(): return num(lambda A: KA(A, kappa(A)))


@claim(P, "r15.1", "step", "First member of r14: kappa is the least number with A if there is one.", "(Eb)Ab -> least(A, kappa A)")
def a(): return num(lambda A: imp(bool(A), least(A, kappa(A))))


@claim(P, "r16.1", "provable", "First axiom of selection for kappa.", "Ab -> A(kappa A)")
def a(): return num(lambda A: all(imp(b in A, kappa(A) in A) for b in R))


@claim(P, "r17-r18", "step", "For equivalent A and B, K_A and K_B are equivalent; and K_B holds of kappa B.",
       "(all a. (P(a) <-> Q(a))) -> (KP(c) <-> KQ(c)) with KP written out, L a relation for <, Z for =0; and K_B(kappa B) by number",
       note="holds for any relation in place of <")
def a():
    def k(p): return f"(((ex b. {p}(b)) -> ({p}(c) & (all d. (L(d,c) -> ~{p}(d))))) & (~(ex b. {p}(b)) -> Z(c)))"
    r = fo(f"(all a. (P(a) <-> Q(a))) -> ({k('P')} <-> {k('Q')})", 2)
    return r if r[0] == "FAIL" else num(lambda B: KA(B, kappa(B)))


@claim(P, "r19.1", "step", "From the two formulas of r18.", "(KA(k) <-> KB(k)) & KB(k) -> KA(k)", note="c := kappa B")
def a(): return tt("(F -> (K <-> L)) & L -> (F -> K)")


@claim(P, "r21.1", "step", "Axiom of equality of choice for kappa, from r14, r19 and the uniqueness of r12.", "(F -> K(b)) & K(a) & (all x. all y. (K(x) & K(y) -> x = y)) -> (F -> a = b)")
def a(): return fo("(F -> K(b)) & K(a) & (all x. all y. (K(x) & K(y) -> x = y)) -> (F -> a = b)", 4)


@claim(P, "r22", "other", "Kappa has the properties of the selection function; checked also against the three axioms of the next page.",
       "for all A: kappa A satisfies (I) Ab->Ae, (II) Ab->e<=b, (III) e/=0->Ae of page 98, and is the only value that does", note="so kappa is exactly the epsilon of page 98")
def a(): return num(lambda A: cands(A) == [kappa(A)])
