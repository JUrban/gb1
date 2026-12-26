# Referee report, R061 (II, III, IV add no formula in → alone)

**Verdict: stands, with a gap. The gap is only in the addition "Sharper than the page"; the proof of the page's statement (steps 0-5) is complete.**

## The statement

Page 24, r05-r11: by adding II, III, IV no further formulas built with implication alone become derivable than from I. `answer.md` proves exactly this, for the axioms of page 22 and the rules substitution and detachment. It reads r05 line 4 as (B→C)→((A→B)→(A→C)) and r12 with A∼B. I looked at both rows: the ink has these forms. The transcription of r05 line 4 in `page022/text.md` is the wrong one, as the ledger already says.

## Steps

Each step is in `steps.tsv`. The translation T, the lemmas (a)-(d), the treatment of the axioms and the detachment step are sound. In (d), the needed d_p exists because every member of every list ends in a variable of P. Step 4 cites only (c), (d) or "parts of the list" for II, III, IV, and also uses (a) of step 3. That is shorthand, not a gap.

**The gap.** "So I-IV with V 1 and V 2 still give no new formula" is supported by the translations of V 1 and V 2 and by (a), (b) for formulas with ¬. It also needs the axioms of I-IV whose instances contain ¬ (for example III 3 with a barred part), and step 5 for such lines. So it needs (c) and (d) for formulas with ¬, which the text does not say.

**It closes in one sentence.** With f0 in P and T(¬X) = T(X)→f0, every member of every list still ends in a variable of P. The proofs of (c) and (d) use nothing else about X, Y, Z, so steps 3-5 hold word for word for formulas with ¬.

## The first reader's programs

`proof/checks/run_all.py`: 12 of 12 pass, 37 s. The judge accepts only axiom instances, detachment and declared premises (none are declared). K02 is complete for A, B up to 5 arrows. K03-K05 check each derivation against the reader's own translation, on samples of compound parts, and say so. K06-K08 are searched samples of whole derivations. K09-K11 test what they say. K12 is uniform in the list members. I found no check that tests less than claimed. Minor: `verdict.tsv` seems to count 11 checks where there are 12.

## My own checks

`checks/run_all.py`, no code shared: 10 of 10 pass, 13 s.

* The statement itself: all 3873 pure formulas in a, b, c up to 4 arrows and all 2688 in a, b with 5 arrows. Each is either provable from I (my decision procedure, using that I is positive implicational logic) or refuted in a finite Heyting algebra in which all 13 axioms of I-IV hold. None is open.
* Step 4: translated I-IV instances, including barred parts, are all provable, as are V 1 and V 2. The translation of V 3 is not.
* The whole translation: for 1196 formulas in a, b (up to 3 connectives) provable in minimal logic, all 3046 translated members are provable.
* Lemma (d) on compound X, Y, Z (260 members), with a control showing that it needs d_p for the end variable of z.
