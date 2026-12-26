# Referee's report on R061 (page 24, r05–r11)

**Verdict: stands, with a gap.** The theorem is true and the method is sound. The argument written for lemma 3(d), used for ∨, does not follow; I close it below.

## The statement

It is the page's. Page 24 r05–r08, r11: adding II, III, IV makes no further formulas built with implication alone derivable beyond those from I. Same axioms (page 22), same rules (substitution and detachment, page 23).

It rests on two corrected readings, both of which I see in the photographs: page 22 r05, fourth line, (B→C)→((A→B)→(A→C)); r12, last letter B, formed like the other B's and unlike the looped C of r05.

## The steps

* **0, 1.** Correct. Carrying substitutions back to the axioms is standard; P contains the variables of F, since F is the last line.
* **2.** Correct. P is not empty, so no list is empty.
* **3(a), (b), (c).** Correct.
* **3(d). Does not follow as written.** It says: from X∨Y we have d_p for every p, "and so, with z put for the variable p, also (T(X)⇒z) → ((T(Y)⇒z) → z)". Two faults:
  1. d_p is here a premise (in III 3, X∨Y is assumed). Substitution into a premise is not allowed. With X = p, Y = q, putting s for p in d_p gives a formula that does not follow from d_p (J09).
  2. p may occur in T(X) and T(Y), so the substitution changes these too and does not give the formula displayed. With X = p→r, Y = q, z = s, the displayed formula follows neither from d_p nor from the result of the substitution (J08). The choice of p matters, and the text does not make it.

  **Closing it.** Let z be c₁,…,cₖ ⇒ p, with p its last variable; p is in P by step 2. Assume c₁,…,cₖ. From T(X)⇒z, by assuming T(X) and detaching, we get p, hence T(X)⇒p; likewise T(Y)⇒p (this case really is the same). Detach both from d_p, which gives p. Remove c₁,…,cₖ: this is z. No substitution is used (checked as a typed term, J07).
* **4.** Correct for all 13 axioms, III 3 by the mended (d).
* **5.** Correct; T(F) is F itself.

The extra remark (V 1 and V 2, in both forms, also add nothing in → alone) is sound with T(¬X) = T(X)⇒f₀ and the mended (d).

## The first reader's programs

11 of 11 pass (33 s). The judge `check` accepts only instances of the allowed axioms, detachments and listed premises; it is sound. K02–K08 test what is said of them. I count no check that tests less than claimed.

One discrepancy: `answer.md` says `conserv.py` carries out the proof. For (d) it does not carry out the written argument. The function `cases` takes the last variable of z, assumes c₁,…,cₖ and discharges them, that is, the mended argument. So the passing checks do not support the written sentence.

## My own attempt to break it

My program uses neither the first reader's code nor `logic.py`. It has a proof search for → whose terms are type-checked, and algebras in which I–IV are verified to hold.

* The statement itself, completely: all 3238 formulas in A, B up to 5 arrows (1524 derivable from I, 1714 refuted where I–IV hold) and all 3873 in A, B, C up to 4 arrows (1245 and 2628). No counterexample in this range.
* From the other side: condensed detachment from I–IV gave 62803 theorems (two rounds complete, formulas up to 21 symbols). 34 are in → alone and were got with help of II–IV; all are derivable from I.
* Step 4 on random instances of all 13 axioms (1179 translated formulas), and V 1, V 2 (120): all derivable from I.
* Lemma (d): mended form in 3372 cases; written form refuted twice.

9 of 9 pass (9 s).

## What to change

Replace the text of 3(d) by the paragraph "Closing it". R061 can then be entered as proved, with the note that the proof is the reader's and not Bernays's.
