# Referee report: completeness of the systems of page 16

**Verdict: stands, with a gap.** The result is right. One printed intermediate formula is false (mendable), and the deduction theorem lacks a condition.

## The statement
It is the item's statement: each system of page 16 yields every identical formula in its own signs, with substitution and detachment (for Nicod, the rule X, X/(Y/Z) / Z, as recorded as R043; page 17 is not in my folder, I rely on `lecture_v3.md`). I compared rows r17, r19 and the page overview with the formulas used. The page itself, as read, does not assert sufficiency, and `answer.md` says so.

## Steps (all 27 lines in `steps.tsv`)
* **2.4 is wrong as printed.** With P := (A/(B/C))/(S1/π(D1)), step 3 yields S = (E/B)/((A/E)/(A/E)) with A := A/(B/C) and B := S1, not the original A, B. The printed ((S1/π(D1))/π(D))/(S/π(D)) amounts to S1 → S and is not identical, so it cannot be derived. **Mend:** replace that last S by S' = (E/S1)/(((A/(B/C))/E)/((A/(B/C))/E)). I derived the mended formula from Nicod's formula. Step 5 then goes through, since Nicod's rule discards the middle member. The first reader's program already uses S'.
* **4.a** needs a condition it does not name: hypothetical derivations must not substitute into hypotheses. Otherwise A gives B, while A→B is not identical. In Nicod they must also use only plain detachment X, X→Y. The later uses (b)–(d) meet both, so this is closed by saying it.
* **2.8** gives no reason for ¬A→(A/B), ¬B→(A/B), A→¬¬A. The first two close thus: the identity on A/B, exchanged, is N/(A/B), with N = (A/B)/(A/B). Step 6 then gives N→A and N→B, and one exchange gives ¬A→(A/B) and ¬B→(A/B). A→¬¬A is derived by the first reader's program (K04).
* **1.6** "A→t is a case of K" holds only if t is chosen as, for instance, A→A. For an arbitrary theorem t one more detachment is needed. This is a slip of wording.
* Section 3 gives only an outline; its proofs are in `proofs.txt`, which I replayed.

## The first reader's programs
`run_all.py` gives 20 PASS of 20. K03–K07 really build proofs and replay them with separate code. K08–K12 assert the lemma formulas. K13–K18 generate all formulas within the stated bounds. K20's controls can fail. I found none testing less than `answer.md` claims. Two remarks: K02 compares only letters and strokes, so the bracketing of Nicod's formula is set by hand (it agrees with the braces in the photograph). No check reads `proofs.txt`.

## My own checks (`checks/run_all.py`, 15 of 15 PASS)
* The nine axioms, typed from the photographs, are identical.
* Every line of `proofs.txt` follows by the rules in all four systems (46, 133, 212, 114 lines), reaching K, S, N.
* Nicod 2.4: the printed formula is not identical; the mended one and π(D) are derived.
* My own deduction theorem and Kalmár procedure, with my own stroke and ∨ lemmas, on top of those K, S, N, derived all identical formulas tried: three letters with at most 3 connectives, and two letters with at most 4 (5 strokes for Nicod), in all four systems.
* The points at 1.6 and 4.a.
