# Page 99 (his 104): quantifiers from the choice function; consistency proof for a single epsilon

S1 (r01-r03) `holds`. Point 3 of the list begun on p. 98. Adding A eps_a(Aa) <-> (Ea)Aa and A eps_a(not-A a) <-> (a)Aa to the axioms for the choice function gives the calculus with (a), (Ea). (As on p. 114: A b -> A eps_a A a is A b -> (Ea)Aa; applied to not-A and contraposed it is (a)Aa -> A b; the two rules come by substituting the epsilon-term for the free variable.) The descriptive operator "the one which" is covered as well: a unique thing with property A is chosen.

S2 (r05-r06) `holds` (after the round-2 correction). Consistency proof, simplest case: "let only a single eps_a occur", in connection with one formula A a. (moege + auftreten; before, the clause had no verb.)

S3 (r07-r10) `holds`. Initial formulas containing eps, for terms a, b, c, ..., k:
 (1) A(a) -> A(eps_a A a); (2) eps_a A a != 0 -> A(eps_a A a); (3) A(a) -> eps_a A a <= a.
 These are the instances of the three axioms of p. 98. The page calls them formulas of the first, second and third kind.

S4 (r11) `holds`. Free variables are first removed by the earlier procedure (resolution into threads, pp. 87-88).

S5 (r13-r14, insertion r11/r12) `holds`. Replace eps_a A a everywhere tentatively by 0. After reduction the figure consists of true formulas, except when a formula of kind (1) becomes false. Check: (2) has the false antecedent 0 != 0; (3) has the true consequent 0 <= z.

S6 (r15-r16) `holds`. In the exceptional case there is a numeral z with A(z) true and A(0) false after reduction.

S7 (r16-r18) `holds`. Run through 0, 1, ..., z to the first z0 with A(z0) true; z0 != 0. This is a finite search, so the least-number principle is not presupposed.

S8 (r18-r19) `holds`. Replace eps_a A a by z0 and reduce again. Now kinds (1) and (2) are true: both have the true consequent A(z0).

S9 (r19-r22) `holds`. Kind (3) is true too: if a reduces to z1 with A(z1) true, then z1 is none of the numerals before z0, so z1 is z0 with some strokes (perhaps none), hence delta(z0,z1)=0, i.e. z0 <= z1.

S10 `gap` on this page, closed on p. 117 (his 105). The value of A(z) must not depend on what replaces eps_a A a. This holds because this eps does not occur in A; p. 117 says so and says that several eps bring complications.
