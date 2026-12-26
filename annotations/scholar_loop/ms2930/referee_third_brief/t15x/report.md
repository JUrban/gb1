# Referee's report: page 31, r13–r16 (R080), the sharp cycle theorem

**Verdict: stands, with a gap.** The theorem is true. One step on which it rests does not follow from the reason given. I close it below in one line.

## The statement

The page (r13–r16, clear in the photograph) says: a system of sentences on finitely many elements has different axiom systems if and only if it contains a cycle a₁→a₂, …, aₙ→a₁. The answer proves the theorem the item asks for, R080's "holds instead", with the same rule (r05–r07) and closed systems (r08–r10). This is not the page's sentence word for word: "independent" is added, and an isolated two-element cycle is excepted. Both changes are necessary and the answer names both. Hence "in part" in `referee.tsv`; measured against the item, the statement is exactly the one wanted.

## The gap: part 1, case (i)

The proof replaces the sentences inside a class C by a cycle H, thins to T, and claims that T still contains all of H. Its reason: "no c_i→c_{i+1} comes by the rule from two other sentences of H."

That excludes one application of the rule to two members of H. Thinning removes a sentence if it is derivable from the others in any number of steps. The reason therefore does not give the claim. Example: in {0→1, 1→2, 2→3, 0→3}, the sentence 0→3 does not come from two other sentences, yet it is derivable from the three others and thinning may remove it (J03). (P) does not help: it only says that the derivation stays inside H.

The result rests on this step: T ≠ T′ is concluded from T and T′ having exactly H and H′ inside C.

**Closing it.** c_i→c_{i+1} is the only sentence of H that starts at c_i. By (P), a path from c_i to c_{i+1} in the thinned system uses only H, so its first step is c_i→c_{i+1}. Hence that sentence is in T. The same holds for H′. J04 computes it for cycles of 3 to 7 elements. J05 confirms the claim for every thinning on 4 elements.

## The other steps

I found nothing wrong in them.

* **Part 0.** (P) also covers a path that returns to its starting element. The further element in (ii) is outside {a,b} because, without (i), the class has only two elements.
* **Case (ii).** The recovering sentences b→a and a→d are not among those dropped. A sentence of T leaving the class must start at a, since none starts at b. The rule is symmetric under reversal of arrows (J06).
* **Part 2, (α)–(γ).** Each argument puts the sentence itself into S, not merely its derivability. This is what case (i) lacks.
* **Part 2, induction.** All pairs are covered: a two-element class has no outside link, so x→y between different classes has both ends alone. "Likewise between z and y" is indeed similar. The measure falls strictly (J07).
* **Conclusion.** Minimality and uniqueness follow from "every axiom system contains M" and "M generates R".
* **The page's sentence.** Both counterexamples are right (J08, J09).

## The first reader's programs

All 13 checks pass, and I found none that tests less than `answer.md` says. The listings on 4 and 5 elements are complete, and K09 is called a sample. The programs do not test the faulty reason. K05 and K08 only assert that H survives in the constructed T, which is true.

## My own programs

`checks/run_all.py` uses none of the first reader's code; 9 of 9 checks pass.

* J01: the theorem by listing all sentence sets on 1 to 4 elements, a→a counted (4180 closed systems).
* J02: the theorem for all 154303 closed systems on 5 elements with a→a counted, a case the first reader did not cover. It uses this lemma: there is exactly one independent axiom system iff the indispensable sentences generate R.
* J03–J05: case (i): the insufficient reason, the repair, and every thinning.
* J06: case (ii), every thinning, both directions (888 cases on 4 elements).
* J07: the induction of part 2 (10260 triples).
* J08–J09: the page's sentence.

No counterexample to the theorem was found.
