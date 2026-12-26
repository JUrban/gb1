# Referee report: R061 (II, III, IV add no formula in → alone)

**Verdict: stands.** Certainty 97.

## The statement

Page 24, r05–r11: adding II, III, IV makes no further formula built with → alone derivable than from I. The proof states exactly this, for substitution and detachment (page 23, r03 and r18: Einsetzung, Schlußschema). It is the page's statement. I looked at the photographs of pages 22 and 24. The axioms used agree with page 22: the fourth line of I is (B→C)→((A→B)→(A→C)), and the third formula of IV ends in A∼B. These are the two doubts already on record. I did not read the shorthand myself; the wording of r05–r11 is the transcription's.

## The steps

Steps 0–5 are in `steps.tsv`. Each follows from what it cites. The places I doubted:

* **0.** I 2–I 4 give the distribution formula (I rechecked this from those three alone). With I 1 this yields the deduction theorem. Premises are never substituted into.
* **2.** The claim that every member has the form c₁,…,cₖ ⇒ p with p in P holds, including the ∨ case. P is nonempty, so no list is empty.
* **3(d).** It needs the head p of each member of T(Z) to lie in P. Step 2 gives this, because Z occurs in the derivation.
* **3(c), 3(d).** The quantification of d_p over all of P is necessary. Restricted to the variables of X∨Y, III 3 fails (my J07).
* **4.** II 1, II 2, IV 1 and IV 2 also need 3(a) after "parts of the list". This is implicit and harmless.
* **Extension to V 1, V 2.** It is correct: f₀ is new and belongs to P, so the ∨ lists range over it too. V 3's translation is not derivable from I.

No case is left out, and nothing non-standard is assumed.

## The first reader's programs

`proof/checks/run_all.py`: 11 of 11 pass, 34 s. The checker in `conserv.py` accepts only axiom instances, detachments and declared premises. It does test derivations, not truth values.

* K01 tests slightly less than its line says: it allows all of I, so "from I 2, I 3, I 4" is not enforced. The construction uses only those three by inspection, and my J01 confirms the claim.
* K02–K05 are samples of compound instances, and K06–K08 are samples of derivations with inserted detours. `answer.md` says that general lengths rest on the argument.
* K09–K11 test what they say.

## My own checks (`checks/run_all.py`, 9 of 9, 37 s)

These use none of the first reader's code. Derivability from I is decided by a complete search for implicational proofs. Non-derivability is certified by finite Kripke models in which I–IV hold.

* J02: all 3873 pure formulas in A, B, C up to 4 arrows. Each is either derivable from I or false in a model of I–IV. No counterexample.
* J03: the same for 3000 random formulas of 5 to 8 arrows. No counterexample.
* J04, J05: the translated axioms, including V 1 and V 2, on compound instances.
* J06: lemma 3(d) on 150 random compound triples.
* J07–J09: controls (restricted ∨, V 3 and Peirce, the reading A∼C).

## Remaining

Nothing is open in the mathematics. The proof is the reader's, not Bernays's: page 24 gives none.
