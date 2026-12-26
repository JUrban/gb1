# Referee report: page 31, r13–r16 (R080), the sharp cycle theorem

**Verdict: stands, with a gap.** The theorem is true and the proof is right in plan and result. In part 1, case (i), the reason given for one step does not suffice. I close it below in one sentence.

## The statement

The page says: for finitely many elements, a closed system has different axiom systems if and only if it contains a cycle a₁→a₂, …, aₙ→a₁. I looked at r13 and r15: no bound on n is written.

`answer.md` proves a corrected statement: *independent* axiom systems, and a cycle of three or more elements or a two-cycle joined to a further element. That is exactly R080 and what the item asks for. It is not the page's sentence, and the answer says so openly. The rule, closure and finiteness are the page's. So: in part.

The remarks on the page's own sentence are right. a→b, b→a alone has one axiom system (sufficient half fails for n = 2). The closure of a→b, b→a, a→c has several without a cycle of three (necessary half fails if n ≥ 3 is demanded).

## The steps

**0.** Derivable = joined by a path; classes; (P); thinning in a finite system: all correct.

**1, case (i): the gap.** To show that thinning removes nothing from H, the answer says "no c_i→c_{i+1} comes by the rule from two other sentences of H. So the sentences of T inside C are exactly H." The first sentence excludes only derivations of one step. A sentence can be superfluous through a longer derivation: in 1→2, 2→3, 3→4, 4→1, 1→4, the last comes from no two of the others, yet follows from 1→2, 2→3, 3→4 (J07). So the "So" does not follow from the reason given.

*Closed:* H contains only one sentence beginning with c_i, namely c_i→c_{i+1}. By (P), a path in T from c_i to c_{i+1} uses only sentences of H. If c_i→c_{i+1} were missing from T, no such path could take its first step. But T generates R, so T contains every sentence of H; and inside C it has no others. The same holds for H′. ∎

The rest of the case is correct: replacing the inside of C by H still generates R (loops included), and H ≠ H′ since m ≥ 3.

**1, case (ii).** Correct. The dropped sentences b→d are recovered from b→a, a→d. T must have a sentence from a to the outside, and T′ has none. Reversing all arrows is a true symmetry of the rule.

**2.** Correct.
* (α), (β), (γ): each path argument holds. In (γ) steps z→z may be left out because x ≠ y.
* Induction: w ≠ y is argued. "Likewise between z and y" is truly the mirror image (w ≠ x, else x and z would share a class).
* The conclusion S = M follows.

## The first reader's programs

13 of 13 pass. I found none that tests less than `answer.md` says of it. K04 and K07 list all independent axiom systems. K05 and K08 build T, T′ and M; K09 is called a sample. No check touches the faulty reason in case (i): K05, K08 and K09 test that the inside of T is H, which is true.

## My programs

`checks/run_all.py`, own code, 11 of 11 pass, about 40 seconds:

* The theorem by listing all independent axiom systems on 1 to 4 elements, a→a counted (J03).
* The theorem on all 154303 closed systems on 5 elements with a→a counted, which the first reader did not reach (J04), and on up to 5 without a→a (J05). These use the test "the indispensable sentences generate R", equivalent for finite R to there being just one independent system (compared in J03).
* Case (i) for every cyclic order of every class, up to 5 elements: 1840 cases (J06); the insufficient reason (J07); the repair for m = 3 to 12 (J08).
* M is exactly the set of indispensable sentences (J09), and the count in the induction falls (J10), up to 5 elements.
* The two counterexamples to the page's sentence (J11).
