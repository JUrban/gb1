# Referee's report: R154, page 66 r15–r25 with page 62 r13–r20

**Verdict: stands.** Every step follows. Two programs test less than they say; the proof does not need them.

## The statement
It is the page's: premise 𝔄→𝔅(b), b only at the argument place (66 r15), y not in 𝔅(b) (r17), conclusion 𝔄→(y)𝔅(y) (62 r17), other letters (62 r18–r19), the dual schema (62 r20). The calculus is that of page 63 with the renaming of page 59, which 66 r13 also uses. Two remarks:

* The hypothesis on b is in no transcription. I looked at the photograph of r15: 𝔄→𝔅(b) and, after an outline or two, a lone b are plain. The shorthand words are the ledger reader's; neither the first reader nor I read them anew. The theorem is false without the hypothesis (J07), which supports the reading. In r24 the insertion 𝔅*(a) is plain.
* That the premise must be a proved formula is the first reader's addition, and right.

## The steps
* **Lemma 1.** Holds. It tacitly uses that the inner formula may be taken with a new letter e. That is the lemma itself for a shorter formula, so the induction carries it.
* **Lemma 2.** Holds. In the case Qw G(w), w≠x, each intermediate formula still lacks w, since only x and y are touched; so Qw may be put back at every stage. In the case Qx G(x), x cannot be bound again inside, by 63 r21.
* **Steps 1, 2.** c is new, hence not b; 𝔄* lacks a because b was not in 𝔄.
* **Step 3.** y is not in 𝔅*(a), because steps 1 and 2 bring in free letters only. 𝔄* is untouched, so x and y may stand in it.
* **Steps 4, 5.** Both conditions are met; c stands only where a stood.
* **Step 6.** The doubtful place. Lemma 2 is stated for formulas, but 𝔅′(z) under (z) is only an "expression" (59 r22–r23). The sentence after the lemma ("inside a larger formula …") covers this: take 𝔅′(e), rename, put z back; z is neither x nor y (J05). The renamings are legal, and y→x undoes x→y exactly, because y was not in 𝔅(b).
* **Dual schema.** "The same steps" is justified: only step 4 looks at the side or the quantifier.
* **Other letters.** With y = x, 𝔅 has no x, and steps 3 and 6 fall away. With b = a, a is not in 𝔄 nor elsewhere in 𝔅, and 1, 2 and 5 fall away.
* **"Nothing can be spared."** The examples are right. For renaming the answer gives only a sketch, but a correct one: reading every (y)F as false commutes with the connectives, with the schemata for x and with substitution of free letters and keeps the axioms (x)A(x)→A(a), A(a)→(Ex)A(x) true.

## The first reader's programs
All twelve lines print PASS. `kernel.py` does refuse illegal steps, and the end formula is computed apart from the derivation.

* **K03 tests less than claimed.** It says "every B(b)" up to (2,0),(1,1), and `answer.md` calls it complete. The generator allows only (Ex) as an inner quantifier, and only "not" and "or" as connectives. With "not" and "or" alone there are 1088 such 𝔅; it takes 1056 (J09). J02 includes the missing ones.
* **K12 tests less than claimed.** "The rules of 63 stay in force" is tried only on the two schemata and one substitution of a free letter, not on the axioms or on inference. J08 adds the axioms and the implication.

## My own program
Written on flat strings, with a judge that receives both lines of a step and does not make the second. Nine checks, nine PASS:

* J01: the formation rule of page 63.
* J02: the theorem on 37152 pairs, both schemata, for b or a and y or x.
* J03: 12000 random pairs, one schema each.
* J04, J05: the two lemmas; Lemma 2 in all orders of renaming.
* J06: truth of premise and conclusion compared in structures of one and two things, 87856 comparisons, no counterexample.
* J07: the hypotheses are needed.

The new note for R154 is justified.
