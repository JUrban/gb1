# Referee's report: page 16, the long formula and Nicod's

**Verdict: stands.** No step fails. One proviso in section 4 (a) is unsaid; it is standard, the reader's program observes it, and it is supplied below.

## The statement

I compared the formulas with the photographs. The long formula (r19, r22), with the arrow at the line break counted once, and Nicod's (r17), with brackets by stroke length, are the ones used. So are r12 to r14 (the ink of r13 has the bracket) and the four of r18, r20, r21 (r21 is cut off at the foot; what shows agrees).

The rules are substitution and detachment. For Nicod it is his own rule, from X and X/(Y/Z) to Z, as the account of the lecture gives it for page 17 (that page is not in my folder).

What is proved is the item: each of the two formulas alone yields every identical formula in its own signs. The page does not assert this in words, and the reader says so. But r01 and r02 head it with the problem of deriving all identical formulas from a few, so the claim is what the list is for.

## The steps

* **Section 1, steps 1 to 6.** All follow. I rebuilt them as written (J03). In step 2 F stays unchanged, since it shares no letter with K.
* **Section 2, steps 1 to 8.** All follow (J04), using Nicod's rule only. Step 3 is terse: the π in the axiom carries a different letter from the new π(D). In step 4, "any formula" for Σ₁ is right, and step 5 then picks the Σ₁ that step 3 supplies. Step 6 gives "X→Z and X→Y" without the calculation; both come out.
* **Section 3.** Only the intermediate formulas are named; the proof is the printed list. I re-decided all 505 lines of `proofs.txt` with my own kernel from axioms I typed from the page (J01). A list with one false line is refused (J02).
* **Section 4 (a).** The rules were announced as substitution and detachment, and the deduction theorem is stated for "the derivation" without restriction. Taken literally that is false: from A one gets B by substitution, but A→B is not identical (J12). It must read: substitution only in theorems, never in the assumed formulas. For Nicod, also: under assumptions, detach only from X→Y, that is X/(Y/Y). Both hold wherever (a) is used, since (c) and (d) use only instances of theorems, the literals, and detachment from implications. With this, (a) is the usual induction: an omission of wording, not a gap.
* **Section 4 (b) to (d).** The cases are complete: the bar (X→¬¬X, and the trivial case) and four cases for each two-place sign. The stroke and ∨ are treated as themselves, so no formula in the original signs is left out.

## The first reader's programs

`proof/checks/run_all.py` does not start in this folder: it looks for `tools/` and `units/` beside `checks/`, and the copy has them one level higher. Run unchanged with those paths supplied (`checks/run_first.py`), it gives 20 PASS in 12 seconds.

The checks test what the answer says. Derivations are real derivations, replayed down to the axioms. The runs up to four connectives (five strokes) are complete for two letters. One remark: `replay` shares the substitution function with the builder, so it is not wholly separate code; my kernel makes this harmless.

## My own checks

Twelve, all pass, in 3 seconds; nothing is imported from the first reader.

* J05 derives the lemmas tying ∨ to the implication.
* J06 to J09 carry out the induction in another form (assumptions kept as nested implications). They prove every identical formula with at most 3 signs in two letters, and 40, 25, 25 and 25 random ones in three letters with up to 9 signs.
* J10 and J11 try to refute the claim. Among all matrices with 2 or 3 values that satisfy the formula and keep detachment (265 for the long formula, 35 for Nicod's), none fails K, S or N.

Not checked: that the long formula is Łukasiewicz's (the reader has it from memory).
