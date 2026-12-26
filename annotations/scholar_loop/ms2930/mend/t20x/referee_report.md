# Referee's report: item 12, page 118, r15–r18 (R270)

**Verdict: stands, with a gap.** The theorem is right and is the page's. One case of the induction, case 6 of the lemma, gives a reason that does not yield its claim. The missing premise is a hypothesis of the lemma, so I can close the gap (below).

## The statement

The page says: instead of "𝔄(A,B,a) is deductively equal to 𝔅(A,B,C,a,e)" we now have the equivalence of the two formulas closed by all-signs. The answer proves: mutual derivability holds if and only if that equivalence is derivable. This is the page's claim, for arbitrary formulas and in the calculus of pages 064 and 114. Mutual derivability is his own explanation of the term (outline "Gegenseitige Ableitbarkeit, Deduktionsgleichheit" in the running text).

## The gap: lemma, case 6 (Eins-schema)

The given step goes from 𝔙(a) → 𝔘 to (Ex)𝔙(x) → 𝔘. After exchange the schema is applied to 𝔙(a) → (𝔓 → 𝔘), so a must not occur in **𝔓 → 𝔘**. The answer says this holds "by the condition on the given step". That condition says only that a is not in 𝔘. It says nothing about 𝔓.

Counterexample to the step as reasoned: 𝔓 = A(a), 𝔙(a) = ¬A(a), 𝔘 = C. From 𝔓 one gets ¬A(a) → C by the propositional calculus. The given step to (Ex)¬A(x) → C is allowed, since a is not in C. But A(a) → ((Ex)¬A(x) → C) is false in two things. With the formula variable A in place of A(a), A → ((EX)¬X → C) fails in the same way (J01, J02).

**Closing it.** Read: "The variable is not in 𝔘, by the condition on the given step, and not in 𝔓, because 𝔓 is closed." The lemma assumes 𝔓 closed, and case 5 argues in just this way. The answer's remark that with an open premise "cases 5 and 4 fail exactly at the bold places" is likewise incomplete: case 6 fails too.

## The other steps

* Cases 1–5: follow; 4 and 5 name closedness where they need it.
* Case 7: the converse rules have no variable condition, so nothing about 𝔓 is needed.
* Case 8: correct, but renaming is missing from the answer's list of rules. It is a rule of the manuscript (page 059), so this is a slip in the list, not a gap.
* With renaming added, all rules are covered.
* Theorem, both directions: follow. Binding without an antecedent is page 067; for formula variables the same device (a derivable antecedent) serves.
* The limit (first against second stage) rests on Gödel's theorem and on the provability of the consistency of arithmetic on the second stage. The proof does not use them.
* r17.1: the ink allows b; the proof is indifferent to it.

## The first reader's programs

`proof/checks/run_all.py` prints 17 of 17 pass. The kernel accepts lines only by the rules. `lift` is the induction itself, and every lifted line is compared with 𝔓 → 𝔊ᵢ.

* K14 is a random sample and is called one. Its rules do not include renaming, and the answer says so.
* K15 and K16 test cases 5 and 4 with an open premise. No check does this for case 6, so the programs do not show the gap.
* I find no check that tests less than its own line claims.

## My own program

`checks/run_all.py`, own code with named bound variables, prints 8 of 8 pass:

* J01, J02: the two counterexamples to case 6 as reasoned.
* J03: case 6 on all triples from 8 formulas, in one and two things. No failure when a is not in 𝔓; 10 failures when it is.
* J04: 300 random derivations from closed premises, with renaming as a real rule, lifted by the eight cases and re-checked.
* J05: 1500 lines of these, with 𝔓 before them, are true in one and two things; 112 are false without 𝔓.
* J06: r19–r20 derived in both directions through the lemma.
* J07: the statement on all 256 pairs of truth functions of A, B.
* J08: open premises, cases 4 and 5.
