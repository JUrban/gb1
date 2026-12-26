# Referee report: replacement of parts (R150, R168)

**Verdict: stands.** No step fails to follow from what it cites.

## The statement

Theorem: if A ~ B is derivable and K[A], K[B] are formulas, then K[A] ~ K[B] is derivable by the rules of p. 63. Calculus and conclusion are the page's.

One point should be said more plainly than `answer.md` says it. The sentence p. 71 r05-r08 carries an inserted restriction, "als Bestandteil im Sinne des Aussagenkalküls" (I looked at the image). Read alone, it speaks of propositional constituents only. The theorem, with A under quantifiers to any depth, is stronger than that sentence. It is what the page's account gives as a whole: p. 71 r13-r14 adds the step behind (x), and p. 70 r16 announces transformations behind all- and existence-signs. The item asks for contexts of any depth, so I count it as the page's statement. `answer.md` quotes the insertion only to say that it does not supply the transformability condition.

The two added conditions are needed: without A ~ B take S = A, T = B; without "formula", (Ey)R(y,a) ~ (Ex)R(x,a) fails behind (x).

## Steps (see steps.tsv)

* 0-6 follow. That the parts of a compound K[A] are again formulas is used without being said; it is immediate from p. 63 r20. Step 6 reuses the constructions of 5 and 3, not an induction on a longer formula, so it is sound.
* 7: the doubtful point is why x is absent from F1(a) and G1(a). The argument given is right: it needs K[B] (and K[A]) to be formulas, H to occur in K, and B to be a formula, and all three are available. Both applications of the schema meet its side conditions (a new, x absent from the schematic member).
* 8: the schema for (Ex) has a absent from the back member and x absent from F1(a), G1(a). Both directions hold.
* Exhaustion of cases: atoms, the five connectives, (x), (Ex). This matches p. 63 r17-r21.

## The first reader's programs

`proof/checks/run_all.py`: 19 of 19 print PASS. Two test less than claimed:

* K02 compares t[2x+u] with t[2y+v] only where x=y and u=v, that is, an entry with itself. It cannot fail.
* K03 tests membership in a set of all four pairs of bits. It cannot fail either.

The claim they stand for is true without them.

Lesser remarks, not counted: K07 is not every context to depth 3 (binary signs at the outer level of depth 3 are missing), and `answer.md` does not say "all". K12 spoils lines mainly by negating them and tries only one side condition of the schemata. K04-K10 and K19 do check line by line the derivations the builder makes, with A ~ B taken as given.

## My own checks (`checks/run_all.py`, 11 of 11 pass, no code of the reader used)

* The statement, semantically: five equivalent pairs, some with bound letters of their own, in every context to depth 2 over my atoms plus a sample of quantified ones of depth 3. K[A] and K[B] agree in all 43,062 cases where both are formulas (2 things, all structures), and in 800 sampled cases with 3 things (40 structures). This tests truth, not derivability; its force lies in the formula condition.
* The lemma of steps 7 and 8 in 24,763 cases: K1(c)[X] is a formula without x, c is not in K[X], and x for c gives back K1(x)[X].
* Parts of compounds (steps 2-6), substitution (step 1), the propositional implication (1,640 contexts), the two condition counterexamples, and the vacuity of K02 and K03.

## Open

Nothing in the mathematics. I did not try to read the struck passage in r09.
