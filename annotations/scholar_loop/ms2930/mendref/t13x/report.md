# Referee's report: page 16, are the long formula and Nicod's sufficient?

**Verdict: stands.** Certainty 98.

## The statement

I compared the formulas with the photographs of r12–r14, r17, r18–r22. The long formula, Nicod's formula (brackets by the length of the strokes), Łukasiewicz's second formula with its bracket after the first arrow, and the four formulas with ∨ are as `answer.md` uses them. The rules are those of the lecture: substitution and detachment, and for Nicod the scheme A, A|(B|C) ⊢ C (page 17).

What is proved is what the item asks: each formula alone yields every identical formula in the signs of its system. The page only lists the systems, under the heading "derivation of all identical formulas from some", and does not itself assert that they suffice. `answer.md` says so, and rightly claims nothing for r15 (&, ∨).

## The steps

I went through every step (`steps.tsv`) and found none that fails or lacks a needed premise. The doubtful places:

* **1.6.** M₃ = A→t is not a case of K, since t is K itself. The text gets it by detaching t→(A→t) with t, which is correct.
* **2.3–2.5.** Rule (ii) needs the form V/(P/W) with P = A/(B/C). π(D) has that form, and so has the P chosen in step 4. The minor premise of step 5 is a case of step 3 only for the special Σ₁. For an arbitrary Σ₁ it is not even identical (J08), so the restriction in the text is necessary, and it is stated.
* **2.6 and 2.8** are terse. "With it the chain rule, and X→Z, X→Y" and the three lemmas ¬A→(A/B), ¬B→(A/B), A→¬¬A come without their derivations. I derived them all from rule (i), step 5 and exchange, which the proof has at that point:
  * X→Z: (i) on (Z/Y)→(Y/Z), detached with X/(Y/Z), gives (Z/Y)/X; exchange, then (i) with W := ¬Z and ¬Z/Z give X/¬Z.
  * ¬A→(A/B), ¬B→(A/B): exchange step 5 for A/B, apply X→Y or X→Z, exchange again.
  * A→¬¬A: (i) on ¬¬¬A→¬A, detached with A/¬A.

  This is abbreviation, not a gap; the program also has the lines (K04).
* **3** gives only the order of the derivations. The proof is in `proofs.txt`, which I replayed.
* **4(a).** "Follows" forbids substitution in hypotheses and restricts Nicod's rule to Y = Z. Both restrictions are needed, and both are stated. The three cases are complete.
* **4(b)–(d).** The tables are for the original connectives, so the result is not confined to translated formulas. X→¬¬X covers the bar. Proof by cases, used in (d), is not cited there by number, but it is among the lemmas derived in K08–K12.

## The first reader's programs

All 24 checks pass. A separate function replays every derivation. K13–K17 cover every formula up to the stated size.

One check tests a little less than its message says. In K23 the "substitution in a hypothesis" that is refused is just a line B entered as a detachment of A from A. That refusal could hardly fail.

A slip of bookkeeping: `verdict.tsv` gives 20 checks, the run prints 24.

## My own checks

`checks/run_all.py`: 16 checks, all pass; no code from `proof/` is used.

* The axioms typed from the photographs; every line of `proofs.txt` replayed by my own parser and checker, for all four systems (J01–J05).
* Sections 1 and 2 redone step by step with full formulas, each from the lines it names (J06–J09); the claims of section 3 found in the replayed proofs (J10).
* Section 4 with my own deduction theorem, tables and induction: a derivation for every identical formula in A, B with at most three connectives (Nicod: five strokes), and none for the sampled formulas that are not identical (J11–J14); 40 random identical formulas in three letters for each system (J15).
* An attempt at a countermodel: of all matrices with three values and one or two designated ones, 34 satisfy Nicod's axiom and rule, and none of them fails K, S, N or D/(D/D) (J16).

I did not repeat K19, the converse (long formula from K, S, N): my version ran too long. The item does not need it.
