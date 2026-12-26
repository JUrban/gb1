# Referee report: item 12 (page 118, r15-r18)

**Verdict: stands.** Certainty 93.

## The statement

Page 118 says that the concept of deductive equality can now be dispensed with: instead of "A(A,B,a) is deductively equal to B(...)" we have the equivalence of the closures (r18). The answer proves: A and B are each derivable from the other if and only if cl A ~ cl B is derivable, in the calculus with bound formula variables. That is the page's statement. The page does not spell out "derivable" or the calculus; the answer's reading is the natural one, and it rightly says that derivability must be taken in the second-stage calculus on both sides.

## The steps

The proof is a deduction theorem for closed premises, then drop and bind all-signs. I went through the eight cases and both directions (steps.tsv). Each follows from what it cites.

- Cases 5 and 6 need the variable to be absent from the antecedent and from P. Both are supplied: the rule's own condition and the closedness of P.
- Case 7 leaves the final exportation or exchange implicit. This is not a gap. Any condition on the letter in the page 114 rule is met, because P is closed.
- (=>): the given derivation of B from A may generalise or substitute on A's free variables. This is harmless, since the lemma is applied to the whole derivation from cl A.

Two remarks, neither touching the theorem:

1. "A limit of entbehren": the Goedel example needs the recursion, existence and uniqueness axioms for sum and product inside A. Page 117, r09 and the axioms around it give only Sq, and the answer names none. With them added the example is right.
2. The calculus is cited as "page 064 and page 114". Page 064 is held back. The survey available here is page 063, which lacks renaming and the identity axioms. The lemma covers both if they are present.

The reading doubt on r17.1 (e or b) I leave undecided; nothing depends on it.

## The first reader's programs

checks/run_all.py prints 20 of 20 pass. The kernel accepts lines by the rules, and lift() is the induction of the answer (cases 1-7; renaming is not represented, as the answer says).

- K17 claims that A and A v not-A are not deductively equal; it only tests that the closures are inequivalent (1 check).
- K14 does what the answer says (lift and re-check). Its printed addition "79 results also true in 1 and 2 things" says little: in 64 of the 79 the premise is false in both domains, so only 15 are informative (I counted this by running their generator).

## My own tests (checks/run_all.py, 8 of 8 pass)

- J01, J02: the statement on the propositional fragment. Derivability from a premise is computed through its substitution instances. All 256 pairs over 2 letters and all 4096 pairs (A over 3 letters, B over 2): mutually derivable exactly when the closures are equivalent.
- J03-J08: the lemma's rule steps under a premise P, in second-order semantics over 1 and 2 things, on a sample of formulas. With closed P, none of the six rules fails. With open P, the all-schemas and Eins-schemas do fail. This tests soundness, not derivability; for closed P it is close to the soundness of the rules themselves.

I found no counterexample. The general first-order and second-order statement rests on the hand induction, which I checked by reading.
