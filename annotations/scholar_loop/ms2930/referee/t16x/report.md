# Referee report: replacement of parts, contexts of any depth (R150, R168)

**Verdict: stands, with a gap.** The theorem is right. Step 7 chooses its new letter too freely; the mend is a few words, given below.

## The statement

P. 71 r05-r08 states replacement for a part "im Sinne des Aussagenkalküls"; r09-r11 name the cases &, ∨, ¬, and r12-r14 the case (x). The theorem has the same conclusion and the same calculus (p. 63). It covers all of this and adds →, ~, (Ex) and replacement at some places only.

It adds two hypotheses and says so. "𝔄 überführbar in 𝔅" is not in the readable ink of r05-r09; without it the sentence is false. "𝔗 is a formula" is likewise needed: of my 548 replacements which give no formula, 310 are refuted in one or two things. So it is the page's statement, with the omissions repaired.

One reservation on R150: p. 65 has only the heading "Ersetzungsregeln" and a list of single replacements. The general sentence is not written there. The answer says this, yet keeps "stated" in the proposed status; "presupposed" would be more exact.

## The steps

* **0, 2-6:** follow. The 13 identical formulas are tautologies by my own tables. Cases 5 and 6 use cases 2-4 as operations on equivalences already derived, so there is no circle.
* **1:** follows. P. 63 r13 inserts for one letter at a time, while the answer puts in t₁,…,tₙ at once. Going through new letters closes this (J10).
* **7: gap.** "Take a free letter a that occurs nowhere *in K*." This is not enough. The statement displays only those letters of 𝔄, 𝔅 which K binds, so 𝔄, 𝔅 may have further free letters, and these do not occur in K. Example: K = (x)(H & Q(x)), 𝔄 = P(b), 𝔅 = ¬¬P(b). The letter b is not in K, so step 7 permits a = b. Then F₁(b) = P(b) & Q(b), and the front member (x)(P(b) & Q(x)) contains b. The sentence "the letter a is not in the front member" is false, and the schema is barred (J08).
  **Mend:** take a letter which occurs neither in K nor in 𝔄 nor in 𝔅. Then a stands in F₁(a), G₁(a) only where K₁ had x, it is absent from (x)F₁(x) and (x)G₁(x), and the rest of the step goes through as written.
* **8:** "the same" is justified; it inherits the gap and the mend.
* **Exhaustion of cases:** follows from p. 63 r17-r21. K₁(a)[𝔄] is a formula because (x)F₁(x) is one.
* **Conditions 1-3:** correct.

## The first reader's programs

As delivered, `proof/checks/run_all.py` stops with an import error, because it looks for `tools/` inside `proof/`. With the path of `tools/` supplied, all 16 checks pass in 11 seconds.

* **K02 cannot fail:** it compares a table entry with itself. **K03 cannot fail:** the "four functions" are all functions from {0,1} to {0,1}. Both claims are trivially true.
* K04 is complete as claimed (I also count 1,471 contexts).
* K07-K11 do test derivations line by line, with a checker that applies the conditions on a and x. But no pair 𝔄, 𝔅 has an undisplayed free letter, so they miss the gap. The builder has the same slip: for K = (x)(H & Q(x)) it succeeds with 𝔄 = P(b) and fails with 𝔄 = P(a1), though a1 is a legal free letter there (J09).
* K12 spoils lines only by negating them, plus one breach of the condition on a.

## My own checks (11, all pass)

* The statement itself: a tautology for all 1,471 propositional contexts to depth 2 and 300 random ones of depth 6 (J01, J02).
* With quantifiers: 2,272 replacements whose results are formulas, from three pairs 𝔄, 𝔅 (one with an undisplayed letter, one with a clash of bound letters). They were tested in all structures of one thing and 40 drawn structures of two; no counterexample (J05).
* The induction with the mended step 7, by a separate builder and checker: 1,880 contexts and pairs, and 149 random contexts of depth 6; all accepted (J07, J11).
