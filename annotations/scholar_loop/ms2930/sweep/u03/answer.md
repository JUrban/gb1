# R289: axiom systems as relations of their predicates (p. 123, r12-r13)

**Item.** "Jedes Axiomsystem der ersten Stufe lässt sich auffassen als eine solche Beziehung zwischen den variablen Prädikate[n]." To be shown: every axiom system of the first level is a relation between predicates, of the kind just illustrated (r08-r11).

**What I did.** I stated the claim precisely, proved it by induction on formulas and checked the steps on finite cases. The row is marked T and is used as transcribed; I looked at its photograph but claim no independent reading of the shorthand.

**Statement.** Let the system have finitely many axioms A1, …, Ak of the first level (quantifiers over individuals only; identity allowed), with basic predicates R1, …, Rn. Put for them new predicate variables P1, …, Pn with the same numbers of places, and let F(P1, …, Pn) be A1[R:=P] & … & Ak[R:=P]. Then (a) F is a formula of the first level whose free signs are just these variables; (b) for every domain D and all predicates S1, …, Sn on D: F(S1, …, Sn) is true exactly if (D; S1, …, Sn) satisfies the axiom system.

An axiom with free individual variables is meant for all their values; replace it first by its generalisation (K04).

**Proof.**
1. Lemma: for every formula A of the first level, all D, S and all values v of the individual variables, A[R:=P] with P:=S has under v the same value as A in (D; R:=S). Induction on A.
2. Atom Ri(x, …): both sides are Si(v(x), …). Atom x = y: both sides are v(x) = v(y).
3. ¬, &, ∨, →, ~: the same truth table is applied to values that are equal by induction.
4. (x)B and (Ex)B: x runs over the same D on both sides, and by induction B and B[R:=P] agree for each value. The Pi are predicate letters, so no individual variable gets captured.
5. F is the conjunction of the closed formulas Ak[R:=P], so by the lemma it is true exactly if every axiom holds in (D; S). That is (b). (a) is read off the construction. ∎

So the class of the n-tuples (S1, …, Sn) that satisfy F is the class of models on D, and F expresses it as r09-r11 express their relations. The steps rest on the argument above; K01-K04 check it (K02 completely for four systems on domains of 1-3 things, K03 and K04 on seeded samples).

**The condition "finitely many".** The page does not say it. It agrees with the lecture's usage as the account gives it (p. 90: axioms 𝔄1, …, 𝔄k). For an infinite list the conjunction is not a formula, and "a relation expressed by one formula of the first level" can fail. Example: A_n = "at least n things have P", n = 1, 2, … (K05). The common relation is "P holds of infinitely many things". Suppose F(P) of quantifier depth q expressed it. Compare an infinite domain with a domain of q things, P holding of everything. By induction on a subformula of depth r with at most q−r variables assigned, assignments with the same pattern of equalities give the same value: at a quantifier, an old element is answered by its partner and a new one by a new one, which exists in the small domain because fewer than q are used. So F has the same value in both, although only the first satisfies all A_n. K06 checks the finite analogue (q against more than q things, q = 1…4).

An axiom meant for every predicate (such as induction with a variable A) is outside the statement: it needs (X), so it is not of the first level, and as a schema it is an infinite list.

**Outcome.** Proved by hand for finitely many axioms. R289: from *stated, not checked* to *stated, proof supplied by a reader*. No reading is at stake.

**Open.** Nothing for finite systems.
