# Referee's report: page 31, r13–r16 (R080), the sharp cycle theorem

**Verdict: stands, with a gap.** The theorem is true and is now proved for every finite number of elements, but one step of `answer.md` (part 1, case (ii)) is false as written. I mend it below.

## The statement

The page says that a finite closed system has different axiom systems if and only if it contains a cycle a₁→a₂, …, aₙ→a₁. The theorem proved is not this sentence. It is the corrected form that ITEM.md asks for, with the word "independent" added and the isolated two-element cycle excepted. Hypotheses and rule are the page's. `answer.md` says this openly, and its two counterexamples to the page's sentence are right (J11). Hence "in part".

## The steps

* **0, preliminaries.** Correct. So is the translation of (i) and (ii) into classes.
* **1, case (i).** Correct. Every path between elements of C stays in C, and there T has only sentences of H, each of which is indispensable. Sentences c→c inside C are removed and recovered from H.
* **1, case (ii). Does not follow.** The text drops the one sentence b→c, thins to T, and says T "contains the sentence a→c, since a path from a to c must leave the class". It may leave towards another element d and reach c from there.
  *Counterexample:* the closure of a→b, b→a, a→d, d→c. After b→c is dropped, a→c follows from a→d, d→c. No independent axiom system of R contains a→c or b→c. With one fixed order of thinning, T = T′ (J05, J06).
  Choosing c with no class between does not help: for a↔b, a→c, c↔d the step fails for c and for d (J07).
* **"Reverse all arrows"** for a link into the class: correct.
* **2, M in every S.** (α), (β), (γ) are correct.
* **2, M generates R.** Correct. The number of elements between strictly decreases, w ≠ y is justified, the half z→y is the mirror case, and no case is missing.
* **2, conclusion.** Correct, also with (β) deleted when a→a is not counted.

## The gap closed

Let {a,b} be a class with a→c in R, c outside. Drop from R **all** sentences b→x with x outside {a,b}. Each is recovered from b→a, a→x (a→x is in R, as R is closed). Thin the rest to T. T generates a→c, so it has a path from a to c. This path leaves the class, and its first step out starts from a, because T has no sentence from b to the outside. So T contains some a→x with x outside, and no b→x. Exchanging a and b gives T′, which contains no a→x with x outside. Hence T ≠ T′. ∎

This needs no choice of c. Nothing else changes.

## The first reader's programs

All 13 checks pass. K04, K06 and K07 are complete listings, as claimed. K05, K08 and K09 are said to check "T, T′ and M constructed", but in case (ii) `two_systems` does not carry out the construction of the text. It drops *all* outside sentences of one element (`not ext(p, drop)`) and asserts only that *some* outside sentence of the other remains. That is the mended construction above. So these three checks do not test the text, and hide its error.

## My own checks (`checks/run_all.py`, 11, all pass, about 10 seconds)

* J01, J02: the theorem by definition, all closed systems on 4 elements, with a→a counted (3994) and not counted (355).
* J03, J04: the theorem for all 154303 closed systems on 5 elements with a→a counted, a case the first reader did not list. Test used: the independent system is unique iff the indispensable sentences generate R.
* J05–J07: the refuted step.
* J08, J09: the mended step, every thinning on 4 elements (444 cases); a sample of 20000 cases on 5.
* J10: case (i), every thinning on 4 elements.
* J11: the page's sentence, both counterexamples.

**Recommendation:** replace case (ii) by the text above.
