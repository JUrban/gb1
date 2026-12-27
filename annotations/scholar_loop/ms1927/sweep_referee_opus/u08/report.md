# Referee's report: R073, R077, R081

**Verdict: stands, with a gap.** The three results are right as stated in the table. One side step under R073 (the series of page 38) is not carried out and leaves a condition unnamed. I close it below; none of the three results depends on it.

## The statement
* **R073.** The page's (p. 34 r17-r21), with the definition of page 33. The premises are those of r19-r21, the letter of r19 set right, and are declared as assumed.
* **R077.** The clauses of p. 36 r10-r17 are definitions, as the answer says. The formula of the table equates two wordings of "exactly one"; only the first is on page 36.
* **R081.** The first clause is the table's sharpening of r16 ("infinite"), the second is r17-r19. That every concept has a number which is a thing is Frege's assumption, and is stated. Page 40 rejects both his proof and Dedekind's; for Frege the answer only hints at that.

## The steps
**R073.** The 28-line derivation is correct.

**R073, page 38: the gap.** The answer cites K04 (a is no value on objects), K05 (different *objects* have different thoughts) and an induction it does not write out. That the members of the series are objects needs premise (2), not named here. Without (2) the claim can fail although K04 and K05 hold (J03): a is an object and no thought, phi(a) a thought and no object, phi(phi(a)) = a.
*Closed:* by K01 every member is an object. Claim for i: the i-th member differs from every later one. For i = 0 this is K04, since a later member is phi of an object. From i to i+1: the members i+1 and j+1 (i < j) are phi of two objects that differ by the claim for i, so they differ by K05.

**R077.** The 47-line derivation is correct. I read the checker's rules and found no fault.

**R081.**
* **L1.** Right. The maps used are two-place, so "comprehension for concepts" must cover relations; this should be said.
* **L2.** Right. If E(z) and F(z,w), then Phi(m,z) in both cases, so z serves as the c for w.
* **L3.** Right. "Not 0 is handed on" is the last part of L1, not named there. In the second case Phi(b,c) and F(a,b) do give Phi(a,c).
* **L4.** Right. L3 needs a finite, so "a is finite" goes along in the induction, which is allowed.
* **L5.** Right. R lies in P without x, and h(x) is in R but not in the new image, so the new image is a proper part.
* **Theorem.** Right. The image of the successor lacks 0, and 0 is finite.
* **Second clause.** Right. By the definition of "greater" on page 39 no number exceeds itself.
* **No finite model.** True, since d things give d+1 sizes; K12 shows it for 1-5 only.

## The first reader's programs
All 14 pass. K01, K04, K05, K06 and K13 are real derivations. Two test less than claimed:
* **K08** compares sizes only, an identity of arithmetic that cannot fail. No map is built, and "nothing precedes 0" is not tested.
* **K11**: the part called "the reduction step" never runs, since it asks for a one-one map of a finite set onto a proper part (J14). Its first half is a real test.

K10 puts the successor series in by hand, as its title says. No proof rests on these tests.

## My own programs
15 checks, all pass, no counterexample.
* R073: the clauses from their own premises (J01); the page 38 series (J02) and its missing premise (J03).
* R077: the formula (J04; its quantifier rank makes this a decision for all domains); the recursion, with equinumerosity by search (J05).
* R081: L1 with the maps built (J06); L2 and L3, which fail when their conditions are dropped (J07, J08); the step of L3 (J09); L4 with F computed from concepts (J10); the theorem in a symbolic infinite domain (J11); the step of L5 on an infinite concept, where it is not void (J12); L5 (J13); the second clause (J15).
