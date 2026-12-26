# Referee report: page 31, r13–r16 (R080), the sharp cycle theorem

**Verdict: stands.** Every step follows; I found no gap.

## The statement

The rule (Kettenschluss), "abgeschlossen" and "endlich viele Elemente" are used as on the page.

The theorem proved is not the page's sentence, and `answer.md` says so. The page says: different axiom systems if and only if there is a cycle a₁→a₂, …, a_n→a₁. The theorem has two changes:

* "independent" is added. Without it the page's necessary half fails for a→b, b→c, a→c.
* A two-element cycle counts only if a further element is joined to it. Without this the sufficient half fails for a→b, b→a alone.

This is word for word the corrected form in R080, which the item asks to have proved. The page's necessary half (n = 2 allowed, independent systems) is contained in it. Hence "in part" in `referee.tsv`. R080 rightly keeps `fails as written`.

## The steps

* **0.** Derivable = joined by a path of length ≥ 1: correct. If a→a is not counted, a path without repeated elements serves. A class of m ≥ 2 elements is completely connected in R, so it contains a cycle through all its members. (P) is correct. Thinning ends because R is finite.
* **1, case (i).** H gives every sentence inside C, loops included; the other sentences are kept. T lies in the changed set, so inside C it has only sentences of H. By (P) and the simple cycle, each of these is needed. H ≠ H′ needs m ≥ 3, which is given. Correct.
* **1, case (ii).** This is used only when (i) fails, so the class is exactly {a,b} and the further element is outside. The recovery b→a, a→d uses a→d, which is in R (closure) and is not dropped. T has a sentence leaving a and none leaving b; T′ the opposite. Reversing all arrows is legitimate: the rule is symmetric under it.
* **2, M lies in every axiom system.** (α), (β), (γ) are correct. In (γ), dropping steps z→z is harmless, and a first step to z ≠ y would put z between x and y.
* **2, M generates R.** All members of R are covered: when (ii) fails, a sentence between different elements has both in one two-element class or both alone. In the induction the case w = y is treated. Its counterpart for "likewise" (w between z and y, w = x) gives x→z→x and falls in the same way. The number of elements between falls strictly, because z is not between x and z.
* **Conclusion.** Correct.
* **"No bound on n saves the sentence."** Correct. The closure of a→b, b→a, a→c has two independent systems and no cycle of three, so every bound n ≥ 3 fails.

## The first reader's programs

13 of 13 pass. K04 and K07 list completely. K05 and K08 build T, T′ and M and test generation and independence; the assertions can fail.

One check is smaller than described. K09 is announced as "3000 random ones", but it draws 1500 graphs, each used under both conventions. Only 1058 of them are different (`checks/distinct.py`). The proof does not rest on it.

## My own programs

`checks/run_all.py`: 10 of 10 pass (27 seconds), none using the first reader's code.

* J02: the theorem by listing all independent axiom systems, 1 to 4 elements, both conventions.
* J05: all 154303 closed systems on 5 elements with a→a counted. J06: all 209527 on 6 elements without a→a.
* J05 and J06 do not list the axiom systems. They use this test: there is exactly one independent axiom system if and only if the indispensable sentences generate R. (If p lies in the only system S but is superfluous, R without p can be thinned to a second system.) J03 checks the test against the listing.
* J07: M is exactly the set of indispensable sentences, for all 6-element systems without the condition.
* J08 (sample) and J09 (all 5960 cases on 5 elements): the two constructions of part 1, thinned in random order.

No counterexample was found.
