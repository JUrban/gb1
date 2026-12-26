# Referee's report: page 31, r13–r16 (R080), the sharp cycle theorem

**Verdict: stands.** No gap found.

## The statement

The theorem in `answer.md` is the one `ITEM.md` asks for: a finite closed system has more than one independent axiom system iff it contains a cycle of three or more elements, or a two-element cycle connected with a further element. Rule (r05–r07), closedness (r08–r10) and finiteness (r12) are the page's.

It is not word for word the sentence of the page. Rows 13–16 say "different axiom systems" iff there is a cycle a₁→a₂, …, aₙ→a₁, with no bound on n and without "independent". That sentence is false (a→b, b→a alone). The proof says so openly and leaves the status `fails as written`. I therefore enter "in part": the page's necessary half (read with "independent") follows from part 2; its sufficient half is proved only in corrected form.

## The steps

All 26 lines of `steps.tsv` are true and follow from what they cite. The places I doubted most:

* **Part 1 (i), "the sentences of T inside C are exactly H".** Thinning could in principle remove a sentence of H. It cannot: by (P) a path between elements of C stays in C, where only H is left, and the rest of H does not lead from c_i to c_{i+1}. Sentences c→c inside C are replaced too, so nothing else is left there.
* **Part 1 (ii), "each is recovered from b→a, a→d".** This needs a→d in R, which closure gives from a→b, b→d. T must keep a sentence from a to the outside: by (P) the path from a to c crosses out once, and it cannot do so from b. The reversal for links into the class is legitimate, since rule and condition are symmetric.
* **Part 2 (γ).** "z would lie between" needs z→y in R; the rest of the path gives it, as z ≠ y. Removing steps z→z is harmless since x ≠ y.
* **Part 2, induction.** The count must fall strictly. The set between x and z lies in the set between x and y: w→z→y gives w→y, and w = y would put y and z in one class, though z is alone. z belongs to the larger set only. For the other half, w = x would put x and z in one class. So "likewise" is justified.
* **Part 2, "z is alone in its class".** A two-element class containing z would be {z, z′}. x and y are alone in their classes, so x is outside it and linked to it, against the negation of (ii).
* **All sentences covered.** If (i) and (ii) fail, a sentence lies in a two-element class or joins elements alone in their classes; loops of the latter are (β).
* **Conclusion.** M lies in every axiom system, so no proper part of M generates R; an independent S has nothing beyond M.

The closing remark (a→a not counted) and the section on the page's sentence are right; the result does not rest on them.

## The first reader's programs

`proof/checks/run_all.py` prints 13 of 13 pass. I read the code.

* K04 and K07 really list every independent axiom system, for 4 elements with a→a counted and for 5 without.
* K05 and K08 build T, T′ and M and test that they generate and are independent. For M they also test that each member is missing from what the rest of R yields, which is the containment in every axiom system.
* K05, K08 and K09 try only one order of thinning. The proof claims it for any order; `answer.md` does not say that the programs test more.
* K09 is a sample and is called one.
* The outcome line "complete listing up to 5 elements" is, for 5, true only with a→a not counted; the section on checks says so. My J05 supplies the other convention.

I count no check that tests less than is claimed.

## My own programs

`checks/run_all.py` uses none of the first reader's code: 14 of 14 pass.

* J01–J05: the theorem for all closed systems on 1 to 5 elements, a→a counted (154303 systems on 5 elements), with all independent axiom systems listed. No counterexample.
* J06–J07: (P), and the condition word for word against the condition by classes.
* J08–J09: part 1 with every ring through the class and every possible result of thinning, in both directions of the link.
* J10–J13: part 2: coverage, M in every axiom system (independent or not), strict descent of the induction, M the only independent system.
* J14: the counterexample to the page's own sentence.

J06–J13 run over all closed systems on 4 elements. For larger numbers I rely on the argument, which I checked by hand.
