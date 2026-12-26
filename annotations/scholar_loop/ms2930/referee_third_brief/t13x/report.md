# Referee's report: page 16, the long formula and Nicod's as full systems

**Verdict: stands, with a gap** (section 2, step 5). I close the gap below; the result is right.

## The statement

The item asks whether the long formula (r19, r22) alone, and Nicod's (r17) alone, yield a full system. That is what is proved: every identical formula in the signs of the system, by substitution and detachment (for Nicod his rule: from X and X/(Y/Z) infer Z). I compared both formulas and the bracket of r13 with the photographs; they agree. The page itself only lists the formulas and does not say in words that they suffice. The answer says so.

## The gap: section 2, step 5

Step 4 derives ((Σ₁/π(D₁))/π(D))/(Σ/π(D)) "with Σ₁ any formula". This is right. Step 5 then says that (Σ₁/π(D₁))/π(D) "is a case of 3, since π(D) is of the form A/(B/C)". For the Σ₁ of step 4 this is false. If Σ₁ is false, the line is false (J04), so it cannot be derived. In step 3, Σ is not free: it is (E/B)/((A/E)/(A/E)), with the A and B of the very P that stands at the right. The form of π(D) alone does not give the line.

*Closed:* step 3 with P := π(D), that is A, B, C := D, gives (Σ₁/π(D₁))/π(D) for exactly Σ₁ := (E₁/D)/((D/E₁)/(D/E₁)). Step 4 allows this choice. Detaching gives π(D) (J05). The first reader's program makes this choice (`G1:=D` in `derive.py`); the text does not say so. The whole of Nicod's half rests on this step.

## Other doubtful places

* **4(a), deduction theorem.** The declared rules include substitution, and with substitution into hypotheses the theorem is false: A gives B, but A→B is not identical (J14). The proviso is not stated. For Nicod's rule, detachment must also be restricted to X→Y. The derivations in (b)–(d) use only instances of proved theorems and detachment of X→Y, so the proviso is met. One sentence mends it.
* **1.6.** "A→t is a case of K" is loose. For a general theorem t it follows from K and t by one detachment. Both are named, so I count no gap.
* **2.8.** ¬A→(A/B), ¬B→(A/B) and A→¬¬A are stated without derivation. They follow from 5 and 6 (J06): with X = A/B, the exchanged identity is ¬X/X, which is ¬X→X; by 6 this gives ¬X→A and ¬X→B, and exchange gives the first two. For the third, take ¬¬¬A→¬A, apply (i) with W := A, detach with A/¬A, and exchange.
* The other steps of sections 1 and 2 follow as written; I redid each by hand and by program (J02, J03, J06).
* **Section 3** gives only the order of the lemmas; the proof is the printed derivation. I decided all 505 lines of `proofs.txt` with my own reader (J07). Whitehead and Russell's system is a supplement, on which the item does not rest.

## The first reader's programs

All 20 checks pass. The replay is real: each line is compared with an axiom, a substitution or a detachment. The samples (two letters, at most four connectives, five strokes for Nicod) are called samples, and the answer says that (a), (c), (d) rest on the argument. K02 compares only letters and strokes with the typed row; the brackets are entered by hand, but they agree with the ink. I found no check that tests less than `answer.md` claims. K04 tests the mended step 5, not the step as worded.

## My own program

`checks/run_all.py`, 14 checks, all pass, without the first reader's code.

* Sections 1 and 2 were rebuilt from the text.
* The lemmas of section 4 were derived again by another construction (nested implications, no deduction-theorem algorithm). For this, K, S, N were taken from step 1 for the long formula and from the lines checked in J07 for the other systems.
* From that a proof was built for every identical formula in three letters: at most three connectives for the long formula (216), Łukasiewicz (216) and Whitehead–Russell (102); at most four strokes for Nicod (222). In each system 60 formulas that are not identical were refused.

I found no counterexample to the statement.
