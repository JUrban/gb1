# Item 19: R192 (page 81, r15-r30)

**Item.** Decide whether the two epsilon axioms of R192 leave anything to prove, and prove what goes with them.

**Statement** (r23, r28):

- (C1) (Ea)Aa -> A(eps_a Aa), "or" (C2) Ab -> A(eps_a Aa)
- (E) (a)(Aa <-> Ba) -> eps_a Aa = eps_a Ba

**Outcome.** C2 (or C1) and E are laid down as axioms, so there is nothing to prove for them. Three assertions go with them: the two forms are interchangeable (r23); they hold together (implicit in taking both); E now has to be postulated, although formula (1) of page 80 was provable (r25-r28). All three are established below. A look at the page overview agrees with r23 and r28 as read. No reading is at stake.

## 1. C1 and C2 are interderivable (K01, K02, every step checked)

C1 to C2: Ab -> (Ea)Aa (logical axiom); C1; chain.
C2 to C1: C2; (Eb)Ab -> A(eps) by the existential rule (b is not free in the conclusion); Aa -> (Eb)Ab; hence (Ea)Aa -> (Eb)Ab by the same rule; chain.

## 2. Under Sol(A), E follows from C1 (K03, every step checked)

Assume (a)(Aa <-> Ba) and Sol(A), that is existence and uniqueness. C1 gives A(eps A), so B(eps A), so (Ea)Ba. C1 gives B(eps B), so A(eps B). Uniqueness gives eps A = eps B. So the new axiom does work only where Sol is not assumed.

## 3. C2 and E hold together (hand proof; K04 on small domains)

Take a non-empty domain M and a function c choosing from every non-empty subset (any value on the empty set). Let eps_x F denote c of the extent of F, parameters fixed. By induction on formulas, putting a term for a free variable, or a formula for a predicate letter, commutes with this evaluation. So the logical axioms and rules stay valid. C2 is valid, since if b is in the extent, c picks a member of it. E is valid, since equal extents give the same argument to c. So no contradiction is derivable from the logical calculus with C2 and E.
A finite M needs no choice principle; already the one-element domain suffices. This says nothing about adding number axioms or 0 unequal 1 with further assumptions; those are not part of this item.

## 4. E does not follow from C2 (hand proof; K05 on a stock of formulas)

It is not enough to give eps_a Aa and eps_a Ba two different values: C2 must hold for every formula put for A, and the equality axiom for every term containing eps.

Model: M = {0,1}, equality is identity, A and B true of both. For a term eps_x F, call *frame* the formula F with each largest subterm containing neither x nor a variable bound inside F replaced by a blank (one blank per occurrence, bound variables numbered). Value: 0 if the frame is A(x); 1 if it is B(x); otherwise the least member of the extent of F, or 0 if that is empty.

- The value depends only on the frame and on the extent under the given values of the parameters. Putting a term for a parameter leaves the frame as it is, because the new term again lies inside a blank. So substitution of terms commutes with evaluation, and the equality axiom holds for all formulas.
- C2 holds for every F: for the frames A(x), B(x) everything satisfies F; otherwise a member of the extent is chosen when there is one.
- All other logical axioms and rules are valid under any values of the terms. Substitutions for predicate letters in a proof can be moved back to the axiom instances, which are all valid here.
- In E the premise is true and eps_a Aa = 0, eps_a Ba = 1.

So E is not derivable from the calculus with C1/C2. The page's step of taking it as an axiom is therefore needed. (The converse also fails: with every eps term equal to 0, E holds and C2 does not; K06.)

## What rests on what

Sections 1 and 2 are derivations checked by rule. Sections 3 and 4 are my arguments for all formulas; the programs test them only on small cases (K04: domains up to 4 for C2, up to 3 for both; K05: 918 formulas with one parameter and nested eps terms). The equality axiom is covered by the argument, and K05 tests only substitution of three terms for the parameter.

## Table of results

R192: "stated, tested only" -> "stated, proof supplied by a reader", for the three assertions above; the axioms themselves need none. Nothing remains open in this item.
